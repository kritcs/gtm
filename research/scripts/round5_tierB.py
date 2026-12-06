"""Round 5, Tier B: injection methods on the relational simulator with Bernoulli outcomes.

Spec: results/round5_preregistration.md (Amendments 3-4). Solver: fprior/inject.py. World: fprior/sim_tierB.py.
Usage: python scripts/round5_tierB.py --seeds 20 --out results/round5_tierB
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.special import expit, logit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fprior.inject import Model, fit_mixture, method_specs  # noqa: E402
from fprior.sim_tierB import laplacian_features, make_experts, make_tierB_market  # noqa: E402

NS = (0, 5, 20, 100, 500)
TOPK = 100
P_BAR = 0.08
ICPT = (float(logit(P_BAR)), 1.5)
KI_GAMMAS = (5.0, 50.0)
KI_SR = (0.5, 1.0, 2.0)


def exp_lift(score, p, unl, rng):
    s = score[unl] + 1e-9 * rng.standard_normal(len(unl))
    top = np.argpartition(-s, TOPK)[:TOPK]
    return float(p[unl][top].mean() / p[unl].mean())


def nu_stat(H, S, cols, beta_var):
    """Label-free unlearnable fraction of l for the labels-only linear-Gaussian surrogate."""
    N = H.shape[0]
    if len(S) == 0:
        return 1.0
    Z = np.hstack([np.ones((N, 1)), H])
    Sig = np.diag(np.r_[ICPT[1] ** 2, np.full(H.shape[1], beta_var)])
    sig2 = 1.0 / (P_BAR * (1 - P_BAR))
    ZS = Z[S]
    A = ZS @ Sig @ ZS.T + sig2 * np.eye(len(S))
    l = np.sum(cols, axis=0)
    rec = Z @ (Sig @ (ZS.T @ np.linalg.solve(A, l[S])))
    unl = np.setdiff1d(np.arange(N), S)
    return float(1.0 - (l[unl] @ rec[unl]) / (l[unl] @ l[unl]))


def ki_models(H, beta_var, feats, gammas, srs, prior_w=1.0):
    """Graph-kernel injection: eigenvector columns with prior variances s_r^2 / ((1 + g lam)^2 Z)."""
    N = H.shape[0]
    vals, vecs = feats
    cols = np.sqrt(N) * vecs
    ZH = np.hstack([np.ones((N, 1)), H, cols])
    out = []
    for g in gammas:
        shape = 1.0 / (1.0 + g * vals) ** 2
        shape = shape / shape.mean()
        for s in srs:
            mu = np.zeros(ZH.shape[1])
            mu[0] = ICPT[0]
            Sig = np.diag(np.r_[ICPT[1] ** 2, np.full(H.shape[1], beta_var), s**2 * shape / len(vals)])
            out.append((prior_w / (len(gammas) * len(srs)), Model(ZH, mu, Sig)))
    return out


def run_seed(seed):
    rows = []
    rng = np.random.default_rng([seed, 55])
    mk = make_tierB_market(rng)
    H, p = mk.H, mk.p
    N = len(p)
    bv = 1.0 / H.shape[1]
    y = (rng.random(N) < p).astype(float)
    ex = make_experts(mk, rng)
    for n in NS:
        S = np.sort(rng.choice(N, n, replace=False)) if n else np.zeros(0, int)
        unl = np.setdiff1d(np.arange(N), S)
        er = np.random.default_rng([seed, n, 9])
        or_lift = exp_lift(mk.true_logit, p, unl, er)
        for ename, cols in ex.items():
            specs = method_specs(H, cols, beta_var=bv, icpt=ICPT)
            nu = nu_stat(H, S, cols, bv)
            row = dict(seed=seed, n=n, expert=ename, nu=nu, lift_OR=or_lift)
            for mname, comps in specs.items():
                pp, wts, fits = fit_mixture(comps, S, y[S])
                row[f"lift_{mname}"] = exp_lift(np.log(pp) - np.log1p(-pp), p, unl, er)
                if mname in ("BO", "FT"):
                    row[f"b_{mname}"] = float(fits[0].w[-1])
            rows.append(row)
    # E7: strong-and-smooth graph regime
    rng2 = np.random.default_rng([seed, 77])
    mg = make_tierB_market(rng2, w_graph=0.7, gamma=50.0)
    Hg, pg = mg.H, mg.p
    yg = (rng2.random(N) < pg).astype(float)
    F1 = laplacian_features(mg.rel_graphs["R1"])
    F2 = laplacian_features(mg.rel_graphs["R2"])
    for n in NS:
        S = np.sort(rng2.choice(N, n, replace=False)) if n else np.zeros(0, int)
        unl = np.setdiff1d(np.arange(N), S)
        er = np.random.default_rng([seed, n, 19])
        ZL = np.hstack([np.ones((N, 1)), Hg])
        base = [(1.0, Model(ZL, np.r_[ICPT[0], np.zeros(Hg.shape[1])],
                            np.diag(np.r_[ICPT[1] ** 2, np.full(Hg.shape[1], bv)])))]
        variants = {
            "L": base,
            "KI_right": ki_models(Hg, bv, F1, KI_GAMMAS, KI_SR),
            "KI_wrong": ki_models(Hg, bv, F2, KI_GAMMAS, KI_SR),
            "KI_sel": ki_models(Hg, bv, F1, KI_GAMMAS, KI_SR, 0.5) + ki_models(Hg, bv, F2, KI_GAMMAS, KI_SR, 0.5),
            "KI_oracle": ki_models(Hg, bv, F1, (mg.gamma,), (mg.graph_scale,)),
        }
        row = dict(seed=seed, n=n, expert="E7", lift_OR=exp_lift(mg.true_logit, pg, unl, er))
        for name, comps in variants.items():
            pp, wts, _ = fit_mixture(comps, S, yg[S])
            row[f"lift_{name}"] = exp_lift(np.log(pp) - np.log1p(-pp), pg, unl, er)
            if name == "KI_sel":
                half = len(comps) // 2
                row["ki_sel_weight_R1"] = float(wts[:half].sum())
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--out", default="results/round5_tierB")
    a = ap.parse_args()
    t0 = time.time()
    rows = []
    for sd in range(a.start, a.start + a.seeds):
        rows += run_seed(sd)
        print(json.dumps({"seed": sd, "elapsed": round(time.time() - t0, 1)}), flush=True)
        (ROOT / (a.out + ".json")).write_text(json.dumps(dict(rows=rows, runtime=time.time() - t0)))


if __name__ == "__main__":
    main()
