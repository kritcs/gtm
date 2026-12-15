"""40. Structural audit of MovieLens Beliefs, no future outcomes scored.

B1 expect >= 5,000 eligible pairs, B2 >= 500 respondents, B3 >= 500
disjoint within-person pairs and B4 >= 500 within-film pairs, B5 expect
some complete responses sharing an exact user-timestamp with another
elicitation record. B6 expect Central clock alignment to improve the share of
seen-report anchors within 60 seconds by > .50. Hold iff stated. See results/belief_sprint.md.
Membership uses only records visible by each timestamp under the archive
interpretation. Only metadata and checksums known before this registration.
"""
from functools import lru_cache
from hashlib import file_digest
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/field'
FILES = {
    'ml_belief_2024.zip': '14fe5dcc8b13e80142e55620de2018545bc14e6c12e862c2a82c2ba87d299cf0',
    'ml_belief_2024_data_release_2.zip': 'd63355b0a7a993a49119c63b81b740fa2fa563e562964387361c8228bb82b709',
}
NAMES = ('belief_data', 'user_rating_history', 'user_recommendation_history')
DAY = 86400
MONTHS = tuple(int(t.timestamp()) for t in pd.date_range(
    '2023-03-01', '2024-04-01', freq='MS', tz='UTC'))
PAIR = ['u','i']


@lru_cache(None)
def verify():
    for name, digest in FILES.items():
        with (DATA/name).open('rb') as f:
            if file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(f'unpinned release {name}')
    old, new = FILES
    for n in NAMES:
        with ZipFile(DATA/old) as a, ZipFile(DATA/new) as b, \
                a.open(n+'.csv') as x, b.open('data_release/'+n+'.csv') as y:
            if file_digest(x, 'sha256').digest() != file_digest(y, 'sha256').digest():
                raise ValueError(f'different releases for {n}')


def clock_seconds(column):
    naive = pd.to_datetime(column, format='%Y-%m-%d %H:%M:%S', errors='raise')
    return (naive-pd.Timestamp('1970-01-01')).dt.total_seconds()


def read(name):
    verify()
    if name not in NAMES:
        raise ValueError(name)
    with ZipFile(DATA/next(iter(FILES))) as z, z.open(name+'.csv') as f:
        df = pd.read_csv(f, dtype={'userId':'str','movieId':'str'}, low_memory=False,
                         na_values=['NULL','null','NA'], usecols=lambda c:
                         c not in ('movie_idx','watchDate'))
    df = df.rename(columns={'userId':'u','movieId':'i','tstamp':'t',
        'rating':'r','userPredictRating':'stars','userCertainty':'sure',
        'systemPredictRating':'system','predictedRating':'shown','isSeen':'seen','userElicitRating':'reported'})
    if name in NAMES[:2]:
        df['t'] = clock_seconds(df['t'])
    for c in set(df)-set(PAIR):
        df[c] = pd.to_numeric(df[c], errors='raise')
    if df[PAIR+['t']].isna().any().any() or not np.isfinite(df.t).all() or not df.t.between(0,2e9).all():
        raise ValueError('missing keys or invalid clock')
    return df


def eligible(b, r, months=MONTHS):
    """Earliest complete unseen response. Look up disqualifications only through T."""
    if not b.seen.isin([-1,0,1]).all():
        raise ValueError('unexpected response status')
    complete = (b.seen.eq(0) & b.stars.between(.5,5) & (2*b.stars % 1).eq(0)
                & b.sure.isin([1,2,3,4,5]))
    x = b.loc[complete].sort_values('t',kind='stable').copy()
    # Tied first inputs are ambiguous. Retain no variant of such a pair.
    x = x.loc[x.t.eq(x.groupby(PAIR,sort=False).t.transform('min'))]
    x = x.loc[~x.duplicated(PAIR,keep=False)].copy()
    seen = b.loc[b.seen.eq(1)].groupby(PAIR,sort=False).t.min()
    # Disqualify only queried pairs. Prevent joining future rating fields to features.
    rated = r.merge(x[PAIR], on=PAIR, how='inner').groupby(PAIR,sort=False).t.min()
    x = x.join(seen.rename('seen_at'),on=PAIR).join(rated.rename('rated_at'),on=PAIR)
    output = []
    for start,T in zip(months,months[1:]):
        q = x.loc[x.t.between(start,T-DAY)].copy()
        q = q.loc[~q.seen_at.le(T) & ~q.rated_at.le(T)]
        output.append(q.drop(columns=['seen_at','rated_at']).assign(T=T))
    return pd.concat(output,ignore_index=True)


