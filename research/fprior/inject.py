"""Expert-prior injection methods as one Bayesian logistic solver (round 5, Tiers B and C).

Theory: docs/injection-theory.md (section 1 table). Every method is Bayesian logistic regression on an augmented
design, f = offset + Z w with w ~ N(mu, Sigma), plus optional pseudo-data:
- GE: Gaussian penalty on segment means of the logit, (A f - c)^2 / (2 tau^2)
- PL: soft-label cross-entropy on every entity, weight w_pl, targets sigmoid(l)
The log-posterior is strictly concave in w, so Newton's method reaches the global MAP. The Laplace approximation gives
the posterior covariance (for the predictive probability) and the evidence (for averaging components). Mixtures over
components are averaged by evidence, never plugged in at the argmax (F5 in docs/price-of-trust.md).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy.special import expit, log_expit, logsumexp
from scipy.stats import norm, rankdata

MU_B, S_B, S_FT = 0.5, 0.5, 1.0
TAU_GE, W_PL = 0.5, 1.0
TAUS = (0.05, 0.15, 0.3, 0.6)
MIX_S0, MIX_W = 0.1, 0.5


@dataclass
class Model:
    Z: np.ndarray                 # (N, p) design
    mu: np.ndarray                # (p,) prior mean
    Sigma: np.ndarray             # (p, p) prior covariance
    offset: np.ndarray | None = None
    ge: tuple | None = None       # (A (g, N), c (g,), tau)
    pl: tuple | None = None       # (targets (N,), weight)
    post_shift: np.ndarray | None = None


@dataclass
class Fit:
    w: np.ndarray
    cov: np.ndarray
    log_evidence: float
    mean_logit: np.ndarray
    var_logit: np.ndarray
    iters: int = 0
    extra: dict = field(default_factory=dict)


def fit_model(m: Model, idx: np.ndarray, y: np.ndarray, max_iter: int = 100, tol: float = 1e-9) -> Fit:
    Z, mu = m.Z, m.mu
    N, p = Z.shape
    off = m.offset if m.offset is not None else np.zeros(N)
    Sinv = np.linalg.inv(m.Sigma)
    Zl, offl = Z[idx], off[idx]
    if m.ge is not None:
        A, c, tau = m.ge
        AZ, Aoff = A @ Z, A @ off
    if m.pl is not None:
        t_pl, w_pl = m.pl

    def objective(w):
        fl = offl + Zl @ w
        val = np.sum(y * log_expit(fl) + (1 - y) * log_expit(-fl))
        dw = w - mu
        val -= 0.5 * dw @ Sinv @ dw
        if m.ge is not None:
            r = AZ @ w + Aoff - c
            val -= 0.5 * r @ r / tau**2
        if m.pl is not None:
            fa = off + Z @ w
            val += w_pl * np.sum(t_pl * log_expit(fa) + (1 - t_pl) * log_expit(-fa))
        return val

    w = mu.copy()
    obj = objective(w)
    it = 0
    for it in range(1, max_iter + 1):
        fl = offl + Zl @ w
        pl_ = expit(fl)
        g = Zl.T @ (y - pl_) - Sinv @ (w - mu)
        H = -(Zl * (pl_ * (1 - pl_))[:, None]).T @ Zl - Sinv
        if m.ge is not None:
            r = AZ @ w + Aoff - c
            g -= AZ.T @ r / tau**2
            H -= AZ.T @ AZ / tau**2
        if m.pl is not None:
            fa = off + Z @ w
            pa = expit(fa)
            g += w_pl * Z.T @ (t_pl - pa)
            H -= w_pl * (Z * (pa * (1 - pa))[:, None]).T @ Z
        step = np.linalg.solve(-H, g)
        # backtracking line search keeps Newton monotone on the concave objective
        s = 1.0
        while True:
            w_new = w + s * step
            obj_new = objective(w_new)
            if obj_new >= obj - 1e-12 or s < 1e-6:
                break
            s *= 0.5
        w, obj_old, obj = w_new, obj, obj_new
        if abs(obj - obj_old) < tol * (1 + abs(obj)):
            break
    # Laplace at the MAP
    fl = offl + Zl @ w
    pl_ = expit(fl)
    Hn = (Zl * (pl_ * (1 - pl_))[:, None]).T @ Zl + Sinv
    if m.ge is not None:
        Hn += AZ.T @ AZ / tau**2
    if m.pl is not None:
        pa = expit(off + Z @ w)
        Hn += w_pl * (Z * (pa * (1 - pa))[:, None]).T @ Z
    cov = np.linalg.inv(Hn)
    _, logdet_H = np.linalg.slogdet(Hn)
    _, logdet_S = np.linalg.slogdet(m.Sigma)
    # pseudo-data factors are part of a fixed prior; their normalisers cancel across components that share them
    log_ev = obj - 0.5 * logdet_S - 0.5 * logdet_H
    mean = off + Z @ w
    var = np.einsum("ij,jk,ik->i", Z, cov, Z)
    if m.post_shift is not None:
        mean = mean + m.post_shift
    return Fit(w=w, cov=cov, log_evidence=float(log_ev), mean_logit=mean, var_logit=var, iters=it)


def predictive_p(f: Fit) -> np.ndarray:
    """Probit approximation to E[sigmoid(x)], x ~ N(mean, var)."""
    return expit(f.mean_logit / np.sqrt(1 + np.pi * f.var_logit / 8))


def fit_mixture(comps, idx, y):
    """comps: list of (prior weight, Model). Returns (p_pred, weights, fits); weights from Laplace evidence."""
    fits = [fit_model(mdl, idx, y) for _, mdl in comps]
    logw = np.array([np.log(pw) + (f.log_evidence if len(idx) else 0.0) for (pw, _), f in zip(comps, fits)])
    wts = np.exp(logw - logsumexp(logw))
    p = sum(wt * predictive_p(f) for wt, f in zip(wts, fits))
    return p, wts, fits


def rank_gauss(l):
    r = rankdata(l)
    return norm.ppf((r - 0.5) / len(l))


def group_rows(cols):
    l = np.sum(cols, axis=0)
    key = np.round(np.vstack(cols).T, 10)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    g = inv.max() + 1
    A = np.zeros((g, len(l)))
    c = np.zeros(g)
    for k in range(g):
        sel = inv == k
        A[k, sel] = 1.0 / sel.sum()
        c[k] = l[sel].mean()
    return A, c


def method_specs(H, cols, beta_var, icpt=(0.0, 3.0), names=None):
    """Build every injection method for representation H (N, d, standardised) and expert columns cols (list of (N,)).

    beta_var: prior variance per H coefficient. icpt: (mean, sd) of the intercept prior. Beliefs are centred logits.
    The intercept absorbs the expert's overall level, so only the shape of l matters.
    """
    N = H.shape[0]
    cols = [c - c.mean() for c in cols]
    l = np.sum(cols, axis=0)
    one = np.ones((N, 1))
    ZH = np.hstack([one, H])
    muH = np.r_[icpt[0], np.zeros(H.shape[1])]
    SH = np.diag(np.r_[icpt[1] ** 2, np.full(H.shape[1], beta_var)])

    def aug(L, mu_l, S_l):
        q = L.shape[1]
        Z = np.hstack([ZH, L])
        S = np.zeros((ZH.shape[1] + q,) * 2)
        S[: ZH.shape[1], : ZH.shape[1]] = SH
        S[ZH.shape[1]:, ZH.shape[1]:] = S_l
        return Model(Z, np.r_[muH, mu_l], S)

    L1, LD = l[:, None], np.vstack(cols).T
    D = LD.shape[1]
    lr = rank_gauss(l)[:, None]
    specs = {
        "L": [(1.0, Model(ZH, muH, SH))],
        "FT": [(1.0, aug(L1, np.zeros(1), np.eye(1) * S_FT**2))],
        "BO": [(1.0, aug(L1, np.full(1, MU_B), np.eye(1) * S_B**2))],
        "BO-D": [(1.0, aug(LD, np.full(D, MU_B), np.eye(D) * S_B**2))],
        "BO-R": [(1.0, aug(lr, np.full(1, MU_B), np.eye(1) * S_B**2))],
        "FX": [(1.0, Model(ZH, muH, SH, offset=l))],
        "LF": [(1.0, Model(ZH, muH, SH, post_shift=l))],
        "GE": [(1.0, Model(ZH, muH, SH, ge=(*group_rows(cols), TAU_GE)))],
        "PL": [(1.0, Model(ZH, muH, SH, pl=(expit(l), W_PL)))],
        "BO-H": [(1.0 / len(TAUS), aug(LD, np.full(D, MU_B), S_B**2 * np.ones((D, D)) + t**2 * np.eye(D)))
                 for t in TAUS],
        "BO-MIX": [(MIX_W, aug(L1, np.full(1, MU_B), np.eye(1) * S_B**2)),
                   (1 - MIX_W, aug(L1, np.zeros(1), np.eye(1) * MIX_S0**2))],
    }
    if names is not None:
        specs = {k: v for k, v in specs.items() if k in names}
    return specs
