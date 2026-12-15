"""P9–11 per sprint48.md. P9 exact P6 replay. P10 at n=20 mean bound <.10.
P11 at least .10 oracle headroom over the stronger fixed policy. Strictly
masked support and fixed query within each draw. No real expert claim.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sprint_transfer import TRAIN, DATES, FEATURES, build

DRAWS = 512


def lift(y, ranking, excluded):
    # Candidate positions in the original common pool. 120 suffice since 20
    # accounts are permanently removed before any evaluation.
    top = ranking[:120]
    valid = ~excluded[:,top]
    return ((valid.cumsum(1)<=100) & valid) @ y[top].astype(int)


def episode(y, learn, dept, rng):
    chosen = rng.random((DRAWS,200)).argsort(axis=1)[:,:20]
    support = learn[chosen]
    excluded = np.zeros((DRAWS,len(y)),dtype=bool)
    excluded[np.arange(DRAWS)[:,None],support] = True
    a = lift(y,learn,excluded)
    b = lift(y,dept,excluded)
    obs = y[support].cumsum(1)
    out = dict(a=a.mean(),b=b.mean(),oracle=np.maximum(a,b).mean(),
               differ=(a!=b).mean(), top20=int(y[learn[:20]].sum()>0))
    for n in (5,20):
        fired = obs[:,n-1]>0
        out[f'positive{n}'] = fired.mean()
        out[f'bound{n}'] = (abs(a-b)*fired).mean()
        out[f'switch{n}'] = (np.maximum(b-a,0)*fired).mean()
    return out


def train():
    rows,labels = [],[]
    for date in TRAIN:
        x,_ = build(date)
        rows.append(x[FEATURES].to_numpy(dtype='float32'))
        labels.append(x.label.to_numpy())
        del x
    a,y = np.vstack(rows),np.concatenate(labels)
    del rows
    return [HistGradientBoostingClassifier(learning_rate=.08,max_leaf_nodes=7,
            min_samples_leaf=200,max_iter=60,l2_regularization=10,max_bins=64,
            early_stopping=False,random_state=s).fit(a,y) for s in [17,29,43]]


def main():
    models = train()
    past = pd.read_csv('runs/sprint/transfer.csv').set_index('product')
    records = []
    for date in DATES:
        x,total = build(date)
        a = x[FEATURES].to_numpy(dtype='float32')
        x['pred'] = np.mean([model.predict_proba(a)[:,1] for model in models],axis=0)
        for j,g in x.groupby('j'):
            u,y = g.u.to_numpy(),g.label.to_numpy()
            learn = np.lexsort((u,-g.pred.to_numpy()))
            dept = np.lexsort((u,-g.qty.to_numpy(),-g.dep_recent.to_numpy(),-g.dep_qty.to_numpy()))
            old = past.loc[j]
            assert (y[learn[:100]].sum(),y[dept[:100]].sum(),y[learn[:200]].sum(),int(y.sum())) == (
                   old.learned,old.dept,old.first200,old.retrieved)
            vals = episode(y,learn,dept,np.random.default_rng([20261215,int(j)]))
            records.append(dict(period=date,product=j,**vals))
        del x
    r = pd.DataFrame(records)
    assert len(r)==len(past)==728
    r.to_csv('runs/sprint/feedback.csv',index=False)
    print('P9 True')
    for title,g in [*r.groupby('period'),('all',r)]:
        print(title,g.drop(columns=['period','product']).mean().round(6).to_dict())
    extra = r.oracle.mean()-max(r.a.mean(),r.b.mean())
    print('P10',r.bound20.mean()<.10, 'P11', extra>=.10,'oracle gap',extra)
    rng = np.random.default_rng(20261215)
    boot = rng.choice(r.bound20.to_numpy(),size=(5000,len(r)),replace=True).mean(1)
    print('resample bound20 by product only',np.quantile(boot,[.025,.975]))

if __name__=='__main__':
    main()
