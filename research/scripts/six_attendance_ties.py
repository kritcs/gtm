"""Pure quota and pairwise ranking metrics for complete attendance records."""

import numpy as np


def _vector(values, name):
    a = np.asarray(values)
    if a.ndim != 1 or a.dtype.kind not in "iuf" or not np.isfinite(a).all():
        raise ValueError(f"{name} must be a finite real numeric vector")
    return a


def allocation(s, k):
    """Marginal probabilities under uniform random ordering of exact score ties."""
    s = _vector(s, "s")
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)) or not 0 <= k <= len(s):
        raise ValueError("k must be an integer from zero through the cohort size")
    if k == 0:
        return np.zeros(len(s), dtype=np.float64)
    idx = len(s) - int(k)
    cutoff = np.partition(s, idx)[idx]
    weights = (s > cutoff).astype(np.float64)
    tied = s == cutoff
    weights[tied] = (int(k) - int(weights.sum())) / np.count_nonzero(tied)
    return weights


def exactpair(p, y, history):
    """Pool distinct-outcome pairs within exact past4 strata, one vote per pair.

    A forecast tie earns half credit. A stratum with no informative pairs
    contributes no votes. The caller applies cohort and completeness filters.
    """
    p = _vector(p, "p")
    y = _vector(y, "y")
    history = _vector(history, "history")
    if not len(p) == len(y) == len(history):
        raise ValueError("forecast, outcome and history lengths must match")
    for counts in (y, history):
        if np.any((counts < 0) | (counts > 28) | (counts != np.floor(counts))):
            raise ValueError("visits and past4 must be integer counts from 0 to 28")

    concordant = discordant = tied = 0
    for h in np.unique(history):
        mask = history == h
        forecasts, outcomes = p[mask], y[mask]
        # Orient every eligible pair from the higher outcome to the lower.
        for pred, outcome in zip(forecasts, outcomes):
            lower = forecasts[outcomes < outcome]
            concordant += np.count_nonzero(pred > lower)
            discordant += np.count_nonzero(pred < lower)
            tied += np.count_nonzero(pred == lower)
    total = concordant + discordant + tied
    return dict(concordant=concordant, discordant=discordant, tied=tied, total=total,
                score=(concordant + 0.5 * tied) / total if total else None)
