"""T6–8 in sprint48.md. Frozen+pair beats joint across all original and
four additional training draws on held-out validation rows. T7 Wiki T5
margin crosses zero, T8 UCI below zero. 20 time blocks, seed-averaged.
"""
from pathlib import Path
import sys
import numpy as np
from sprint_counts import CHECK, score


def ratios(x):
    numer = x[...,:4]
    denom = x[...,4:]
    return numer/denom


def run(root, ds):
    with np.load(root/ds/'A_scratch/seed5/groups_val.npz') as f:
        use = ~f['selection'].astype(bool)
    blocks, deltas = [],[]
    for seed in (20261215, 71, 102, 499, 2207):
        a,m,new,t = score(root,ds,seed)
        full_gain = a[:,2]-a[:,1]
        new_gain = a[new,2]-a[new,1]
        gap = a[new,0]-a[new,1]
        internal = m[:,0]-m[:,1]
        # 20 consecutive event blocks without splitting tied timestamps.
        cut = np.quantile(t[use], np.arange(1,20)/20)
        ids = np.searchsorted(cut,t,side='right')
        z = np.zeros((20,8))
        for i in range(20):
            f = (ids==i) & use
            g = f[new]
            z[i] = [full_gain[f].sum(),new_gain[g].sum(),gap[g].sum(),
                    (gap[g]/2-internal[g]).sum(), f.sum(),g.sum(),g.sum(),g.sum()]
        assert (z[:,4:]>0).all()
        blocks.append(z)
        delta = ratios(z.sum(0))
        deltas.append(delta)
        print(ds,seed,'excluding selection',delta)
    b = np.mean(blocks,axis=0)
    rng = np.random.default_rng(7)
    samples = ratios(b[rng.integers(0,20,(5000,20))].sum(1))
    ci = np.quantile(samples,[.025,.975],axis=0)
    print(ds,'mean',ratios(b.sum(0)),'95% interval',ci,'T6',bool(np.all(np.array(deltas)[:,:2]>0)),
          'T7' if 'wiki' in ds else 'T8', bool(ci[0,3]<=0<=ci[1,3] if 'wiki' in ds else ci[1,3]<0))


if __name__=='__main__':
    for ds in CHECK:
        run(Path(sys.argv[1]),ds)