def matched_capacity(q, key):
    """Maximum disjoint pairs with distinct forecasts within T, entity and source."""
    groups = ['T', key, 'source']
    counts = q.groupby(groups+['stars'],dropna=False).size()
    dist = counts.groupby(level=[0,1,2],dropna=False)
    sizes = dist.sum()
    return int(np.minimum(sizes//2, sizes-dist.max()).sum())


def align(t):
    """Read naive rating clock as US Central. Fall fold takes the later instant."""
    local = pd.to_datetime(t,unit='s')
    utc = local.dt.tz_localize('America/Chicago',ambiguous=False,nonexistent='shift_forward')
    return (utc - pd.Timestamp('1970-01-01',tz='UTC')).dt.total_seconds()


def anchors(b,r):
    # Calibration on explicit seen reports only. No unseen-response targets.
    x = b.loc[b.seen.eq(1) & b.reported.notna(), PAIR+['reported','t']]
    x = x.loc[~x.duplicated(PAIR,keep=False)]
    y = r.loc[~r.duplicated(PAIR,keep=False)]
    a = x.merge(y,on=PAIR,suffixes=('_b','_r'))
    a = a.loc[a.reported.eq(a.r)]
    if not len(a):
        raise ValueError('no anchors')
    raw = (a.t_b-a.t_r).abs()
    aligned = (a.t_b-align(a.t_r)).abs()
    return dict(n=len(a),raw=float((raw<=60).mean()),aligned=float((aligned<=60).mean()),
                raw_median=float(raw.median()),aligned_median=float(aligned.median()))


def report():
    b = read(NAMES[0])
    r = read(NAMES[1])
    total = len(r)
    r = r.loc[r.r.between(.5,5) & (r.r*2 % 1).eq(0)].copy()
    clock = anchors(b,r)
    r["t"] = align(r.t)
    q = eligible(b,r)
    collision = b.duplicated(['u','t'], keep=False)
    complete = b.seen.eq(0) & b.stars.between(.5,5) & (2*b.stars % 1).eq(0) & b.sure.isin([1,2,3,4,5])
    same = int((collision & complete).sum())
    rec = read(NAMES[2])
    ans = dict(clock=clock, records=len(b), statuses=b.seen.value_counts().to_dict(),
        complete=int(complete.sum()), same_user_second=same,
        response_and_skip_same_time=int((complete & b.set_index(['u','t']).index.isin(
            b.loc[b.seen.eq(-1)].set_index(['u','t']).index)).sum()),
        rating_rows=len(r), invalid_ratings=total-len(r), repeated_ratings=int(r.duplicated(PAIR).sum()),
        last_rating=str(pd.to_datetime(r.t.max(),unit='s',utc=True)),
        last_recommendation=str(pd.to_datetime(rec.t.max(),unit='s',utc=True)),
        eligible=len(q), users=q.u.nunique(), films=q.i.nunique(),
        absent_system=int(q.system.isna().sum()), sources=q.source.value_counts(dropna=False).to_dict(),
        by_origin={str(pd.to_datetime(t,unit='s').date()):len(q.loc[q['T'].eq(t)]) for t in MONTHS[1:]},
        within_person=matched_capacity(q,'u'), within_movie=matched_capacity(q,'i'))
    ans['holds'] = [len(q)>=5000, q.u.nunique()>=500, ans['within_person']>=500,
                    ans['within_movie']>=500, same>0, clock['aligned']-clock['raw']>.50]
    return ans


if __name__ == '__main__':
    print(json.dumps(report(),indent=2,default=int,allow_nan=False))
