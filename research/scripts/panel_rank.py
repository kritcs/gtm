"""65. Rank reassignment arithmetic. Compare to independent triple and
all-budget checks in panel_audit. Require agreement within 1e-9 on all
complete rosters and endpoint completions. Does not access the data.
"""
from collections import defaultdict
from math import fsum, isfinite
from statistics import mean


def blocks(xs):
    buckets = defaultdict(list)
    for i, x in enumerate(xs):
        buckets[x].append(i)
    start = 0
    for value in sorted(buckets, reverse=True):
        group = buckets[value]
        yield start, group
        start += len(group)


def picks(xs, k):
    """Probability of selection under uniform random boundary tie breaking."""
    out = [0.0]*len(xs)
    for start, group in blocks(xs):
        take = min(max(k-start, 0), len(group))
        for i in group:
            out[i] = take/len(group)
    return out


def extremes(terms):
    """Pairs of contributions for outcomes zero and one, or a singleton."""
    return [fsum(map(fn, terms)) for fn in (min,max)]


def compare(b,c,y,k):
    """Return score differences as per-item improvements and hit totals.

    Assignment uses common score values. Sort the blend, allocate those
    scores following baseline order and take the expected squared loss
    over the ties of the baseline. Capacity uses the original baseline
    ordering even if two assigned values are equal.
    """
    n = len(y)
    if (not n or len(b)!=n or len(c)!=n or any(v not in (0,1,None) for v in y)
            or type(k)!=int or not 0<=k<=n or
            any(not isfinite(v) or not 0<=v<=1 for x in (b,c) for v in x)):
        raise ValueError("invalid forecast roster")
    old, new = picks(b,k),picks(c,k)
    delta = [a-z for a,z in zip(new,old)]
    ordered = sorted(c,reverse=True)
    q = [0.0]*n
    for start,group in blocks(b):
        center = mean(ordered[start:start+len(group)])
        for i in group:
            q[i]=center
    if abs(fsum(q)-fsum(c))>1e-10:
        raise ValueError("score mass changed")
    metrics = {"hits":[], "total":[], "assignment":[], "distribution":[]}
    for i,v in enumerate(y):
        yes = [v] if v is not None else [0,1]
        hits = [delta[i]*t for t in yes]
        # Globally the sums of squared scores cancel under permutation.
        # This is a linear contrast, not a loss evaluated at mean(Q).
        assignment = [2*(c[i]-q[i])*t/n for t in yes]
        total = [((b[i]-t)**2-(c[i]-t)**2)/n for t in yes]
        metrics['hits'].append(hits)
        metrics['assignment'].append(assignment)
        metrics['total'].append(total)
        metrics['distribution'].append([a-z for a,z in zip(total,assignment)])
    out={name:extremes(terms) for name,terms in metrics.items()}
    out.update(n=n,missing=y.count(None),slots=k,changes=fsum(max(0,d) for d in delta),
               gained=fsum(max(0,d) for d,t in zip(delta,y) if t==1),
               lost=fsum(max(0,-d) for d,t in zip(delta,y) if t==1))
    return out
