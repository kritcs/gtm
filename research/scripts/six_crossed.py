"""Algebra helper only. No data access or empirical predictions.

Synthetic checks must match literal rectangle averages and exhaustive binary
completions and be invariant to additive household and category shifts.
Any discrepancy beyond floating point tolerance fails. Register empirical
hypotheses, cohort, residual fits and aggregation separately before scoring.
"""
from dataclasses import dataclass
from math import comb

import numpy as np


@dataclass(frozen=True)
class Crossed:
    """A full block's conditional identification interval and affine score."""

    weights: np.ndarray
    offset: float
    lower: float
    upper: float
    n: int
    missing: int
    incomplete: int
    pairs: int  # total rectangles, including those touching missing reports

    @property
    def score(self) -> float | None:
        """Point value if both computed endpoints agree at machine precision."""
        return self.lower if self.lower == self.upper else None


def crossed(x, y, baseline) -> Crossed:
    """Average product of crossed differences in x and (y - baseline).

    Call once per phase and origin wave. Supply aligned n by 6 arrays, one
    row per distinct household in the frozen cohort. Columns are appliances,
    electronics, furniture, home work, vehicles, travel in the same order.
    x is a forward forecast residual in probability units. baseline contains
    frozen report predictions for *all* cells. y contains 0, 1 or NaN.
    No filtering, fitting or sorting here. Caller checks IDs and chronology.

    For a completed y, score = offset + sum(weights * y). Bounds allow
    arbitrary independent choices of the unknown binary values, without
    assuming statistical independence or random response.
    """
    x, y, baseline = (np.asarray(a, dtype=float) for a in (x, y, baseline))
    if x.ndim != 2 or x.shape[1] != 6 or x.shape[0] < 2:
        raise ValueError("need at least two households and six categories")
    if y.shape != x.shape or baseline.shape != x.shape:
        raise ValueError("unaligned array shapes")
    if not np.isfinite(x).all() or not np.isfinite(baseline).all():
        raise ValueError("forecast residual and baseline must be finite throughout")
    unknown = np.isnan(y)
    if not (unknown | (y == 0) | (y == 1)).all():
        raise ValueError("report must be binary or NaN")

    n, k = x.shape
    # Complete-graph difference Gram matrices are n H_n and k H_k.
    # H is a centering projector, so both can act on x alone.
    within = x - x.mean(axis=1, keepdims=True)
    interaction = within - within.mean(axis=0, keepdims=True)
    weights = (4 / ((n - 1) * (k - 1))) * interaction
    offset = -float(np.sum(weights * baseline))
    fixed = offset + float(np.sum(weights[~unknown] * y[~unknown]))
    free = weights[unknown]
    lower = fixed + float(np.minimum(free, 0).sum())
    upper = fixed + float(np.maximum(free, 0).sum())
    weights.setflags(write=False)
    return Crossed(weights, offset, lower, upper, n, int(unknown.sum()),
                   int(unknown.any(axis=1).sum()), comb(n, 2) * comb(k, 2))
