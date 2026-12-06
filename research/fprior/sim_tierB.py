"""Round 5 Tier B world: sim_rel market + hidden attributes, two relations, expert constructions.

Spec: results/round5_preregistration.md, Amendment 4. make_rel_market is used unchanged; this module adds
- hidden attributes R (6 levels, effect sd 0.7) and C (6 levels, sd 0.5), absent from the public features H
- relations R1 (10-NN on a hidden 2-D location) and R2 (random, same degree); a smooth field on R1 with share w_graph
and re-solves the intercept so the base rate stays at cfg.base_rate.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
from scipy.optimize import brentq
from scipy.special import expit, logit

from .sim import normalized_laplacian
from .sim_rel import RelMarketConfig, make_rel_market, similar_adopter_score

KH = 6
SD_HIDDEN = {"R": 0.7, "C": 0.5}


@dataclass
class TierBMarket:
    base: object
    H: np.ndarray                 # (N, d) public features, standardised
    cat: dict                     # dimension name -> (N,) category codes ("ind" public, "R", "C" hidden)
    eff: dict                     # dimension name -> (levels,) true centred effects on the logit
    rel_graphs: dict              # "R1", "R2" -> sparse adjacency
    true_logit: np.ndarray
    p: np.ndarray
    graph_scale: float = 0.0      # per-entity sd of the R1 field on the logit (0 when w_graph = 0)
    gamma: float = 50.0

    @property
    def n(self):
        return len(self.p)


def _knn_graph(X, k, rng):
    N = len(X)
    d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1)
    np.fill_diagonal(d2, np.inf)
    nb = np.argpartition(d2, k, axis=1)[:, :k]
    A = sp.coo_matrix((np.ones(N * k), (np.repeat(np.arange(N), k), nb.ravel())), shape=(N, N)).tocsr()
    return A.maximum(A.T).tocsr()


def _random_graph(N, k, rng):
    rows = np.repeat(np.arange(N), k)
    cols = rng.integers(0, N, size=N * k)
    keep = rows != cols
    A = sp.coo_matrix((np.ones(keep.sum()), (rows[keep], cols[keep])), shape=(N, N)).tocsr()
    A.data[:] = 1.0
    return A.maximum(A.T).tocsr()


def make_tierB_market(rng, n_accounts=3000, w_graph=0.0, gamma=50.0, novelty=0.3):
    cfg = RelMarketConfig(n_accounts=n_accounts, novelty=novelty)
    m = make_rel_market(cfg, rng)
    N = m.n
    cat = {"ind": m.industry, "R": rng.integers(KH, size=N), "C": rng.integers(KH, size=N)}
    eff = {}
    # industry effect = the market's own segment effect averaged within industry (what the base sim uses)
    seg_part = m.segment_logit[m.segment] - m.intercept
    ind_eff = np.array([seg_part[m.industry == i].mean() if np.any(m.industry == i) else 0.0
                        for i in range(cfg.n_industries)])
    eff["ind"] = ind_eff - ind_eff[m.industry].mean()
    extra = np.zeros(N)
    for d, sd in SD_HIDDEN.items():
        e = rng.normal(0, sd, KH)
        e -= e[cat[d]].mean()
        eff[d] = e
        extra += e[cat[d]]
    loc = rng.standard_normal((N, 2))
    R1 = _knn_graph(loc, 10, rng)
    R2 = _random_graph(N, 10, rng)
    if w_graph > 0:
        L = normalized_laplacian(R1).toarray()
        g = np.linalg.solve(np.eye(N) + gamma * L, rng.standard_normal(N))
        g = (g - g.mean()) / g.std()
        base_sd = np.std(m.true_logit + extra)
        graph_scale = float(np.sqrt(w_graph / (1 - w_graph)) * base_sd)
        extra = extra + graph_scale * g
    else:
        graph_scale = 0.0
    no_int = (m.true_logit - m.intercept) + extra
    c = brentq(lambda c: expit(c + no_int).mean() - cfg.base_rate, -20, 20)
    true_logit = c + no_int
    p = expit(true_logit)

    sim = similar_adopter_score(m)
    deg = np.log1p(m.degree)
    Ad = m.adoption.toarray()
    Ad -= Ad.mean(0)
    U, S, _ = np.linalg.svd(Ad, full_matrices=False)
    svd = U[:, :8] * S[:8]
    oh_i = np.eye(cfg.n_industries)[m.industry]
    oh_s = np.eye(cfg.n_sizes)[m.size]
    H = np.hstack([oh_i, oh_s, sim[:, None], deg[:, None], svd])
    H = (H - H.mean(0)) / np.maximum(H.std(0), 1e-9)
    return TierBMarket(m, H, cat, eff, {"R1": R1, "R2": R2}, true_logit, p, graph_scale, gamma)


def stated(market, dim, rho, rng, distort=None):
    """Expert's stated per-category logits for one dimension, reliability rho, as an entity vector (centred)."""
    lam = market.eff[dim]
    codes = market.cat[dim]
    w = np.bincount(codes, minlength=len(lam)) / len(codes)
    sd_true = np.sqrt(w @ (lam - w @ lam) ** 2)
    z = (lam - lam.mean()) / lam.std()
    xi = rng.standard_normal(len(lam))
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
    l = (sd_true * s)[codes]
    return l - l.mean()


THETAS = (0.0, np.pi / 8, np.pi / 4, 3 * np.pi / 8, np.pi / 2)


def make_experts(market, rng):
    i9, r9 = stated(market, "ind", 0.9, rng), stated(market, "R", 0.9, rng)
    iw, rw = stated(market, "ind", -0.5, rng), stated(market, "R", -0.5, rng)
    iz, rz = stated(market, "ind", 0.0, rng), stated(market, "R", 0.0, rng)
    codes = market.cat["R"]
    perm = rng.permutation(KH)
    lvals = np.zeros(KH)
    for k in range(KH):
        lvals[k] = r9[codes == k].mean() if np.any(codes == k) else 0.0
    sh = lvals[perm][codes]
    ex = {"E1": [r9], "E2": [i9], "E4": [rw], "E5": [r9, stated(market, "C", -0.5, rng)],
          "E6a": [stated(market, "R", 0.9, rng, "cube")], "E6b": [stated(market, "R", 0.9, rng, "tanh")],
          "E1sh": [sh - sh.mean()]}
    for j, t in enumerate(THETAS):
        for tag, (a, b) in {"E3": (i9, r9), "E3w": (iw, rw), "E3z": (iz, rz)}.items():
            ex[f"{tag}_{j}"] = [c for c in (np.cos(t) * a, np.sin(t) * b) if np.linalg.norm(c) > 1e-9]
    return ex


def laplacian_features(A, m=64):
    """Top-m smoothest eigenvectors (smallest eigenvalues) of the normalised Laplacian of A."""
    L = normalized_laplacian(A).toarray()
    vals, vecs = np.linalg.eigh(L)
    return vals[:m], vecs[:, :m]
