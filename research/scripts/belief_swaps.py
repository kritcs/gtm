"""Outcome-blind matching for the registered belief swap screens.

Supply eligible rows with unique string (u, i) keys and interior probabilities.
Match within origin, source and exposure, fixing the person, film or person
and response second. Require different (stars, sure), baseline logits within
0.5 and system scores within 0.5 stars (or both missing). Greedily consume
edges by increasing logit distance, breaking ties by the two ordered keys.
This need not maximize the number of pairs. No scoring or experiment here.
"""
import numpy as np
from scipy.special import logit


_KEYS = {'user': ['u'], 'movie': ['i'], 'slate': ['u', 't']}
# Allow the one-ulp round trip logit(expit(0.5)) at the inclusive boundary.
_LIMIT = np.nextafter(0.5, np.inf)


def pairs(df, mode):
    """Return an (n, 2) integer array of disjoint input row positions."""
    if mode not in _KEYS:
        raise ValueError(f'unknown matching mode: {mode}')
    keys = _KEYS[mode] + ['T', 'source', 'exposed']
    cols = ['u', 'i', 'stars', 'sure', 'system', 'p'] + keys[1:]
    rows = df[cols].reset_index(drop=True).sort_values(['u', 'i'])
    if rows.duplicated(['u', 'i']).any():
        raise ValueError('expected unique (u, i) keys')
    p = rows.p.to_numpy(dtype=float)
    if not ((p > 0) & (p < 1)).all():
        raise ValueError('expected probabilities strictly between zero and one')
    z = logit(p)
    system = rows.system.to_numpy(dtype=float, na_value=np.nan)
    stars, sure = rows.stars.to_numpy(), rows.sure.to_numpy()
    used = np.zeros(len(rows), dtype=bool)
    chosen = []
    # Exact strata are independent. Sweep each sorted logit window and
    # retain only eligible edges. Integers in this order are key ranks.
    for group in rows.groupby(keys, sort=False, observed=True).indices.values():
        if len(group) < 2:
            continue
        order = group[np.argsort(z[group])]
        left, right = [], []
        end = 1
        for start, a in enumerate(order[:-1]):
            end = max(end, start + 1)
            while end < len(order) and z[order[end]] - z[a] <= _LIMIT:
                end += 1
            b = order[start + 1:end]
            different = (stars[b] != stars[a]) | (sure[b] != sure[a])
            close = (np.isnan(system[b]) if np.isnan(system[a])
                     else np.abs(system[b] - system[a]) <= 0.5)
            b = b[different & close]
            if len(b):
                left.append(np.minimum(a, b))
                right.append(np.maximum(a, b))
        if not left:
            continue
        lo, hi = np.concatenate(left), np.concatenate(right)
        distance = np.abs(z[lo] - z[hi])
        for j in np.lexsort((hi, lo, distance)):
            a, b = lo[j], hi[j]
            if not (used[a] or used[b]):
                used[a] = used[b] = True
                chosen.append((distance[j], a, b))
    ranks = np.array([(a, b) for _, a, b in sorted(chosen)], dtype=int)
    return rows.index.to_numpy(dtype=int)[ranks.reshape(-1, 2)]
