"""O1: outside-pool accounts for >80% of attainable missing hits.
O2: in-pool ranking gap >=.5 hits/product. O3: >half of products have
zero ranking headroom. All point rules pooled on frozen development data.
See results/discovery_sprint.md. No model fitting.
"""
from pathlib import Path
import numpy as np
import pandas as pd

D = Path('runs/sprint')


def decompose(total, available, served, k=100):
    if not 0 <= served <= min(available,k) <= available <= total:
        raise ValueError('inconsistent hit counts')
    return (served, min(available,k)-served, min(total,k)-min(available,k), max(total-k,0))


def main():
    x = pd.read_csv(D/'transfer.csv')
    y = pd.read_csv(D/'retrieval.csv').rename(columns={'date':'period'})
    z = x.merge(y,on=['period','product'],validate='one_to_one')
    assert len(z)==len(x)==len(y)==728 and (z.n==z.total).all() and (z.base==z.retrieved).all()
    assert z.n.sum()==36865 and z.learned.sum()==341 and z.retrieved.sum()==1382
    cols = ['served','rank','outside','capacity']
    z[cols] = [decompose(i.n,i.retrieved,i.learned) for i in z.itertuples()]
    assert (z[cols].sum(axis=1)==z.n).all()
    for period,g in [*z.groupby('period'),('all',z)]:
        m = g[cols].sum()
        print(period,len(g),m.tolist(),'no rank headroom',(g['rank']==0).sum(),
              'no candidate positive',(g.retrieved==0).sum(),'all empty',(g.n==0).sum(),
              'rank gap',g['rank'].mean(),'outside share',m.outside/(m.outside+m['rank']))
    for method in ['union','cos','wrong','dept_y','generic']:
        new = z.union if method=='union' else z.base+z[method]
        delta = new.clip(upper=100)-z.base.clip(upper=100)
        print(method,'extra oracle',delta.sum(),'markets changed',(delta>0).sum(), 'mean',delta.mean())
    print('O1',m.outside/(m.outside+m['rank'])>.8,'O2',z['rank'].mean()>=.5,
          'O3',(z['rank']==0).mean()>.5)
    z[['period','product',*cols]].to_csv(D/'oracle.csv',index=False)


if __name__=='__main__':
    main()
