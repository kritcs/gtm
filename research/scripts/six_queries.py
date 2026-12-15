"""Outcome-blind support queries for the transfer study."""

from hashlib import sha256
from operator import index

import numpy as np
from scipy.special import expit


def _order(tag, u, seeds):
    """Ascending SHA256, with ascending integer ID as a collision fallback."""
    ids = [str(int(i)).encode("ascii") for i in u]
    order = np.empty((seeds, len(ids)), dtype=np.intp)
    for seed in range(1, seeds + 1):
        prefix = f"{tag}:{seed}:".encode("ascii")
        # u is already sorted, and Python's sort is stable.
        order[seed - 1] = sorted(range(len(ids)),
                                 key=lambda j: sha256(prefix + ids[j]).digest())
    return order


def _gain(inv, x, v):
    """Drop in the last diagonal of inverse precision after adding v xx'."""
    z = inv @ x.T
    leverage = np.einsum("sij,ji->sj", z, x)
    return v * z[:, -1] ** 2 / (1 + v * leverage)


def queries(u, b, d, method, seeds=100, k=20, probability=None):
    """Return input row positions and conditional draw probabilities (seeds, k).

    u contains unique person IDs, b baseline logits and d full minus baseline
    logits, after clipping probabilities upstream. Row i uses seed i+1.
    Prefixes are nested. Probabilities condition on prior selections, with
    the greedy tie order fixed. They are not marginal inclusion probabilities.
    """
    seeds, k = index(seeds), index(k)
    u, b, d = np.asarray(u), np.asarray(b, float), np.asarray(d, float)
    if u.ndim != 1 or u.dtype.kind not in "iu" or np.unique(u).size != u.size:
        raise ValueError("expected distinct integer person IDs")
    if any(a.shape != u.shape or not np.isfinite(a).all() for a in (b, d)):
        raise ValueError("expected aligned finite logit vectors")
    if seeds < 1 or not 0 <= k <= len(u):
        raise ValueError("need positive seed count and enough people for the budget")
    if method not in ("uniform", "uncertainty", "gap", "high", "js"):
        raise ValueError("unknown query method")

    pos = u.argsort()
    u, b, d = u[pos], b[pos], d[pos]
    n = len(u)
    draw = _order("draw", u, seeds)
    if method == "uniform":
        return pos[draw[:, :k]], np.tile(1. / (n - np.arange(k)), (seeds, 1))

    # The first remaining item of a hidden uniform permutation is uniform
    # even after deletions by an independent greedy rule. Never use the draw
    # permutation to break ties, which would leak information about it.
    tie = _order("tie", u, seeds)
    rank = draw.argsort(axis=1)
    rows = np.arange(seeds)
    idx = np.empty((seeds, k), dtype=np.intp)
    probs = np.empty((seeds, k))
    p = expit(b + d)
    if probability is not None:
        direct = np.asarray(probability, dtype=float)
        if direct.shape != p.shape or not np.allclose(direct[pos],p,atol=1e-12,rtol=0):
            raise ValueError("inconsistent probability")
        p = direct[pos]
    if method == "uncertainty":
        x = np.column_stack((np.ones(n), b, d))
        v = p * (1 - p)
        inv = np.tile(np.eye(3), (seeds, 1, 1))
    elif method == "js":
        from scipy.special import xlogy
        q = expit(b)
        def entropy(x):
            return -xlogy(x,x)-xlogy(1-x,1-x)
        gains = entropy(.5*(p+q)) - .5*(entropy(p)+entropy(q))
        score = np.broadcast_to(gains, rank.shape)
    else:
        score = np.broadcast_to(abs(d) if method == "gap" else p, rank.shape)

    for t in range(k):
        if method == "uncertainty":
            score = _gain(inv, x, v)
        available = np.where(rank < n, score, -np.inf)
        best = tie[rows, available[rows[:, None], tie].argmax(axis=1)]
        explore = [sha256(f"explore:{s}:{t + 1}".encode("ascii")).digest()[0] < 64
                   for s in range(1, seeds + 1)]
        chosen = np.where(explore, rank.argmin(axis=1), best)
        idx[:, t] = pos[chosen]
        probs[:, t] = .25 / (n - t) + .75 * (chosen == best)
        rank[rows, chosen] = n
        if method == "uncertainty":
            # Sherman-Morrison for the selected row, including exploratory draws.
            z = (inv @ x[chosen, :, None])[:, :, 0]
            factor = v[chosen] / (1 + v[chosen] * (z * x[chosen]).sum(axis=1))
            inv -= factor[:, None, None] * (z[:, :, None] * z[:, None, :])
    return idx, probs
