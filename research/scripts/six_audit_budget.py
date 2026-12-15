"""Outcome-free follow-up design. Numerical helper only, no experiment or I/O."""
from numbers import Integral
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def _binary_pair(a, k):
    """Take shared rows first by dominance, then balance the two residual counts."""
    left, right = a.T == 1
    both = np.flatnonzero(left & right)
    if k <= len(both):
        return both[:k]
    x = np.flatnonzero(left & ~right)
    y = np.flatnonzero(right & ~left)
    k -= len(both)
    # With i left-only audits the widths are len(x)-i and len(y)-k+i.
    # Their maximum is minimized at a feasible integer nearest the crossing.
    crossing = (len(x) - len(y) + k) // 2
    i = min(k, len(x), max(0, k - len(y), crossing))
    return np.concatenate((both, x[:i], y[:k-i]))


def _solve(a, k):
    # Scale so even very small common units remain visible to HiGHS.
    # x_i indicates selection. Each constraint is sum_i a_ij x_i + t >= total_j.
    n = len(a)
    a = a / a.max()
    a = a / a.sum(axis=0).max() * 10000
    total = a.sum(axis=0)
    coverage = np.column_stack((a.T, np.ones(a.shape[1])))
    with warnings.catch_warnings():
        # SciPy forwards these HiGHS controls after warning about its own API.
        warnings.filterwarnings("ignore", "Unrecognized options detected.*", RuntimeWarning)
        result = milp(
            np.r_[np.zeros(n), 1.],
            integrality=np.r_[np.ones(n), 0],
            bounds=Bounds(0, np.r_[np.ones(n), np.inf]),
            constraints=[
                LinearConstraint(coverage, total, np.inf),
                LinearConstraint(np.r_[np.ones(n), 0], k, k),
            ],
            options=dict(threads=1, random_seed=0, mip_rel_gap=0., mip_abs_gap=0.,
                         mip_feasibility_tolerance=1e-9, time_limit=30.),
        )
    if result.status != 0 or not result.success:
        if "HiGHS Status 0: Not Set" in result.message:
            raise RuntimeError("HiGHS did not start. Use a fresh process if another "
                               "solver initialized HiGHS with a different thread count.")
        raise RuntimeError(f"Audit optimization failed: {result.message}")
    x = result.x[:-1]
    picked = x > .5
    width = a[~picked].sum(axis=0).max()
    # 1e-8 of maximum initial width. Independently check the actual subset
    # against both bounds, including the case of zero reported objective.
    if not (picked.sum() == k and np.max(np.abs(x - picked)) <= 1e-7
            and 0 <= result.mip_gap <= 1e-8
            and abs(width - result.fun) <= 1e-4
            and abs(width - result.mip_dual_bound) <= 1e-4):
        raise RuntimeError("Audit optimum failed integrality, gap or width checks")
    return np.flatnonzero(picked)


def choose(mass, budget):
    """Return sorted selected row indices, remaining column widths and their max.

    Each row gives one account's summed absolute missing-cell coefficients
    for every contrast. An audit resolves the whole row. Nonnegative entries
    imply some optimum spends the full budget up to the number of useful rows.
    """
    a = np.asarray(mass)
    if a.ndim != 2 or not a.shape[1] or a.dtype.kind not in "buif":
        raise ValueError("Expected a real account-by-contrast matrix")
    a = a.astype(float, copy=False)
    if not np.isfinite(a).all() or (a < 0).any():
        raise ValueError("Mass must be finite and nonnegative")
    if isinstance(budget, bool) or not isinstance(budget, Integral) or budget < 0:
        raise ValueError("Budget must be a nonnegative integer")
    rows = np.flatnonzero(a.any(axis=1))
    k = min(int(budget), len(rows))
    if k == 0 or k == len(rows):
        selected = rows[:k]
    elif a.shape[1] == 2 and ((a == 0) | (a == 1)).all():
        selected = np.sort(_binary_pair(a, k))
    else:
        selected = rows[_solve(a[rows], k)]
    remaining = np.ones(len(a), dtype=bool)
    remaining[selected] = False
    residual = a[remaining].sum(axis=0)
    if not np.isfinite(residual).all():
        raise OverflowError("Remaining width exceeds floating-point range")
    return selected, residual, float(residual.max())
