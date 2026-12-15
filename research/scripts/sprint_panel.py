"""P3 (sprint48.md). Independent earlier cohorts. Require >=200 unique dev
products over three dates, >=25% nonempty, perfect mean >1 and no overlapping
products. Report per-date and pooled. No branch on outcome per product.
"""
from sprint_products import context, roster, outcomes
import numpy as np

DATES = ('2020-02-01','2020-03-15','2020-05-01')


def panel():
    seen, counts = set(), []
    for date in DATES:
        db = context(date)
        r = roster(db)
        assert not set(r.j)&seen
        seen.update(r.j)
        y = outcomes(db,r)
        a = r.j.map(y.j.value_counts()).fillna(0).to_numpy()
        n = db.execute('select count(*) from active').fetchall()[0][0]
        print(date,len(r),n,len(y),(a>0).sum(),a.clip(max=100).mean(),(100*a/(n-r.buyers.to_numpy())).mean())
        counts.extend(a)
        db.close()
    v = np.array(counts)
    print('pooled',len(v),sum(v),(v>0).sum(),v.clip(max=100).mean())
    print('P3',len(v)>=200 and (v>0).mean()>=.25 and v.clip(max=100).mean()>1)

if __name__=='__main__':
    panel()
