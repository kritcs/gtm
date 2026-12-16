"""65. Independent arithmetic for complete binary forecast rosters.

Predict agreement within absolute 1e-9 on both expected top-k hit totals
and the assignment component of Brier improvement. The latter must also
equal the sum of score-gap-weighted hit gains over all capacities. Any
discrepancy beyond tolerance fails the audit. No data loading or fitting.
"""
from math import fsum, isclose


def _ranks(scores):
    """Each item is equally likely to occupy any of these zero-based ranks."""
    spans = []
    for score in scores:
        above = sum(other > score for other in scores)
        tied = sum(other == score for other in scores)
        spans.append(range(above, above + tied))
    return spans


def _hits(spans, labels, size):
    return fsum(min(max(size - ranks.start, 0), len(ranks)) / len(ranks)
                for ranks, label in zip(spans, labels, strict=True) if label)


def check(b, c, y, k):
    """Compare baseline b and blend c at the same capacity on one roster.

    Q places descending c values in b rank order with uniform tie breaking.
    Average squared losses over possible positions, including when tied
    baseline items receive distinct scores. All labels must be observed.
    """
    n = len(b)
    if not n or len(c) != n or len(y) != n:
        raise ValueError("expected equal nonempty vectors")
    if type(k) is not int or not 0 <= k <= n:
        raise ValueError("capacity must be an integer between zero and roster size")
    if any(v not in (0, 1) for v in y):
        raise ValueError("expected complete binary outcomes")
    if any(not 0 <= p <= 1 for vector in (b, c) for p in vector):
        raise ValueError("expected probabilities in [0,1]")

    baseline, blend = _ranks(b), _ranks(c)
    ordered = sorted(c, reverse=True)
    q_loss = fsum(fsum((ordered[j] - label)**2 for j in ranks) / len(ranks)
                  for ranks, label in zip(baseline, y, strict=True))
    c_loss = fsum((p - label)**2 for p, label in zip(c, y, strict=True))
    assignment = (q_loss - c_loss) / n

    # Equal score multisets cancel the squared-score terms. Total hits
    # coincide at n, leaving just the n-1 interior score gaps.
    weighted = (2 / n) * fsum(
        (ordered[j - 1] - ordered[j])
        * (_hits(blend, y, j) - _hits(baseline, y, j))
        for j in range(1, n)
    )
    if not isclose(assignment, weighted, abs_tol=1e-9, rel_tol=0):
        raise ArithmeticError("Brier assignment and weighted hit gains disagree")
    return dict(baseline=_hits(baseline, y, k), blend=_hits(blend, y, k),
                assignment=assignment)
