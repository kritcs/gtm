"""Pure arithmetic for frozen, equal-capacity selections. No data loading or fitting.

Synthetic prediction and pass rule: both unrestricted endpoints must equal
extrema over all binary completions, and the tipping count must equal the
smallest successful adverse subset size. No empirical prediction here.

Use one entry per distinct household x category x target wave. Jointly missing
checklists are allowed: different categories may co-occur. If multiple entries
share the *same binary outcome*, first collapse their signed coefficients.
Check equal capacity separately within each constrained decision set. Pooled
bounds do not verify within-set balance. No independence, response model,
survey weights, sampling intervals or causal effects are implied.
"""
from itertools import chain
from math import fsum, isclose, isfinite

import numpy as np


def _vector(values):
    a = np.asarray(values)
    if a.ndim != 1 or a.dtype.kind not in "biuf" or np.ma.is_masked(values):
        raise ValueError("expected a real numeric vector with explicit NaN for missing")
    return a.astype(float, copy=False)


def _inputs(y, action, reference):
    y, a, b = map(_vector, (y, action, reference))
    if not y.shape == a.shape == b.shape:
        raise ValueError("vectors must have the same length")
    if not np.all((y == 0) | (y == 1) | np.isnan(y)):
        raise ValueError("outcomes must be 0, 1 or NaN")
    if any(not np.all((p >= 0) & (p <= 1)) for p in (a, b)):
        raise ValueError("inclusion probabilities must be in [0, 1]")
    capacity = fsum(a)
    if not isclose(capacity, fsum(b), rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError("policies must have equal total capacity")
    return y, a - b, capacity


def bounds(y, action, reference):
    """Sharp extrema of sum((action - reference) * y) in expected hit units.

    For a missing binary outcome with coefficient d, the two possible
    contributions are 0 and d. Selecting each smaller contribution jointly
    attains the lower endpoint; selecting each larger attains the upper.
    Intermediate points need not be attainable. Losses and minus masses are
    positive magnitudes. Known net is only the observed part of the sum.
    """
    y, d, capacity = _inputs(y, action, reference)
    missing = np.isnan(y)
    hits = y == 1
    plus, minus = d > 0, d < 0
    up, down = missing & plus, missing & minus
    return dict(
        n=y.size, known=int((~missing).sum()), unknown=int(missing.sum()),
        known_positive=int(hits.sum()), known_negative=int((y == 0).sum()),
        n_changed=int((d != 0).sum()),
        n_unknown_plus=int(up.sum()), n_unknown_minus=int(down.sum()),
        capacity=capacity,
        known_gains=fsum(d[hits & plus]), known_losses=-fsum(d[hits & minus]),
        known_net=fsum(d[hits]),
        known_plus_mass=fsum(d[~missing & plus]),
        known_minus_mass=-fsum(d[~missing & minus]),
        unknown_plus_mass=fsum(d[up]), unknown_minus_mass=-fsum(d[down]),
        lower=fsum(d[hits | down]), upper=fsum(d[hits | up]),
    )


def tipping(y, action, reference):
    """Minimum missing adverse positives compatible with a nonpositive total.

    The adverse excess (missing losses minus missing gains) must reach known
    net. For a given count, taking the largest adverse weights maximizes loss.
    This extremal construction permits no favorable missing positives. It is
    an existence diagnostic, not an imputation. Counts refer to cells, not
    households. None means even the worst completion cannot erase the gain.
    """
    y, d, _ = _inputs(y, action, reference)
    observed = d[y == 1]
    net = fsum(observed)
    adverse = np.sort(d[np.isnan(y) & (d < 0)])
    count = None
    if net <= 0:
        count = 0
    elif fsum(chain(observed, adverse)) <= 0:
        lo, hi = 1, len(adverse)
        while lo < hi:
            mid = (lo + hi) // 2
            if fsum(chain(observed, adverse[:mid])) <= 0:
                hi = mid
            else:
                lo = mid + 1
        count = lo
    return dict(adverse_excess_threshold=net, min_adverse_positives=count)


def risk_ratio_bounds(y, action, reference, gamma):
    """Conditional mean sensitivity only, in expected extra hits.

    On each sign separately, assume the |d|-weighted missing event probability
    lies between the corresponding known weighted rate divided and multiplied
    by gamma, clipped to [0,1]. A known rate of zero forces zero missing risk
    for any finite gamma. Without known mass on a side, leave it unrestricted.
    These are sharp for the assumed means (constant marginal probabilities
    suffice), not finite binary completion bounds or confidence intervals.
    Pooling imposes a pooled assumption. Apply per stratum for local assumptions.
    """
    gamma = float(gamma)
    if not isfinite(gamma) or gamma < 1:
        raise ValueError("gamma must be finite and at least one")
    b = bounds(y, action, reference)

    def rates(mass, hits):
        if mass == 0:
            return None, 0.0, 1.0
        rate = hits / mass
        return rate, rate / gamma, min(1.0, rate * gamma)

    rp, lp, hp = rates(b["known_plus_mass"], b["known_gains"])
    rm, lm, hm = rates(b["known_minus_mass"], b["known_losses"])
    p, m = b["unknown_plus_mass"], b["unknown_minus_mass"]
    return dict(gamma=gamma, known_plus_rate=rp, known_minus_rate=rm,
                lower=fsum([b["known_net"], p * lp, -m * hm]),
                upper=fsum([b["known_net"], p * hp, -m * lm]))
