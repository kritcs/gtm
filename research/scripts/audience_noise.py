"""29, development sensitivity. For both lists predict observed oracle gains
lie within 2.5-97.5 percentile bands when allocating buyers at random among
the 40 slots. Predict the predeclared summed (tower) and previous (nearby)
gains above both fixed choices are <= the 95th percentile of the fixed
choice-vector null. Each comparison scored separately. No new predictions
from customer data. Prior gains known. A reference scenario, not a p-value.
"""
from pathlib import Path
import numpy as np
import pandas as pd

def allocations(counts, draws, rng):
    """Sample how many of the purchases fall in the alternative group of 20."""
    if not np.all((counts >= 0)&(counts <= 40)):
        raise ValueError('total must be in [0,40]')
    return rng.hypergeometric(20,20,counts,size=(draws,len(counts)))


def metrics(delta, policy):
    advantage=delta.sum(axis=-1).clip(min=0)
    return np.stack([delta.clip(min=0).sum(axis=-1)-advantage,
                     (delta*policy).sum(axis=-1)-advantage,
                     (delta!=0).sum(axis=-1)],axis=-1)


def analyze(frame, column):
    y=frame[['old','offer']].to_numpy(int)
    assert y.min()>=0 and y.max()<=20
    assert frame[column].isin([True,False]).all()
    policy=frame[column].to_numpy(bool)
    obs=metrics(y[:,1]-y[:,0],policy)
    count=y.sum(axis=1)
    active=count>0
    rng=np.random.default_rng(28121)
    raw=[]
    for _ in range(100):
        deltas=2*allocations(count[active],500,rng)-count[active]
        raw.append(metrics(deltas,policy[active]))
    z=np.vstack(raw)
    lo,mid,cut,hi=np.quantile(z,[.025,.5,.95,.975],axis=0)
    print(column,'observed',obs,'null mean',z.mean(0),'lo mid p95 hi',lo,mid,cut,hi)
    print('N1',lo[0]<=obs[0]<=hi[0],'N2',obs[1]<=cut[1])


if __name__=='__main__':
    file=Path('runs/next/auto_launches.csv')
    data=pd.read_csv(file)
    for source,column in [('tower','summed'),('nearby','previous')]:
        frame=data.loc[data.source==source].sort_values(['date','product'])
        assert frame['product'].nunique()==len(frame)==728
        analyze(frame,column)
