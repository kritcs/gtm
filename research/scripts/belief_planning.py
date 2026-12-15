"""48. Exact design sensitivity only, synthetic probabilities and costs.

P1 at 50 firms and no cost, power stays < .8 in every q<=.2 grid cell.
P2 at 100 firms q=.5, r=.7, zero cost, power exceeds .75.
P3 at q=.5, r=.7 and .1 hit cost per firm no grid size <=200 reaches .8.
Hold iff stated. No trial, empirical prevalence, fitted effect or recruitment.
See results/belief_sprint.md. Run after registration.
"""
from functools import lru_cache
import json

import numpy as np
from scipy.stats import beta, binom

SIZES = [5,10,20,40,50,100,200,500,1000,2000,5000]
ALPHA = .05


@lru_cache(None)
def threshold(n,cost):
    """Least wins required given each number m of informative firms.

    For zero cost use a one-sided exact conditional sign test. For positive
    cost use simultaneous lower limits for q=P(nonzero), r=P(win|nonzero).
    Invert the second lower limit using the corresponding upper binomial tail.
    """
    if n<1 or cost<0:
        raise ValueError('invalid plan')
    m = np.arange(n+1)
    target = np.full(n+1,.5)
    level = ALPHA if cost==0 else ALPHA/2
    if cost>0:
        lo = np.zeros(n+1)
        lo[1:] = beta.ppf(level,m[1:],n-m[1:]+1)
        target[:] = 1.
        ok = lo>cost
        target[ok] = .5*(1+cost/lo[ok])
    # m+1 is the sentinel for a physically impossible win count.
    left = np.zeros(n+1,dtype=int)
    right = m+1
    while (right-left>1).any():
        mid = (left+right)//2
        tail = binom.sf(mid-1,m,target)
        hit = tail<=level if cost==0 else tail<level
        right = np.where(hit,mid,right)
        left = np.where(hit,left,mid)
    return right


def power(n,q,r,cost):
    if not 0<=q<=1 or not 0<=r<=1:
        raise ValueError('invalid probability')
    m = np.arange(n+1)
    p = binom.pmf(m,n,q) @ binom.sf(threshold(n,cost)-1,m,r)
    return float(np.clip(p,0.,1.))


def grid():
    rows = []
    for q in [.05,.2,.5,1.]:
        for r in [.6,.7,.8]:
            for cost in [0.,.05,.1]:
                net = round(q*(2*r-1)-cost,10)
                probs = {n:power(n,q,r,cost) for n in SIZES}
                rows.append(dict(q=q,r=r,cost=cost,net=net,probability=probs,
                                first_grid_80=next((n for n,p in probs.items() if p>=.8),None)))
    special = lambda c: next(x for x in rows if x['q']==.5 and x['r']==.7 and x['cost']==c)
    return dict(scenarios=rows,holds=[
        all(x['probability'][50]<.8 for x in rows if x['cost']==0 and x['q']<=.2),
        special(0)['probability'][100]>.75,
        all(special(.1)['probability'][n]<.8 for n in SIZES if n<=200)])


if __name__=='__main__':
    print(json.dumps(grid(),indent=2,allow_nan=False))
