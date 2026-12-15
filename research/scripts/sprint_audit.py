"""H5 independently reproduce H3 to 1e-6 points and all aggregate hits.
H6 actual 13 first hits within 2 SD of independently randomized historical
catalog replacements. S6 same unreachable-slot repair increases overall
Stack MAP without changing prior-comment MAP. See sprint48.md.
"""
import ast
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

D = Path('data/relbench')


def metric(lists, targets):
    mask = np.asarray([[x in y for x in xs] for xs,y in zip(lists,targets)],dtype=int)
    size = np.minimum(np.array([len(y) for y in targets]),lists.shape[1])
    good = size>0
    numerator = ((mask.cumsum(axis=1)*mask) / np.arange(1,lists.shape[1]+1)).sum(1)
    return int(mask.sum()),float(100*(numerator[good]/size[good]).mean())


def sales():
    f = D/'rel-hm'
    y = pd.read_parquet(f/'tasks/user-item-purchase/test.parquet')
    day = y.timestamp.max()
    y = y[(y.timestamp==day)&(y.article_id.str.len()>0)].sort_values('customer_id')
    p = pd.read_csv('runs/idgnn_hm/test_pred.csv',parse_dates=['timestamp'])
    p = p[p.timestamp==day].set_index('customer_id').loc[y.customer_id]
    old = np.stack(p.article_id.map(ast.literal_eval))[:,:12]
    width = int(pq.ParquetFile(f/'db/article.parquet').metadata.num_rows)
    # Flat packed pair codes on the query rows, history streamed independently.
    slots = np.zeros(int(y.customer_id.max())+1,dtype=int)-1
    slots[y.customer_id] = np.arange(len(y))
    hist, counts, observed = [],np.zeros(width,dtype=int),np.zeros(width,dtype=bool)
    for batch in pq.ParquetFile(f/'db/transactions.parquet').iter_batches(batch_size=100000,
                 columns=['t_dat','customer_id','article_id']):
        df = batch.to_pandas()
        df = df[df.t_dat<=day]
        if df.empty:
            continue
        u, i = df.customer_id.to_numpy(),df.article_id.to_numpy()
        assert u.min()>=0 and i.min()>=0 and i.max()<width
        observed[i] = True
        counts += np.bincount(i[df.t_dat>day-pd.Timedelta(days=7)],minlength=width)
        valid = u<len(slots)
        rows = slots[u[valid]]
        keep = rows>=0
        hist.append(rows[keep]*width+i[valid][keep])
    pairs = np.unique(np.concatenate(hist))
    del hist
    idx = np.searchsorted(pairs,np.arange(len(y)+1)*width)
    popularity = np.argsort(-counts,kind='stable')
    fixed = old.copy()
    novel = []
    expected,variance = 0.,0.
    for row,targets in enumerate(y.article_id):
        past = set(pairs[idx[row]:idx[row+1]]%width)
        free = [k for k,x in enumerate(old[row]) if x not in past]
        new = set(targets)-past
        novel.append(new)
        n = observed.sum()-len(past)
        prob = sum(observed[x] for x in new)/n
        k = len(free)
        expected += k*prob
        variance += k*prob*(1-prob)*(n-k)/(n-1)
        if free:
            ranked = (i for i in popularity if i not in past)
            fixed[row,free] = [next(ranked) for _ in free]
    result = [metric(a,t) for t in [y.article_id,novel] for a in [old,fixed]]
    print('H&M independent',result,'random',expected,variance**.5,
          'H5',[x[0] for x in result]==[6777,7888,13,1124] and
          np.allclose([x[1] for x in result],[2.806229,2.964736,.000902,.163531],atol=1e-6,rtol=0),
          'H6',abs(expected-result[2][0])<=2*variance**.5)


def stack():
    f = D/'rel-stack'
    y = pd.read_parquet(f/'tasks/user-post-comment/test.parquet')
    day = y.timestamp.max()
    y = y[(y.timestamp==day)&(y.PostId.str.len()>0)].sort_values('UserId')
    p = pd.read_csv('runs/idgnn_ext/user-post-comment.csv',parse_dates=['timestamp'])
    old = np.stack(p[p.timestamp==day].set_index('UserId').loc[y.UserId].PostId.map(ast.literal_eval))[:,:100]
    ps = pd.read_parquet(f/'db/posts.parquet',columns=['Id','OwnerUserId','ParentId','CreationDate'])
    ps = ps[ps.CreationDate<=day]
    reach = defaultdict(set)
    kids = defaultdict(set)
    for r in ps[ps.ParentId.notna()].itertuples():
        kids[r.ParentId].add(r.Id)
    for r in ps[ps.OwnerUserId.isin(y.UserId)].itertuples():
        reach[r.OwnerUserId].add(r.Id)
        reach[r.OwnerUserId].update(kids.get(r.Id,()))
        if pd.notna(r.ParentId):
            reach[r.OwnerUserId].add(r.ParentId)
    repeat = defaultdict(set)
    for tab in ['comments','votes','postHistory']:
        base = Path('data/sprint') if tab=='postHistory' else f/'db'
        data = pd.read_parquet(base/(tab+'.parquet'),columns=['CreationDate','UserId','PostId'])
        for r in data[(data.CreationDate<=day)&data.UserId.isin(y.UserId)].itertuples():
            reach[r.UserId].add(r.PostId)
            if tab=='comments':
                repeat[r.UserId].add(r.PostId)
    newest = ps[ps.OwnerUserId.notna()&(ps.OwnerUserId!=-1)].sort_values(
        ['CreationDate','Id'],ascending=[False,True]).Id.tolist()
    fixed = old.copy()
    free = 0
    for row,u in enumerate(y.UserId):
        feed = (x for x in newest if x not in reach[u])
        for k,x in enumerate(old[row]):
            if x not in reach[u]:
                fixed[row,k] = next(feed)
                free += 1
        assert len(set(fixed[row]))==100
    prior = [set(ys)&repeat[u] for u,ys in zip(y.UserId,y.PostId)]
    result = [metric(a,t) for t in [y.PostId,prior] for a in [old,fixed]]
    print('Stack',result,'free',free,'S6',result[1][1]>result[0][1] and result[2]==result[3])


if __name__=='__main__':
    sales()
    stack()
