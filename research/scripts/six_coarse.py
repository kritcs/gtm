"""Synthetic arithmetic checks only. No data access, fitting or outcome selection.

Pass iff the threshold matches literal search over observed cutoffs and the
retention endpoints match extrema over all common binary completions.
"""


from math import fsum, isclose

import numpy as np


def _vector(values):
    a = np.asarray(values)
    if a.ndim != 1 or a.dtype.kind not in "biuf" or np.ma.is_masked(values):
        raise ValueError("expected a numeric vector with explicit NaN for missing")
    return a.astype(float, copy=False)


def _probabilities(values):
    a = _vector(values)
    if not np.all((0 <= a) & (a <= 1)):
        raise ValueError("expected finite values in [0, 1]")
    return a


def threshold(p):
    """Choose the largest observed cutoff closest to 10% at or above it.

    Caller supplies only strictly earlier eligible forecasts for one category.
    """
    p = _probabilities(p)
    if not p.size:
        raise ValueError("threshold requires historical support")
    cutoffs, counts = np.unique(p, return_counts=True)
    # Integer distances avoid rounding a tie away. Search high to low.
    distance = np.abs(10 * np.cumsum(counts[::-1]) - p.size)
    return float(cutoffs[::-1][distance.argmin()])


def retention(y, full, compressed, base, ratio=0.8):
    """Sharp bounds on (compressed - base) - ratio * (full - base) in hit units.

    Supply frozen inclusion probabilities, one row per distinct binary outcome
    shared across policies. Apply quota and averaging weights and combine repeat
    keys first for a mean per slot. Verify capacity within each decision set
    before pooling, as only total capacity is checked here.

    Missing outcomes (NaN) permit every joint binary assignment. Combining the
    policy weights first gives each unknown one coefficient. Setting exactly
    the negative-coefficient unknowns to one attains the minimum, and choosing
    the positive ones attains the maximum. Both masses are unsigned.
    """
    y = _vector(y)
    full, compressed, base = map(_probabilities, (full, compressed, base))
    if not y.shape == full.shape == compressed.shape == base.shape:
        raise ValueError("vectors must have the same length")
    if not np.all((y == 0) | (y == 1) | np.isnan(y)):
        raise ValueError("expected binary outcomes or NaN")
    if np.ndim(ratio) != 0:
        raise ValueError("expected a scalar retention fraction")
    ratio = float(_probabilities([ratio])[0])
    capacity = fsum(base)
    for policy in (full, compressed):
        if not isclose(fsum(policy), capacity, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError("policies must have equal capacity")

    d = (compressed - base) - ratio * (full - base)
    hits = y == 1
    plus = np.isnan(y) & (d > 0)
    minus = np.isnan(y) & (d < 0)
    return dict(
        known_net=fsum(d[hits]),
        lower=fsum(d[hits | minus]),
        upper=fsum(d[hits | plus]),
        missing_plus_mass=fsum(d[plus]),
        missing_minus_mass=fsum(-d[minus]),
    )
