"""Post-result registration for 42. Known 74/16,301 hits, 15 vs 15 top
hits with three gains and three losses. No fresh evidence or decision change.

U1 predicts the log gain per 1,000 rows spans zero under both resamplings.
U2 predicts the top hit gain per 1,000 multi-film user-months does likewise.
Each holds iff BOTH 2.5–97.5 percentile ranges include zero (inclusive),
fails otherwise, and is unavailable if either range is undefined.

Draw 10,000 paired replicates with replacement of all users, then separately
of all origin months, seed 20261215. Keep forecasts fixed. Pool sums before
division, omit and count undefined ratios. Report concentration descriptively.
Rough stability only. Neither axis handles all shared users, films, time
dependence and training overlap. These are not nominal confidence intervals.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261215
DRAWS = 10_000
PATH = Path(__file__).resolve().parents[1] / 'runs/field/belief_predictions.csv'


def read_predictions(path):
    return pd.read_csv(path, usecols=['u', 'i', 'T', 'y', 'p', 'a'],
                       dtype={'u': str, 'i': str}, keep_default_na=False,
                       converters={'p': float, 'a': float})


def decisions(x):
    """One row per user-month, retaining singleton contributions to log gain."""
    keys = ['u', 'T']
    if x.empty or x.duplicated(keys + ['i']).any() or x[keys + ['i']].isin(['']).any().any():
        raise ValueError('empty input, missing key or duplicate movie in decision')
    if not x.y.isin([0, 1]).all() or not ((x[['p', 'a']] > 0) & (x[['p', 'a']] < 1)).all().all():
        raise ValueError('invalid label or probability')
    def score(p):
        return np.where(x.y == 1, np.log(p), np.log1p(-p))

    d = x.assign(log_gain=score(x.a)-score(x.p)).groupby(keys).agg(
        rows=('y', 'size'), hits=('y', 'sum'), log_gain=('log_gain', 'sum'))
    d['decisions'] = (d.rows >= 2).astype(int)
    # Stable lexical order resolves equal maxima independently of input order.
    ordered = x.sort_values('i').reset_index(drop=True)
    groups = ordered.groupby(keys)
    def pick(c):
        return ordered.loc[groups[c].idxmax()].set_index(keys)

    p, a = pick('p'), pick('a')
    d['changed'] = (p.i != a.i).astype(int)
    d['base'] = p.y * d.decisions
    d['rich'] = a.y * d.decisions
    d['gain'] = d.rich - d.base
    d['gained'] = (d.gain > 0).astype(int)
    d['lost'] = (d.gain < 0).astype(int)
    d['nonzero'] = d.gained + d.lost
    return d


def bootstrap(blocks, rng, draws):
    values = blocks[['log_gain', 'rows', 'gain', 'decisions']].to_numpy(dtype=float)
    n = len(values)
    totals = np.empty((draws, 4))
    batch = max(1, 100_000 // n)
    for start in range(0, draws, batch):
        out = totals[start:start+batch]
        sample = rng.integers(n, size=(len(out), n))
        out[:] = values[sample].sum(axis=1)

    def interval(num, den):
        ok = den > 0
        limits = np.percentile(1000*num[ok]/den[ok], [2.5, 97.5]).tolist() if ok.any() else None
        return dict(percentiles=limits, undefined=int((~ok).sum()))

    concentration = {}
    for c in ['changed', 'nonzero', 'gained', 'lost']:
        counts = blocks[c]
        concentration[c] = dict(blocks=int((counts > 0).sum()), maximum=int(counts.max()))
    return dict(blocks=n, concentration=concentration,
                log_per_1000=interval(*totals.T[:2]), top_per_1000=interval(*totals.T[2:]))


def report(x, draws=DRAWS):
    d = decisions(x)
    pooled = d.sum().to_dict()
    pooled = {k: v if k == 'log_gain' else int(v) for k, v in pooled.items()}
    pooled['log_per_1000'] = 1000*pooled['log_gain']/pooled['rows']
    pooled['top_per_1000'] = 1000*pooled['gain']/pooled['decisions'] if pooled['decisions'] else None
    rng = np.random.default_rng(SEED)
    axes = {name: bootstrap(d.groupby(level=key).sum(), rng, draws)
            for name, key in [('user', 'u'), ('month', 'T')]}

    def holds(metric):
        ranges = [axis[metric]['percentiles'] for axis in axes.values()]
        return None if None in ranges else all(lo <= 0 <= hi for lo, hi in ranges)

    return dict(seed=SEED, draws=draws, pooled=pooled, stability=axes,
                holds=dict(U1=holds('log_per_1000'), U2=holds('top_per_1000')))


if __name__ == '__main__':
    print(json.dumps(report(read_predictions(PATH)), indent=2, allow_nan=False))
