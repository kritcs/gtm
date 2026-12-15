"""S3: predict <5% reachable in two unrestricted hops for Stack first comments
outside own threads from existing users. S4: independently reproduce 137/137.
T2: on both TGB validation sets repeat-first raises overall popularity MRR
and lowers new MRR. Nonempty exact sign tests on point estimates, exploratory.
See results/sprint48.md. Run with TG_RUN_ROOT as first argument.
"""
import hashlib
import itertools
import json
import pickle
import sys
from collections import defaultdict, Counter
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

D = Path('data/sprint')


def stack():
    db = Path('data/relbench/rel-stack/db')
    frame = pd.read_parquet(db.parent/'tasks/user-post-comment/test.parquet')
    t = frame.timestamp.max()
    truth = frame.loc[frame.timestamp == t].explode('PostId').dropna()
    candidates = pd.read_csv('runs/idgnn_ext/user-post-comment.csv',parse_dates=['timestamp'])
    candidates = candidates.loc[candidates.timestamp == t].copy()
    candidates['PostId'] = candidates.PostId.map(json.loads)
    pred = candidates.explode('PostId')
    pred['hit'] = True
    y = truth.merge(pred, on=['UserId','PostId','timestamp'], how='left',validate='one_to_one')
    y['hit'] = y.hit.eq(True)
    us = pd.read_parquet(db/'users.parquet',columns=['Id','CreationDate'])
    y['existing'] = y.UserId.isin(us[us.CreationDate <= t].Id)
    ps = pd.read_parquet(db/'posts.parquet',columns=['Id','ParentId','OwnerUserId','CreationDate'])
    ps = ps[ps.CreationDate <= t].copy()
    ps['root'] = ps.ParentId.fillna(ps.Id)
    assert y.PostId.isin(ps.Id).all()
    # All siblings are included in the old definition. Strictly two hops cannot reach
    # a sibling via a shared question unless another path exists.
    own = ps[ps.OwnerUserId.isin(y.UserId)]
    y['root'] = y.PostId.map(ps.set_index('Id').root)

    def link(df, a, b, col='PostId'):
        return pd.MultiIndex.from_frame(y[['UserId',col]]).isin(pd.MultiIndex.from_frame(df[[a,b]]))

    y['own'] = link(own, 'OwnerUserId','root','root')
    y['authored'] = link(own, 'OwnerUserId','Id')
    y['answered'] = link(own.dropna(subset=['ParentId']),'OwnerUserId','ParentId')
    y['child'] = pd.MultiIndex.from_arrays([y.UserId, y.PostId.map(ps.set_index('Id').ParentId)]).isin(
        pd.MultiIndex.from_frame(own[['OwnerUserId','Id']]))
    for name in ['comments','votes','postHistory']:
        f = (D if name=='postHistory' else db) / (name+'.parquet')
        a = pd.read_parquet(f, columns=['CreationDate','PostId','UserId'])
        y[name] = link(a[(a.CreationDate<=t) & a.UserId.isin(y.UserId)],'UserId','PostId')
    y['reach'] = y[['comments','votes','postHistory','authored','answered','child']].any(axis=1)
    print('stack columns: positives, hits, own, reachable, reachable hits, votes, edits')
    new = ~y.comments
    outside = new & ~y.own
    for key, g in [('all',y), ('new',y[new]), ('external', y[outside]),
                   ('external_existing',y[outside & y.existing]), ('new_existing', y[new & y.existing])]:
        print(key, len(g), g.hit.sum(), g.own.sum(), g.reach.sum(),
              (g.reach & g.hit).sum(), g.votes.sum(), g.postHistory.sum())
    ext = y[outside & y.existing]
    print('S3',ext.reach.mean()<.05 if len(ext) else None, 'S4',
          (y.hit & new & y.own).sum()==(y.hit & new).sum()==137)


class ArraysOnly(pickle.Unpickler):
    def find_class(self, module, name):
        module = module.replace('numpy.core.', 'numpy._core.')
        if (module, name) in {('numpy','dtype'),('numpy._core.multiarray','scalar'),
                             ('numpy._core.numeric','_frombuffer')}:
            return super().find_class(module, name)
        raise ValueError((module,name))


def rr(score):
    return 1 / (1 + np.count_nonzero(score[1:] > score[0]) + .5*np.count_nonzero(score[1:] == score[0]))


def temporal(root, ds, expected):
    path = D/(ds+'.zip')
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==expected
    with ZipFile(path) as z:
        with z.open(next(x for x in z.namelist() if x.endswith('.csv'))) as f:
            data = pd.read_csv(f, skiprows=1,header=None,usecols=[0,1,2]).to_numpy().astype('int64')
        with z.open(next(x for x in z.namelist() if 'val_ns' in x)) as f:
            negs = ArraysOnly(f).load()
    data[:,1] += data[:,0].max()+1
    assert np.all(np.diff(data[:,2])>=0)
    with np.load(root/ds/'A_scratch/seed5/groups_val.npz') as f:
        ids, times, new, low = (f[x] for x in ['event_idx','t','new','low_history'])
    assert np.array_equal(data[ids,2],times)
    start = ids[0]
    assert np.array_equal(ids,np.arange(start,start+len(times)))
    seen = defaultdict(set)
    activity = Counter()
    freq = np.zeros(int(data[:,1].max())+1,dtype=int)
    rows = []
    for _, ix in itertools.groupby(range(ids[-1]+1), key=lambda i:data[i,2]):
        ix = list(ix)
        for i in ix:
            if i<start:
                continue
            u,v,t = data[i]
            a = np.asarray(negs[u,v,t],dtype=int)
            assert not np.any(a==v)
            cand = np.r_[v,a]
            rep = np.isin(cand, list(seen[u]))
            assert (not rep[0])==new[i-start] and (activity[u]<5)==low[i-start]
            base = freq[cand]
            boost = base + (i+1)*rep
            rows.append((rr(base), rr(boost), rr(base[~rep]) if not rep[0] else 0., rep[1:].sum(), len(a)))
        for i in ix:
            u,v,t = data[i]
            freq[v] += 1
            activity[u] += 1
            seen[u].add(v)
    r = np.array(rows)
    for key, mask in [('all',np.ones(len(new),bool)),('new',new),('repeat',~new),('low_new',low&new)]:
        print(ds,key,len(r[mask]),'base, boost, masked (new only), repeat negs, negs',
              r[mask].mean(axis=0), 'any repeat', (r[mask,3]>0).mean())
    print(ds,'T2',r[:,1].mean()>r[:,0].mean() and r[new,1].mean()<r[new,0].mean())


if __name__ == '__main__':
    stack()
    temporal(Path(sys.argv[1]),'tgbl-uci','1ea477786d3aefa0b597f22483c6f30df5619594fa981658b80337d9d7ea33d5')
    temporal(Path(sys.argv[1]),'tgbl-wiki-v2','1b6c756b4dc0bac9d1f97218467949472daf5b1eebe497f38721493682fdd130')
