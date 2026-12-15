"""Batched decision arithmetic for one roster with shared outcomes.

Synthetic pass rule: match decimal SHA256 ranking and exhaustive binary
completion extrema, both jointly and separately by seed. No empirical run.
"""
from functools import lru_cache
from hashlib import sha256

import numpy as np


def _array(values, ndim):
    a = np.asarray(values)
    if a.ndim != ndim or not a.size or a.dtype.kind not in "biuf" or np.ma.is_masked(values):
        raise ValueError(f"expected nonempty real {ndim}D input with explicit NaNs")
    return a


@lru_cache(maxsize=8)
def _reverse_order(ids):
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate respondent")
    return np.array(sorted(range(len(ids)), reverse=True,
                           key=lambda i: sha256(str(ids[i]).encode()).digest()))


def actions(u, scores):
    """Return one Boolean top-decile list per row of finite scores."""
    u, scores = _array(u, 1), _array(scores, 2)
    if u.dtype.kind not in "iu" or u.size < 10 or scores.shape[1] != u.size:
        raise ValueError("expected aligned integer IDs and a positive quota")
    if not np.isfinite(scores).all():
        raise ValueError("nonfinite score")
    # Ascending stable sort puts smaller hashes last within each score.
    # This avoids negation overflow for unsigned or minimum integer scores.
    order = _reverse_order(tuple(u.tolist()))
    k = u.size // 10
    chosen = np.argsort(scores[:, order], axis=1, kind="stable")[:, -k:]
    result = np.zeros(scores.shape, dtype=bool)
    np.put_along_axis(result, order[chosen], True, axis=1)
    return result


def contrasts(y, new, old):
    """Per-slot gains and turnover, paired by seed on a single roster.

    Broadcast a fixed one-row policy across the other policy's seeds.
    Primary turnover measures net promoted inclusion mass. The seed_ fields
    average actual turnover and allow a different completion for each seed.
    """
    y, new, old = _array(y, 1), _array(new, 2), _array(old, 2)
    if not np.all((y == 0) | (y == 1) | np.isnan(y)):
        raise ValueError("expected binary outcomes or NaN")
    for a in (new, old):
        if a.shape[1] != y.size or (a.dtype.kind != "b" and not np.all((a == 0) | (a == 1))):
            raise ValueError("expected aligned binary policies")
    k = int(np.count_nonzero(new[0]))
    if not k or any(np.any(np.count_nonzero(a, axis=1) != k) for a in (new, old)):
        raise ValueError("all rows need the same positive capacity")

    # Sum integer differences before taking signs, so cancellations are exact.
    d = new.astype(np.int8, copy=False) - old.astype(np.int8, copy=False)
    slots = k * d.shape[0]
    net = d.sum(axis=0)
    hits = int(net[y == 1].sum())
    unknown = net[np.isnan(y)]
    by_seed = d[:, np.isnan(y)]
    return dict(
        known=hits / slots,
        lower=(hits + int(unknown[unknown < 0].sum())) / slots,
        upper=(hits + int(unknown[unknown > 0].sum())) / slots,
        changed=int(net[net > 0].sum()) / slots,
        seed_lower=(hits - np.count_nonzero(by_seed < 0)) / slots,
        seed_upper=(hits + np.count_nonzero(by_seed > 0)) / slots,
        seed_changed=np.count_nonzero(d > 0) / slots,
    )
