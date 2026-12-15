"""31. Same-window cross-person transfer, development only.
For each retail design expect >70% of absolute gaps on singleton markets
and no positive gain above both fixed lists. For MovieLens expect lower
singleton share than in both retail designs and positive transfer versus
date-matched answers. See results/field_sprint.md for conditions.
"""
from functools import lru_cache
from math import comb
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd


@lru_cache(None)
def draw(n, support, hits):
    if not (0 <= hits <= n and 0 < support < n):
        raise ValueError('bad group')
    den = comb(n,support)
    return [(x,comb(hits,x)*comb(n-hits,support-x)/den)
            for x in range(max(0,support-n+hits), min(hits,support)+1)]


@lru_cache(None)
def exact(k,r,n=20,support=10):
    """P(R), gain over keep, held-out difference, held-out oracle lift over keep."""
    prob = gain = held = hindsight = 0.
    for a,qa in draw(n,support,k):
        for b,qb in draw(n,support,r):
            weight = qa*qb
            action = float(b>a) + .5*float(a==b)
            diff = (r-b)-(k-a)
            prob += weight*action
            gain += weight*action*diff
            held += weight*diff
            hindsight += weight*max(0,diff)
    assert abs(held-(r-k)*(n-support)/n)<1e-9
    return prob,gain,held,hindsight


def evaluate(data, support=10):
    """Finite sample descriptive expectations. No account-level i.i.d. inference."""
    data = data.reset_index(drop=True)
    if data.empty or data.duplicated(['date','product']).any():
        raise ValueError('requires one row per launch')
    counts=data[['K0','K1','R0','R1']].to_numpy()
    if not np.isfinite(counts).all() or (counts<0).any() or (counts%1!=0).any():
        raise ValueError('invalid counts')
    k,r=counts[:,:2].sum(1).astype(int),counts[:,2:].sum(1).astype(int)
    if max(k.max(),r.max())>20:
        raise ValueError('too many hits')
    q,gain,d,hind=np.array([exact(int(x),int(y),20,support) for x,y in zip(k,r)]).T
    # Independent support draws per launch, then give every launch another
    # launch's action. A uniform derangement gives equal marginal weights.
    placebo=np.zeros(len(data))
    for _,ix in data.groupby('date',dropna=False).groups.items():
        if len(ix)<2:
            raise ValueError('need >=2 launches per date')
        placebo[ix]=d[ix]*(q[ix].sum()-q[ix])/(len(ix)-1)
    one=(k+r)==1
    gap=np.abs(r-k).sum()
    return dict(n=len(k),empty=int((k+r==0).sum()),single=int(one.sum()),
                multi=int((k+r>1).sum()),abs_gap=int(gap),
                single_share=float(one.sum()/gap) if gap else None,
                gain_vs_keep=float(gain.sum()),gain_vs_replace=float((gain-d).sum()),
                gain_vs_best=float(gain.sum()-max(0,d.sum())),
                gain_vs_matched=float((gain-placebo).sum()),
                gain_vs_coin=float((gain-.5*d).sum()),
                single_gain_vs_coin=float((gain[one]-.5*d[one]).sum()),
                best_hindsight=float(hind.sum()-max(0,d.sum())),
                fixed_delta=float(d.sum()),total_queries=len(k)*2*support)


def main(folder):
    frames=[pd.read_csv(folder/(name+'.csv')) for name in ['retail','movies']]
    data=pd.concat(frames,ignore_index=True)
    result={}
    for source,block in data.groupby('source'):
        result[source]=dict(primary=evaluate(block),five_each=evaluate(block,5),
                            dates={date:evaluate(g) for date,g in block.groupby('date')})
    for name in ('nearby','tower'):
        v=result[name]['primary']
        assert v['n']==728
        result[name]['X1']=v['single_share'] is not None and v['single_share']>.7
        result[name]['X2']=v['gain_vs_best']<=1e-9
    movie=result['movies']['primary']
    result['movies']['X3']=all(movie['single_share'] is not None and
        movie['single_share']<result[n]['primary']['single_share'] for n in ('nearby','tower'))
    result['movies']['X4']=movie['gain_vs_matched']>1e-9
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--folder',type=Path,default=Path('runs/field'))
    main(ap.parse_args().folder)
