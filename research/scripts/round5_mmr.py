"""Round 5, P11: minimax-regret trust prior (BO-MMR) on the Bank / Hillstrom harness.

Pre-registration: results/round5_preregistration.md, Amendment 1 (P11); design in docs/price-of-trust.md §3A.

For each market and label budget n, choose CPR-LP's trust prior (mu_b, s_b) WITHOUT labels, by minimising the worst-case
regret over founder reliability rho in [-0.5, 1] in a Gaussian segment-level surrogate:
- segments k with entity shares w_k; stated logits l_k; spread c = weighted sd of l (proxy for the true spread)
- expected outreach: contact shares from the same softmax-plus-exploration policy as fprior.sim.run_outreach;
  expected contacts M = n / (expected hit rate under the founder's own beliefs)
- per-segment observation noise 1 / (m_k p_k (1 - p_k)) on the logit scale (working variance)
- truth under rho: mean lbar + rho c z, covariance (1 - rho^2) c^2 I + s_a^2 1 1^T
- regret = (risk(theta) - risk(oracle)) / c^2, risk on weighted, centred segment logits (level-free, as ranking is)
The chosen (mu_b, s_b) replaces CPR-LP's default trust prior (0.5, 0.5); everything else is unchanged.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fprior.cprlp import CPRConfig, fit_predict  # noqa: E402
from fprior.metrics import lift_at_k  # noqa: E402
from fprior.real_bank import load_pool, make_bank_market, split_pool  # noqa: E402
from fprior.sim import FounderConfig, OutreachConfig, make_founder, run_outreach  # noqa: E402

RHOS = [1.0, 0.0, -0.5]
NS = [0, 1, 5, 10, 20, 50]
TOP_K = 100
MU_GRID = (-0.25, 0.0, 0.25, 0.5, 0.75, 1.0)
SB_GRID = (0.1, 0.25, 0.5, 1.0)
RHO_GRID = np.linspace(-0.5, 1.0, 7)
S_A = 0.5
OMEGA_FRAC = 0.5


def _linear_post(m, K, obs_idx, V):
    """Posterior mean lam_hat = c0 + G obs for prior N(m, K), obs = lam[obs_idx] + noise(V)."""
    Kk = len(m)
    if len(obs_idx) == 0:
        return m.copy(), np.zeros((Kk, 0))
    KS = K[:, obs_idx]
    A = K[np.ix_(obs_idx, obs_idx)] + np.diag(V)
    G = KS @ np.linalg.inv(A)
    return m - G @ m[obs_idx], G


def _risk(c0, G, obs_idx, V, mstar, Kstar, w):
    Kk = len(mstar)
    E = np.zeros((len(obs_idx), Kk))
    E[np.arange(len(obs_idx)), obs_idx] = 1.0
    B = G @ E - np.eye(Kk)
    mean_err = c0 + B @ mstar
    cov = B @ Kstar @ B.T + G @ np.diag(V) @ G.T
    C = np.eye(Kk) - np.outer(np.ones(Kk), w)            # centre by the weighted mean
    me = C @ mean_err
    return float(me @ (w * me) + np.trace((C @ cov @ C.T) * w[None, :]))


def mmr_trust(segment, K, l, n, exposure=2.0, explore=0.1, max_contacts=1500):
    w = np.bincount(segment, minlength=K) / len(segment)
    lbar = w @ l
    c = np.sqrt(w @ (l - lbar) ** 2)
    if c < 1e-9:
        return 0.5, 0.5, {}
    z = (l - lbar) / c
    p = expit(l)
    soft = w * np.exp(exposure * (l - l.max()))
    soft /= soft.sum()
    pi = (1 - explore) * soft + explore * w
    M = min(max_contacts, n / max(pi @ p, 1e-6)) if n > 0 else 0.0
    m_k = M * pi
    obs_idx = np.flatnonzero(m_k >= 0.5)
    V = 1.0 / (m_k[obs_idx] * p[obs_idx] * (1 - p[obs_idx]))
    one = np.ones(K)
    table = {}
    for mu in MU_GRID:
        for sb in SB_GRID:
            m_t = lbar + mu * c * z
            K_t = S_A**2 * np.outer(one, one) + sb**2 * c**2 * np.outer(z, z) + (OMEGA_FRAC * c) ** 2 * np.eye(K)
            c0, G = _linear_post(m_t, K_t, obs_idx, V)
            regs = []
            for rho in RHO_GRID:
                mstar = lbar + rho * c * z
                Kstar = (1 - rho**2) * c**2 * np.eye(K) + S_A**2 * np.outer(one, one)
                c0o, Go = _linear_post(mstar, Kstar, obs_idx, V)
                r = _risk(c0, G, obs_idx, V, mstar, Kstar, w) - _risk(c0o, Go, obs_idx, V, mstar, Kstar, w)
                regs.append(r / c**2)
            table[(mu, sb)] = max(regs)
    best = min(table, key=lambda k: (table[k], abs(k[0] - 0.5), abs(k[1] - 0.5)))
    return best[0], best[1], {"max_regret": table[best], "default_max_regret": table[(0.5, 0.5)]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--n-accounts", type=int, default=3000)
    ap.add_argument("--dataset", default="bank", choices=["bank", "hillstrom"])
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = a.out or f"results/round5_mmr_{a.dataset}"
    pool = load_pool(a.dataset)
    A, B = split_pool(pool)
    cpr = replace(CPRConfig(), graph_sd=0.0)
    rows, t0 = [], time.time()
    for seed in range(a.seeds):
        market = make_bank_market(pool, A, B, a.n_accounts, np.random.default_rng([seed, 5]))
        for rho in RHOS:
            for n in NS:
                rng = np.random.default_rng([seed, int(round(rho * 100)) + 1000, n])   # same draws as real_bank.py
                founder = make_founder(market, FounderConfig(reliability=rho), rng)
                outr = run_outreach(market, founder, OutreachConfig(n_customers=n), rng)
                U = np.setdiff1d(np.arange(market.n), outr.contacted)
                args = (market.segment, market.n_segments, market.graph_cov, founder.segment_logit,
                        outr.contacted, outr.outcome)
                mu, sb, info = mmr_trust(market.segment, market.n_segments, founder.segment_logit, n)
                cfg_mmr = replace(cpr, trust_mean=(0.0, mu), trust_sd=(0.5, sb))
                sc = {"labels_only": fit_predict(*args, replace(cpr, use_founder=False)).score,
                      "cpr_lp": fit_predict(*args, cpr).score,
                      "cpr_mmr": fit_predict(*args, cfg_mmr).score}
                er = np.random.default_rng([seed, 7])
                row = {"seed": seed, "rho": rho, "n": n, "mu_b": mu, "s_b": sb, **info}
                for k, v in sc.items():
                    row[f"lift_{k}"] = lift_at_k(v[U], market.y[U], TOP_K, er)
                rows.append(row)
        print(json.dumps({"seed": seed, "elapsed": round(time.time() - t0, 1)}), flush=True)
    (ROOT / (out + ".json")).write_text(json.dumps(rows))


if __name__ == "__main__":
    main()
