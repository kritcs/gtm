"""Donor assignment helper only. No data access or empirical scoring.

Synthetic checks fail if pair selection violates the calipers or tie order,
depends on row order or unrelated columns, or fails to form an involution.
"""
from hashlib import sha256

import numpy as np
import pandas as pd
from scipy.special import logit


def match(df: pd.DataFrame) -> np.ndarray:
    """Return donor row positions within one wave and category.

    Greedily take the closest remaining pair by maximum caliper fraction.
    Break ties lexicographically by the pair's ordered SHA256 digests of
    decimal respondent IDs. Leave unmatched positions fixed. Only u, prior,
    base and enthusiasm are read. The caller supplies one row per respondent.
    """
    donors = np.arange(len(df))
    if df.empty:
        return donors
    ids = df["u"]
    if not pd.api.types.is_integer_dtype(ids) or ids.hasnans or not ids.is_unique:
        raise ValueError("u must contain distinct integer respondent IDs")
    if not df["prior"].isin([0, 1]).all():
        raise ValueError("prior must be binary")
    prior = df["prior"].to_numpy(dtype=int)
    base = df["base"].to_numpy(dtype=float)
    mean = df["enthusiasm"].to_numpy(dtype=float)
    if not (((0 <= base) & (base <= 1) & (0 <= mean) & (mean <= 1)).all()):
        raise ValueError("base and enthusiasm must be finite probabilities")
    risk = logit(np.clip(base, 1e-7, 1 - 1e-7))

    keys = [sha256(str(int(u)).encode()).digest() for u in ids]
    order = np.asarray(sorted(range(len(df)), key=keys.__getitem__))
    # Separate strata share no endpoints, so greedy choice commutes across them.
    for value in (0, 1):
        rows = order[prior[order] == value]
        i, j = np.triu_indices(len(rows), k=1)
        left, right = rows[i], rows[j]
        distance = np.maximum(np.abs(mean[left] - mean[right]) / .10,
                              np.abs(risk[left] - risk[right]) / .30)
        # Allow roundoff at the inclusive boundaries. The upper triangle
        # already lists edges in hash order, preserved by the stable sort.
        edges = np.flatnonzero(distance <= 1 + 1e-14)
        edges = edges[np.argsort(distance[edges], kind="stable")]
        remaining = len(rows)
        for edge in edges:
            a, b = left[edge], right[edge]
            if donors[a] == a and donors[b] == b:
                donors[a], donors[b] = b, a
                remaining -= 2
                if remaining < 2:
                    break
    return donors
