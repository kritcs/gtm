"""62. Independent exact check for court rankings and missing outcomes.

Predict exact equality with the main scorer on each selection probability,
paired hit interval and mean Brier improvement interval. Any mismatch fails.
No inputs, shared scoring helpers or fitted parameters are loaded here.
"""
from fractions import Fraction
from itertools import combinations


def _nine(values):
    result = tuple(map(Fraction, values))
    if len(result) != 9:
        raise ValueError("expected nine positions")
    return result


def marginals(scores):
    """Count inclusion across all maximum-score triples, including tied triples."""
    values = _nine(scores)
    totals = {(i, j, k): values[i] + values[j] + values[k]
              for i, j, k in combinations(range(9), 3)}
    optimum = max(totals.values())
    support = [triple for triple, total in totals.items() if total == optimum]
    return [Fraction(sum(i in triple for triple in support), len(support))
            for i in range(9)]


def _complete(challenger, reference, y, contribution):
    """Enumerate every completion. Both policies see the same realized vote."""
    left, right = _nine(challenger), _nine(reference)
    if any(p < 0 or p > 1 for p in left + right):
        raise ValueError("invalid probability")
    fixed, missing = Fraction(0), []
    for a, b, vote in zip(left, right, y, strict=True):
        if vote is None:
            missing.append((contribution(a, b, 0), contribution(a, b, 1)))
        elif vote in (0, 1):
            fixed += contribution(a, b, int(vote))
        else:
            raise ValueError("invalid outcome")
    totals = [fixed]
    for options in missing:
        totals = [total + value for total in totals for value in options]
    return min(totals), max(totals)


def bounds(challenger, reference, y):
    """Expected hit gain for two top-three marginal inclusion vectors."""
    a, b = _nine(challenger), _nine(reference)
    if sum(a) != 3 or sum(b) != 3:
        raise ValueError("expected three selections per policy")
    return _complete(a, b, y, lambda x, z, v: x * v - z * v)


def brier_bounds(challenger, reference, y):
    """Mean squared error of the reference minus that of the challenger."""
    return _complete(challenger, reference, y,
                     lambda x, z, v: ((z - v) ** 2 - (x - v) ** 2) / 9)
