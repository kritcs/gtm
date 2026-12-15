"""P12–14 (sprint48.md). Incremental 500 slots each. Expect early buyers'
strict pre-purchase cosine to beat matched wrong history but lose to more
department customers. Expect fewer than 10% of all positives accessible
even adding both to the original pool. Compare all products including zeros.
"""
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.preprocessing import normalize
from sprint_controls import match
from sprint_panel import DATES
from sprint_products import outcomes
from sprint_transfer import make_pool


def take(order, excluded, fallback, k=500):
    new = set()
    for ids in (order, fallback):
        for u in ids:
            if u not in excluded:
                new.add(u)
                if len(new)==k:
                    return new
    raise ValueError('insufficient candidates')


def evaluate(date):
    db, frame = make_pool(date)
    p = db.execute('SELECT j,u FROM pool').df().groupby('j').u.apply(set).to_dict()
    e = db.execute('SELECT j,u FROM early SEMI JOIN specs USING(j)').df().groupby('j').u.apply(set).to_dict()
    activity = db.execute('SELECT u FROM active ORDER BY qty DESC,last_day DESC,u LIMIT 2050').fetchnumpy()['u']
    dep_order = db.execute("""SELECT dep,u, q, last_d,qty FROM by_dep JOIN prof USING(u)
             QUALIFY row_number() OVER(PARTITION BY dep ORDER BY q DESC,last_d DESC,qty DESC,u)<=2050
             ORDER BY dep,q DESC,last_d DESC,qty DESC,u""").df()
    by_dep = {k:g.u.to_numpy() for k,g in dep_order.groupby('dep',sort=False)}
    dep = dict(db.execute('SELECT j,dep FROM specs').fetchall())
    rows = db.execute('SELECT u,j,min(d) first_day FROM hist GROUP BY 1,2 ORDER BY u,j').df()
    uids,uid = np.unique(rows.u.to_numpy(),return_inverse=True)
    codes,col = np.unique(rows.j.to_numpy(),return_inverse=True)
    day = rows.first_day.to_numpy()
    idf = 1+np.log((1+len(uids))/(1+np.bincount(col)))
    # rows sorted by user then product. Preserve alignment with first_day.
    mat = csr_matrix((idf[col],(uid,col)),shape=(len(uids),len(codes)))
    assert np.array_equal(mat.indices,col)
    buyers = db.execute("""SELECT j,u,min(d) ad FROM hist SEMI JOIN specs USING(j)
                            GROUP BY j,u ORDER BY j,u""").df()
    profiles, num = {}, {}
    for j,g in buyers.groupby('j'):
        h = []
        for u,t in zip(g.u,g.ad):
            i = np.searchsorted(uids,u)
            lo,hi = mat.indptr[i:i+2]
            items = col[lo:hi][day[lo:hi]<t]
            if len(items):
                w = idf[items]
                h.append(csr_matrix((w/np.linalg.norm(w),(np.zeros(len(w),dtype=int),items)),shape=(1,len(codes))))
        profiles[j] = sum(h,csr_matrix((1,len(codes))))
        num[j] = len(h)
    del rows,uid,col,day
    transpose = normalize(mat,copy=False).T.tocsr()
    pairs = match(frame)
    assert 2*len(pairs)==len(frame)
    lists = {}
    for pid,(j,k) in enumerate(pairs):
        for src,alt in [(j,k),(k,j)]:
            score = (profiles[src] @ transpose).tocsr()
            nz = score.indices
            order = uids[nz[np.lexsort((uids[nz],-score.data))]]
            for target in (src,alt):
                blocked = p[target]|e[target]
                methods = lists.setdefault(target,dict(pair=pid))
                key = 'cos' if src==target else 'wrong'
                methods[key] = take(order,blocked,activity)
                if src==target:
                    methods['dept'] = take(by_dep[dep[src]],blocked,activity)
                    methods['generic'] = take([],blocked,activity)
                    methods['signal'] = len(set(order[:2050]).difference(blocked))>=500
    y = outcomes(db,frame).groupby('j').u.apply(set).to_dict()
    result = []
    for j,m in lists.items():
        ys = y.get(j,set())
        row = dict(product=j,date=date,pair=m['pair'],signals=m['signal'],
                   profile=num[j],total=len(ys),base=len(ys & p[j]),
                   union=len(ys & (p[j]|m['cos']|m['dept'])),
                   overlap=len(m['cos']&m['dept']))
        for key in ['cos','wrong','dept','generic']:
            assert len(m[key])==500 and not m[key] & (p[j]|e[j])
            row[key] = len(ys & m[key])
        result.append(row)
    db.close()
    return pd.DataFrame(result)


def summarize(r):
    print('totals',r[['total','base','cos','wrong','dept','generic','union']].sum().to_dict(),
          'empty profile',sum(r.profile==0),'enough',r.signals.sum(),'avg overlap',r.overlap.mean())


if __name__=='__main__':
    panels = []
    for date in DATES:
        print(date)
        a = evaluate(date)
        summarize(a)
        panels.append(a)
    r = pd.concat(panels,ignore_index=True)
    r.to_csv('runs/sprint/retrieval.csv',index=False)
    saved = pd.read_csv('runs/sprint/transfer.csv').set_index('product')
    assert (r.base==r['product'].map(saved.retrieved)).all()
    assert (r.total==r['product'].map(saved.n)).all()
    summarize(r)
    print('P12',r.cos.sum()>r.wrong.sum(),'P13',r.cos.sum()<r.dept.sum(),'P14',r.union.sum()/r.total.sum()<.1)
    m = r.groupby(['date','pair'])[['cos','wrong','dept','generic']].mean()
    rng = np.random.default_rng(20261215)
    for k in ['wrong','dept','generic']:
        print('cos minus',k,'per product',np.quantile(rng.choice((m.cos-m[k]).to_numpy(),
              (5000,len(m)),replace=True).mean(1),[.025,.5,.975]))
