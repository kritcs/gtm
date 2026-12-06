"""Round 5, Tier A: injection methods in a linear-Gaussian world with exact risk.

Pre-registration: results/round5_preregistration.md (Amendment 3 fixes this tier's world).
Theory: docs/injection-theory.md.

Every method is a Gaussian prior (mean m, covariance U Lam U^T + s_r^2 I) plus optional Gaussian pseudo-observations,
solved in precision form with Woodbury (O(N p^2)). Linear methods give f_hat = c0 + G y_S, so their risk is exact:

  R = (|c0 + G m*_S - m*|^2 + tr(B K* B^T) + sigma^2 |G|_F^2) / N,  B = I - G E_S.

Usage: python scripts/round5_tierA.py --seeds 20 --draws 100 --out results/round5_tierA
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np
from scipy.special import expit, logsumexp
from scipy.stats import norm, rankdata

N, D0, KCAT = 2000, 12, 6
SIG, SR = 1.0, 0.3
SX2 = 0.6 / D0
SD = {"A": np.sqrt(0.5), "B": 0.7, "C": 0.5}
MU_B, S_B, S_FT = 0.5, 0.5, 1.0
TAU_GE, W_PL = 0.5, 1.0
TAUS = (0.05, 0.15, 0.3, 0.6)
MIX_S0, MIX_W = 0.1, 0.5
NS = (0, 5, 20, 100, 500)
THETAS = (0.0, np.pi / 8, np.pi / 4, 3 * np.pi / 8, np.pi / 2)
BASE = -2.2
TOPK = 100


def onehot(c, k):
    z = np.zeros((len(c), k))
    z[np.arange(len(c)), c] = 1.0
    return z


class World:
    def __init__(self, seed):
        rng = np.random.default_rng(seed)
        X = rng.standard_normal((N, D0))
        self.X = (X - X.mean(0)) / X.std(0)
        self.cat = {d: rng.integers(KCAT, size=N) for d in "ABC"}
        self.Z = {d: onehot(self.cat[d], KCAT) for d in "ABC"}
        self.lam = {}
        self.u = {}
        for d in "ABC":
            lam = rng.normal(0, SD[d], KCAT)
            u = self.Z[d] @ lam
            shift = u.mean()
            self.lam[d] = lam - shift
            self.u[d] = u - shift
        self.mstar = self.u["A"] + self.u["B"] + self.u["C"]
        self.rng = rng

    def stated(self, d, rho, distort=None):
        """Stated segment logits for dimension d with reliability rho (corr across segments), as an entity vector."""
        lam = self.lam[d]
        z = (lam - lam.mean()) / lam.std()
        xi = self.rng.standard_normal(KCAT)
        xi -= xi.mean()
        xi -= z * (xi @ z) / (z @ z)
        xi /= xi.std()
        s = rho * z + np.sqrt(max(0.0, 1 - rho**2)) * xi
        s = (s - s.mean()) / s.std()
        if distort == "cube":
            s = np.sign(s) * np.abs(s) ** 3
        elif distort == "tanh":
            s = 0.3 * s + 0.7 * np.tanh(s)
        if distort is not None:
            s = (s - s.mean()) / s.std()
        l = self.Z[d] @ (SD[d] * s)
        return l - l.mean()


def make_experts(w):
    sA9, sB9, sAw, sBw = w.stated("A", 0.9), w.stated("B", 0.9), w.stated("A", -0.5), w.stated("B", -0.5)
    ex = {
        "E1": [sB9],
        "E2": [sA9],
        "E4": [sBw],
        "E5": [sB9, w.stated("C", -0.5)],
        "E6a": [w.stated("B", 0.9, "cube")],
        "E6b": [w.stated("B", 0.9, "tanh")],
    }
    for i, t in enumerate(THETAS):
        ex[f"E3_{i}"] = [c for c in (np.cos(t) * sA9, np.sin(t) * sB9) if np.linalg.norm(c) > 1e-9]
        ex[f"E3w_{i}"] = [c for c in (np.cos(t) * sAw, np.sin(t) * sBw) if np.linalg.norm(c) > 1e-9]
    return ex


def rank_gauss(l):
    r = rankdata(l)
    return norm.ppf((r - 0.5) / len(l))


class Spec:
    """Prior f = U w + r, w ~ N(mu_w, Lam), r ~ N(0, SR^2 I); plus mean offset m0; optional GE / PL pseudo-obs."""

    def __init__(self, U, mu_w, Lam, m0=None, ge=None, pl=None, post_shift=None, s_r2=SR**2):
        self.U, self.mu_w, self.Lam = U, mu_w, Lam
        self.m = (U @ mu_w) + (m0 if m0 is not None else 0.0)
        self.ge, self.pl, self.post_shift, self.s = ge, pl, post_shift, s_r2


def solve(spec: Spec, S):
    """Return (c0, G): posterior mean f_hat = c0 + G y_S."""
    U, s = spec.U, spec.s
    n = len(S)
    p = U.shape[1]
    Lam_inv = np.linalg.inv(spec.Lam)
    M = Lam_inv + (U.T @ U) / s                      # K^-1 = I/s - U M^-1 U^T / s^2
    Minv = np.linalg.inv(M)
    dv = np.full(N, 1.0 / s)
    dv[S] += 1.0 / SIG**2
    if spec.pl is not None:
        dv += W_PL / SIG**2
    delta = 1.0 / dv - s                             # D^-1 - s I, nonzero only where dv != 1/s
    # inner = C^-1 + V^T D^-1 V with V = [U, A^T]; computed with the cancellation removed
    if spec.ge is not None:
        A, c_ge = spec.ge
        V = np.hstack([U, A.T])
    else:
        V = U
    g = V.shape[1] - p
    Dinv = 1.0 / dv
    inner = np.zeros((p + g, p + g))
    inner[:p, :p] = -(s**2) * M + s * (U.T @ U) + (U * delta[:, None]).T @ U
    if g:
        At = V[:, p:]
        inner[:p, p:] = (U * Dinv[:, None]).T @ At
        inner[p:, :p] = inner[:p, p:].T
        inner[p:, p:] = TAU_GE**2 * np.eye(g) + (At * Dinv[:, None]).T @ At
    inner_inv = np.linalg.inv(inner)

    def Pinv(B):
        DB = Dinv[:, None] * B
        return DB - Dinv[:, None] * (V @ (inner_inv @ (V.T @ DB)))

    # K^-1 m
    m = spec.m
    Kinv_m = m / s - U @ (Minv @ (U.T @ m)) / s**2
    rhs = Kinv_m.copy()
    if spec.ge is not None:
        rhs += A.T @ c_ge / TAU_GE**2
    if spec.pl is not None:
        rhs += (W_PL / SIG**2) * spec.pl
    c0 = Pinv(rhs[:, None])[:, 0]
    if n:
        E = np.zeros((N, n))
        E[S, np.arange(n)] = 1.0 / SIG**2
        G = Pinv(E)
    else:
        G = np.zeros((N, 0))
    if spec.post_shift is not None:
        c0 = c0 + spec.post_shift
    return c0, G


def dense_post_mean(m, Kfun, S, y):
    """Function-space posterior mean for a check: m + K_{.S}(K_SS + sig^2 I)^-1 (y - m_S)."""
    KS = Kfun(S)
    A = KS[S] + SIG**2 * np.eye(len(S))
    return m + KS @ np.linalg.solve(A, y - m[S])


def exact_risk(c0, G, S, w):
    n = len(S)
    bias = c0 - w.mstar + (G @ w.mstar[S] if n else 0.0)
    BX = w.X - (G @ w.X[S] if n else 0.0)
    t1 = SX2 * np.sum(BX**2)
    if n:
        colsq = np.sum(G**2, axis=0)
        diag = G[S, np.arange(n)]
        bfro = (N - n) + np.sum(1 - 2 * diag + colsq)
        noise = SIG**2 * np.sum(colsq)
    else:
        bfro, noise = N, 0.0
    return (bias @ bias + t1 + SR**2 * bfro + noise) / N


def lift_at_k(Fhat, F, unl, rng):
    p = expit(BASE + F[unl])
    scores = Fhat[unl] + 1e-9 * rng.standard_normal(Fhat[unl].shape)
    top = np.argpartition(-scores, TOPK, axis=0)[:TOPK]
    ptop = np.take_along_axis(p, top, axis=0)
    return ptop.mean(0) / p.mean(0)


def kappa_nu(w, S, cols, GL):
    l = np.sum(cols, axis=0)
    unl = np.setdiff1d(np.arange(N), S)
    if len(S) == 0:
        return 1.0
    rec = GL @ l[S]
    kappa = (l[unl] @ rec[unl]) / (l[unl] @ l[unl])
    return 1.0 - kappa


def group_rows(cols):
    """GE constraint rows: one row per distinct stated-segment combination, averaging f over that group."""
    l = np.sum(cols, axis=0)
    key = np.round(np.vstack(cols).T, 10)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    g = inv.max() + 1
    A = np.zeros((g, N))
    c = np.zeros(g)
    for k in range(g):
        idx = inv == k
        A[k, idx] = 1.0 / idx.sum()
        c[k] = l[idx].mean()
    return A, c


def specs_for(w, cols):
    UH = np.hstack([w.X, w.Z["A"]])
    LH = np.diag(np.r_[np.full(D0, SX2), np.full(KCAT, 0.5)])
    l = np.sum(cols, axis=0)
    L1 = l[:, None]
    LD = np.vstack(cols).T
    D = LD.shape[1]

    def aug(Lcols, mu, Sig):
        U = np.hstack([UH, Lcols])
        q = Lcols.shape[1]
        Lam = np.zeros((UH.shape[1] + q,) * 2)
        Lam[: UH.shape[1], : UH.shape[1]] = LH
        Lam[UH.shape[1]:, UH.shape[1]:] = Sig
        mu_w = np.r_[np.zeros(UH.shape[1]), mu]
        return U, mu_w, Lam

    zeroH = np.zeros(UH.shape[1])
    lr = rank_gauss(l)
    out = {
        "L": [(1.0, Spec(UH, zeroH, LH))],
        "FT": [(1.0, Spec(*aug(L1, np.zeros(1), np.eye(1) * S_FT**2)))],
        "BO": [(1.0, Spec(*aug(L1, np.full(1, MU_B), np.eye(1) * S_B**2)))],
        "BO-D": [(1.0, Spec(*aug(LD, np.full(D, MU_B), np.eye(D) * S_B**2)))],
        "BO-R": [(1.0, Spec(*aug(lr[:, None], np.full(1, MU_B), np.eye(1) * S_B**2)))],
        "FX": [(1.0, Spec(UH, zeroH, LH, m0=l))],
        "LF": [(1.0, Spec(UH, zeroH, LH, post_shift=l))],
        "GE": [(1.0, Spec(UH, zeroH, LH, ge=group_rows(cols)))],
        "PL": [(1.0, Spec(UH, zeroH, LH, pl=l))],
        "OR": [(1.0, Spec(w.X, np.zeros(D0), np.eye(D0) * SX2, m0=w.mstar))],
        "BO-H": [(1.0 / len(TAUS), Spec(*aug(LD, np.full(D, MU_B), S_B**2 * np.ones((D, D)) + t**2 * np.eye(D))))
                 for t in TAUS],
        "BO-MIX": [(MIX_W, Spec(*aug(L1, np.full(1, MU_B), np.eye(1) * S_B**2))),
                   (1 - MIX_W, Spec(*aug(L1, np.zeros(1), np.eye(1) * MIX_S0**2)))],
    }
    return out


LINEAR = ("L", "FT", "BO", "BO-D", "BO-R", "FX", "LF", "GE", "PL", "OR")


def log_evidence(spec, S, Y):
    """log N(y_S; m_S, K_SS + sig^2 I) for each column of Y (pseudo-obs methods are not averaged)."""
    US = spec.U[S]
    C = US @ spec.Lam @ US.T + (spec.s + SIG**2) * np.eye(len(S))
    Lc = np.linalg.cholesky(C)
    R = np.linalg.solve(Lc, Y - spec.m[S][:, None])
    return -0.5 * np.sum(R**2, 0) - np.sum(np.log(np.diag(Lc))) - 0.5 * len(S) * np.log(2 * np.pi)


def run_seed(seed, draws, check_dense=False):
    w = World(seed)
    ex = make_experts(w)
    rows = []
    rng = np.random.default_rng(10_000 + seed)
    # shared Monte Carlo draws of the random part of the truth
    Xi = rng.standard_normal((D0, draws))
    Eta = rng.standard_normal((N, draws))
    F = w.mstar[:, None] + w.X @ (np.sqrt(SX2) * Xi) + SR * Eta
    Eps = rng.standard_normal((N, draws))
    for n in NS:
        S = np.sort(rng.choice(N, n, replace=False)) if n else np.zeros(0, int)
        unl = np.setdiff1d(np.arange(N), S)
        Y = F[S] + SIG * Eps[S]
        L_spec = specs_for(w, ex["E1"])["L"][0][1]
        _, GL = solve(L_spec, S)
        for ename, cols in ex.items():
            specs = specs_for(w, cols)
            nu = kappa_nu(w, S, cols, GL)
            for mname, comps in specs.items():
                if mname in LINEAR:
                    c0, G = solve(comps[0][1], S)
                    Fhat = c0[:, None] + (G @ Y if n else 0.0)
                    risk_exact = exact_risk(c0, G, S, w)
                else:
                    preds, logw = [], []
                    for pw, sp in comps:
                        c0, G = solve(sp, S)
                        preds.append(c0[:, None] + (G @ Y if n else 0.0))
                        logw.append(np.log(pw) + (log_evidence(sp, S, Y) if n else np.zeros(draws)))
                    logw = np.array(logw)
                    wts = np.exp(logw - logsumexp(logw, 0))
                    Fhat = sum(wt[None, :] * pr for wt, pr in zip(wts, preds))
                    risk_exact = None
                err = np.mean((Fhat - F) ** 2, 0)
                if np.ndim(Fhat) == 1 or Fhat.shape[1] == 1:
                    Fhat = np.broadcast_to(np.atleast_2d(Fhat.T).T, F.shape)
                lifts = lift_at_k(Fhat, F, unl, rng)
                rows.append(dict(seed=seed, n=n, expert=ename, method=mname, nu=nu,
                                 risk_exact=risk_exact, risk_mc=float(err.mean()),
                                 risk_mc_se=float(err.std(ddof=1) / np.sqrt(draws)),
                                 lift=float(lifts.mean())))
        if check_dense and n:
            # P2(a): FT via Woodbury vs zero-mean BO (same variance) via the dense function-space formula
            cols = ex["E1"]
            l = np.sum(cols, axis=0)
            UH = np.hstack([w.X, w.Z["A"]])
            LH = np.r_[np.full(D0, SX2), np.full(KCAT, 0.5)]

            def Kfun(Sx):
                return (UH * LH) @ UH[Sx].T + S_FT**2 * np.outer(l, l[Sx]) + SR**2 * np.eye(N)[:, Sx]

            c0, G = solve(specs_for(w, cols)["FT"][0][1], S)
            ft = c0 + G @ Y[:, 0]
            bo0 = dense_post_mean(np.zeros(N), Kfun, S, Y[:, 0])
            rows.append(dict(seed=seed, n=n, expert="E1", method="P2a_maxabs", value=float(np.max(np.abs(ft - bo0)))))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--draws", type=int, default=100)
    ap.add_argument("--out", default="results/round5_tierA")
    a = ap.parse_args()
    t0 = time.time()
    rows = []
    for sd in range(a.seeds):
        rows += run_seed(sd, a.draws, check_dense=True)
        print(json.dumps({"seed": sd, "elapsed": round(time.time() - t0, 1)}), flush=True)
    with open(a.out + ".json", "w") as f:
        json.dump(dict(config=dict(N=N, d0=D0, K=KCAT, sigma=SIG, s_r=SR, seeds=a.seeds, draws=a.draws,
                                   mu_b=MU_B, s_b=S_B, s_ft=S_FT, tau_ge=TAU_GE, w_pl=W_PL),
                       rows=rows, runtime=time.time() - t0), f)


if __name__ == "__main__":
    main()
