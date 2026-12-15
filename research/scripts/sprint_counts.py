"""T3–5: on both datasets, expect zero common neighbors under role split,
higher all MRR from jointly fitted pair terms, and >half new loss due to
repeat competition. Require D>0 and D/2-M>0 separately. sprint48.md.
A separately trained diagnostic, not a reproduction of the TG-JEPA model.
"""
from collections import defaultdict, deque
import hashlib
import itertools
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from sprint_paths import ArraysOnly, D

CHECK = {'tgbl-uci':'1ea477786d3aefa0b597f22483c6f30df5619594fa981658b80337d9d7ea33d5',
         'tgbl-wiki-v2':'1b6c756b4dc0bac9d1f97218467949472daf5b1eebe497f38721493682fdd130'}


def load(root, ds):
    path = D/(ds+'.zip')
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==CHECK[ds]
    with ZipFile(path) as z:
        with z.open(next(x for x in z.namelist() if x.endswith('.csv'))) as f:
            data = pd.read_csv(f, skiprows=1,header=None,usecols=[0,1,2]).to_numpy().astype('int64')
        with z.open(next(x for x in z.namelist() if 'val_ns' in x)) as f:
            negs = ArraysOnly(f).load()
    offset = int(data[:,0].max())+1  # official ID mapping only
    data[:,1] += offset
    with np.load(root/ds/'A_scratch/seed5/groups_val.npz') as f:
        ids, times, new = (f[x] for x in ['event_idx','t','new'])
    assert np.array_equal(data[ids,2],times) and np.all(np.diff(ids)==1)
    data = data[:ids[-1]+1]
    assert np.all(np.diff(data[:,2])>=0) and data[ids[0]-1,2]<times[0]
    return data,negs,ids[0],new,offset


def fit(rows):
    X = np.asarray(rows)
    y = np.tile([1,0],len(X)//2)
    def beta(a):
        lr = LogisticRegression(C=1,max_iter=500,tol=1.e-8).fit(a,y)
        assert lr.n_iter_[0]<500
        return lr.coef_[0]
    short,full = beta(X[:,:3]),beta(X)
    return np.stack([np.r_[short,0,0],full,np.r_[short,full[3:]]])


def ranks(scores, use):
    diff = scores-scores[0]
    outrank = (diff>0)+.5*(diff==0)
    return 1/(1+outrank[1:][use[1:]].sum(axis=0))


def score(root, ds, seed=20261215):
    data, negs, boundary, new, off = load(root,ds)
    mx = 1+max(int(data[:,1].max()),max(int(np.max(v)) for v in negs.values()))
    # Disjoint sides imply N(src) and N(dst) cannot intersect.
    assert np.min(data[:,1])>=off
    freq, last, first = np.zeros((3,mx),dtype='int64')
    seen = defaultdict(set)
    sources, dests = defaultdict(deque),defaultdict(deque)
    cu,cv = defaultdict(int),defaultdict(int)
    active = []
    rng = np.random.default_rng(seed)
    train, all_rr, masked = [],[],[]
    for t, idx in itertools.groupby(range(len(data)),key=lambda i:data[i,2]):
        idx = list(idx)
        true = defaultdict(set)
        for i in idx:
            true[data[i,0]].add(data[i,1])
        if boundary==idx[0]:
            coeff = fit(train)
            if seed==20261215:
                print(ds,'fit examples',len(train),'coefficients',coeff)
            del train
        for i in idx:
            u,v,_ = data[i]
            if i<boundary:
                if len(active)<=len(true[u]):
                    continue
                while True:
                    x = active[rng.integers(len(active))]
                    if x not in true[u]:
                        break
                cand = np.array([v,x])
            else:
                cand = np.r_[v,np.asarray(negs[u,v,t],dtype=int)]
                assert cand.min()>=off and cand.max()<mx
            # No new dictionary entries on negative lookup.
            a = np.fromiter((cu.get((u,x),0) for x in cand),int,count=len(cand))
            b = np.fromiter((cv.get((u,x),0) for x in cand),int,count=len(cand))
            prior = freq[cand]>0
            feats = np.log1p(np.stack((freq[cand], np.where(prior,t-last[cand],t-data[0,2]+1),
                                       np.where(prior,t-first[cand],0),a,b),axis=1))
            if i<boundary:
                train.extend(feats)
            else:
                score_matrix = feats @ coeff.T
                all_rr.append(ranks(score_matrix,np.ones(len(cand),dtype=bool)))
                fresh = ~np.isin(cand,list(seen[u]))
                assert fresh[0]==new[i-boundary]
                assert (a[fresh]==0).all() and (b[fresh]==0).all()
                if fresh[0]:
                    masked.append(ranks(score_matrix,fresh))
        for i in idx:
            u,v,_ = data[i]
            if freq[v]==0:
                active.append(v)
                first[v] = t
            freq[v]+=1
            last[v]=t
            seen[u].add(v)
            sources[u].append(v)
            dests[v].append(u)
            cu[u,v]+=1
            cv[u,v]+=1
            if len(sources[u])>32:
                cu[u,sources[u].popleft()]-=1
            if len(dests[v])>32:
                cv[dests[v].popleft(),v]-=1
    a = np.array(all_rr)
    m = np.array(masked)
    assert np.array_equal(m[:,0],m[:,2])
    gap = a[new,0]-a[new,1]
    internal = m[:,0]-m[:,1]
    print(ds,'plain joint frozen+pair, all/new/masked',a.mean(0),a[new].mean(0),m.mean(0))
    print(ds,'D M D/2-M',gap.mean(),internal.mean(),(gap/2-internal).mean(),
          'T3',True,'T4',a[:,1].mean()>a[:,0].mean(),'T5',gap.mean()>0 and (gap/2-internal).mean()>0)

    return a, m, new, data[boundary:,2]


if __name__=='__main__':
    for name in CHECK:
        score(Path(sys.argv[1]),name)
