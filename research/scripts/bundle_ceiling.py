"""Development reanalysis only. Predict tower and nearby each pass the grouped
screen (>=1 perfect extra hit/100 answers above best fixed, positive gain at
70%, both signs on >=2 dates), but each loses at least one oracle hit vs
individual choices. Score each prediction separately, otherwise fail.
Predict positive grouped gain even with the largest 30% errors at 70%
accuracy (fractional boundary), fail at <=0. No claim of actual skill.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

GRID = (50, 60, 70, 80, 100)
DATES = ('2020-02-01', '2020-03-15', '2020-05-01')
EXPECTED = {'tower': [(10, 17), (16, 13), (14, 8)],
            'nearby': [(8, 18), (21, 13), (20, 9)]}


def validate(df, slots):
    if slots < 1 or df.empty or df[['source', 'date', 'product']].isna().any().any():
        raise ValueError('Require positive budget, complete keys and nonempty data')
    if df.duplicated(['source', 'product']).any():
        raise ValueError('Require one independent product per row per source')
    paired = {'W', 'L'}.intersection(df.columns)
    if len(paired) == 1:
        raise ValueError('Supply both W and L or neither')
    for col in ['old', 'offer', *sorted(paired)]:
        if not (df[col].between(0, slots) & (df[col] % 1 == 0)).all():
            raise ValueError(f'Invalid hit count in {col}')
    if paired:
        shared = df.old - df.L
        if not ((shared == df.offer - df.W) & (shared >= 0)
                & (shared + df.W + df.L <= slots)).all():
            raise ValueError('Impossible paired counts')
    if 'auto' in df and not df.auto.isin([0, 1]).all():
        raise ValueError('auto must be 0/1')


def check_original(df, reference):
    validate(df, 20)
    assert set(df.source) == set(EXPECTED)
    ref = reference.set_index(['date', 'product'], verify_integrity=True).sort_index()
    assert len(ref) == 728 and ref.aug_start.sum() == 361 and ref.aug.sum() == 357
    assert (ref.aug_start + ref.aug_in - ref.aug_lost == ref.aug).all()
    assert df.groupby(['date', 'product']).old.nunique().eq(1).all()
    for name, g in df.groupby('source'):
        assert g.set_index(['date', 'product']).sort_index().index.equals(ref.index)
        assert g.old.sum() == 40
        assert (g.discordant == (g.W + g.L > 0)).all()
        assert (g.gain_possible == (g.W > 0)).all()
        totals = g.groupby('date')[['W', 'L']].sum()
        assert tuple(totals.index) == DATES
        assert list(map(tuple, totals.values)) == EXPECTED[name]


def budget(w, l, questions):
    fixed = max(w, l)
    perfect = min(w, l)
    return dict(questions=questions, G=w, H=l, replace_vs_keep=w-l,
                best_vs_keep=max(w-l, 0), perfect_vs_best=perfect,
                perfect_per100=100*perfect/questions,
                break_even=fixed/(w+l) if w+l else None,
                symmetric_vs_best={p: (p*(w+l)-100*fixed)/100 for p in GRID})


def bootstrap(d, draws=10000):
    # Each row is one product. Re-select best fixed inside each draw.
    rng = np.random.default_rng(1703)
    values = []
    for start in range(0, draws, 128):
        x = rng.choice(d, (min(128, draws-start), len(d)))
        g, h = x.clip(min=0).sum(1), (-x).clip(min=0).sum(1)
        values.append(np.column_stack((g-h, np.minimum(g, h),
                                       .7*(g+h)-np.maximum(g, h))))
    lo, hi = np.quantile(100*np.vstack(values)/len(d), [.025, .975], axis=0)
    return dict(zip(['replace_vs_keep', 'perfect_vs_best', 'p70_vs_best'],
                    np.column_stack((lo, hi)).tolist()))


def summarize(df, slots=20):
    d = (df.offer - df.old).to_numpy(dtype=np.int64)
    n = len(d)
    g, h = int(d.clip(min=0).sum()), int((-d).clip(min=0).sum())
    result = budget(g, h, n)
    result.update(old=int(df.old.sum()), offer=int(df.offer.sum()),
                  wins=int((d > 0).sum()), losses=int((d < 0).sum()),
                  ties=int((d == 0).sum()), changed_slots=n*slots)
    if 'W' in df:
        w, l = int(df.W.sum()), int(df.L.sum())
        result.update(individual=budget(w, l, n*slots),
                      oracle_hits_sacrificed=w-g, answers_saved=n*(slots-1))
    return result


def screen(df, slots=20):
    validate(df, slots)
    if df.source.nunique() != 1:
        raise ValueError('Run each source separately')
    df = df.sort_values(['date', 'product'])
    r = summarize(df, slots)
    dates = r['dates'] = {str(t): summarize(x, slots) for t, x in df.groupby('date')}
    d = (df.offer - df.old).to_numpy(dtype=np.int64)
    fixed = r['best_vs_keep']
    r['bootstrap95_per100'] = bootstrap(d)
    r['passes'] = (100*r['perfect_vs_best'] >= len(df)
                   and r['symmetric_vs_best'][70] > 0
                   and sum(x['perfect_vs_best'] > 0 for x in dates.values()) >= 2)
    r['asymmetric'] = []
    for sensitivity in GRID:
        for specificity in GRID:
            gain = (sensitivity*r['G']-(100-specificity)*r['H'])/100 - fixed
            # Randomly redistribute the same number of replacements within date.
            # Linear expectation integrates over the hypothetical answer counts.
            random = sum((sensitivity*x['wins'] + (100-specificity)*x['losses']
                          + 50*x['ties']) * x['replace_vs_keep'] / (100*x['questions'])
                         for x in dates.values()) - fixed
            r['asymmetric'].append(dict(sensitivity=sensitivity, specificity=specificity,
                                        gain_vs_best=gain, random_vs_best=random,
                                        gain_vs_random=gain-random))
    if 'auto' in df:
        random = sum(x.auto.mean()*(x.offer-x.old).sum() for _, x in df.groupby('date'))
        auto = int(df.auto.to_numpy() @ d)
        r['auto'] = dict(replacements=int(df.auto.sum()), gain_vs_best=auto-fixed,
                         random_vs_best=float(random-fixed), perfect_vs_auto=r['G']-auto,
                         p70_vs_auto=r['symmetric_vs_best'][70]+fixed-auto)
    # Worst allocation of a fixed expected number of mistakes among non-ties.
    sizes = np.sort(np.abs(d[d != 0]))[::-1]
    penalty = np.dot(sizes, np.clip(.3*len(sizes)-np.arange(len(sizes)), 0, 1))
    r['largest_errors70_vs_best'] = float(r['perfect_vs_best'] - penalty)
    # One common correctness draw per date. Exact distribution of lost oracle hits.
    pmf = {0: 1.}
    for x in dates.values():
        next_pmf = {}
        for loss, prob in pmf.items():
            for extra, mass in [(0, .7), (x['G']+x['H'], .3)]:
                key = loss + extra
                next_pmf[key] = next_pmf.get(key, 0.) + mass*prob
        pmf = next_pmf
    r['shared_date_error70_prob_nonpositive'] = sum(
        prob for loss, prob in pmf.items() if loss >= r['perfect_vs_best'])
    return r


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--markets', type=Path, help='New file, skips D17 reference checks')
    parser.add_argument('--slots', type=int, default=20)
    args = parser.parse_args()
    folder = Path('runs/sprint/d17')
    data = pd.read_csv(args.markets or folder/'pairs.csv')
    if args.markets is None:
        if args.slots != 20 or not __debug__:
            parser.error('D17 requires 20 slots and enabled assertions')
        check_original(data, pd.read_csv(folder/'comparison.csv'))
    validate(data, args.slots)
    print(json.dumps({s: screen(x, args.slots) for s, x in data.groupby('source')},
                     indent=2, allow_nan=False))
