"""P6–8 per sprint48.md. Hold if pooled learned hits exceed activity and
department, retrieval recall below 20%, and >90% zero-positive 20-label
support draws in expectation. Training 2019-12-01 and 2020-01-01 only.
"""
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from sprint_products import context, roster, outcomes
from sprint_panel import DATES

TRAIN = ['2019-12-01','2020-01-01']
FEATURES = ['qty','last_day','active_days','items','online','recent','dep_qty','dep_recent',
            'type_qty','type_recent','color_qty','dep_frac','type_frac','price_dist',
            'buyers','debut','latest','buyer_avg','target_price','target_online']


def zero_probability(total, hits, n):
    return comb(total-hits,n) / comb(total,n)


def make_pool(date):
    db = context(date)
    r = roster(db)
    db.register('markets',r)
    db.execute("""CREATE TEMP TABLE hist AS
        SELECT u,d,j,i,typ,dep,col,price,channel FROM tx JOIN styles ON i=article_id
        WHERE d BETWEEN -60 AND -1""")
    db.execute("""CREATE TEMP TABLE prof AS SELECT u,count(*) qty,max(d) last_day,
        count(distinct d) AS active_days,count(distinct j) items,avg((channel=2)::INT) AS online,
        avg(price) AS avg_price,count(*) FILTER(d>=-7) AS recent FROM hist GROUP BY u""")
    db.execute("""CREATE TEMP TABLE specs AS
        WITH modes AS (SELECT j,dep,typ,col,count(*) cnt FROM hist SEMI JOIN markets USING(j)
        GROUP BY j,dep,typ,col QUALIFY row_number() OVER
        (PARTITION BY j ORDER BY cnt DESC,dep,typ,col)=1),
        meta AS (SELECT j,avg(price) target_price,avg((channel=2)::INT) target_online
        FROM hist SEMI JOIN markets USING(j) GROUP BY j),
        penetration AS (SELECT j,avg(qty) buyer_avg FROM early JOIN prof USING(u) GROUP BY j)
        SELECT * FROM markets JOIN modes USING(j) JOIN meta USING(j) JOIN penetration USING(j)""")
    for x in ['dep','typ','col']:
        db.execute(f"""CREATE TEMP TABLE by_{x} AS SELECT {x},u,count(*) q,max(d) last_d
            FROM hist SEMI JOIN specs USING({x}) GROUP BY {x},u""")
    # At most 50 earlier buyers. Top 550 suffices for a filtered top 500.
    db.execute("""CREATE TEMP TABLE pool AS
       WITH global_order AS (SELECT u FROM prof ORDER BY qty DESC,last_day DESC,u LIMIT 550),
       a AS (SELECT j,u FROM specs CROSS JOIN global_order ANTI JOIN early USING(j,u)
          JOIN prof USING(u) QUALIFY row_number() OVER(PARTITION BY j ORDER BY qty DESC,last_day DESC,u)<=500),
       dtop AS (SELECT dep,u,q,last_d,qty FROM by_dep JOIN prof USING(u) QUALIFY row_number()
          OVER(PARTITION BY dep ORDER BY q DESC,last_d DESC,qty DESC,u)<=550),
       ttop AS (SELECT typ,u,q,last_d,qty FROM by_typ JOIN prof USING(u) QUALIFY row_number()
          OVER(PARTITION BY typ ORDER BY q DESC,last_d DESC,qty DESC,u)<=550),
       b AS (SELECT j,u FROM specs JOIN dtop USING(dep) ANTI JOIN early USING(j,u)
          QUALIFY row_number() OVER(PARTITION BY j ORDER BY q DESC,last_d DESC,qty DESC,u)<=500),
       c AS (SELECT j,u FROM specs JOIN ttop USING(typ) ANTI JOIN early USING(j,u)
          QUALIFY row_number() OVER(PARTITION BY j ORDER BY q DESC,last_d DESC,qty DESC,u)<=500)
       SELECT * FROM a UNION SELECT * FROM b UNION SELECT * FROM c""")
    return db,r


def pool_features(db):
    return db.execute("""SELECT j,u,qty,last_day,active_days,items,online,recent,
       coalesce(b.q,0) dep_qty,coalesce(b.last_d,-61) dep_recent,
       coalesce(c.q,0) type_qty,coalesce(c.last_d,-61) type_recent,coalesce(e.q,0) color_qty,
       coalesce(b.q,0)/qty dep_frac,coalesce(c.q,0)/qty type_frac,
       abs(avg_price-target_price) price_dist,buyers,debut,latest,buyer_avg,target_price,target_online
       FROM pool JOIN specs USING(j) JOIN prof USING(u)
       LEFT JOIN by_dep b USING(u,dep) LEFT JOIN by_typ c USING(u,typ)
       LEFT JOIN by_col e USING(u,col) ORDER BY j,u""").df()


def build(date):
    db,r = make_pool(date)
    x = pool_features(db)
    assert len(r)==x.j.nunique() and not x.duplicated(['j','u']).any()
    assert x.groupby('j').size().between(500,1500).all()
    assert db.execute('SELECT count(*) FROM pool JOIN early USING(j,u)').fetchall()[0][0]==0
    y = outcomes(db,r)
    x['label'] = pd.MultiIndex.from_frame(x[['j','u']]).isin(pd.MultiIndex.from_frame(y[['j','u']]))
    db.close()
    return x, y.j.value_counts().to_dict()


def evaluate(x, total, date, models):
    a = x[FEATURES].to_numpy(dtype='float32')
    for i,model in enumerate(models):
        x[f'm{i}'] = model.predict_proba(a)[:,1]
    x['ensemble'] = x[['m0','m1','m2']].mean(axis=1)
    rows = []
    for j,g in x.groupby('j'):
        y = g.label.to_numpy()
        u = g.u.to_numpy()
        top = np.lexsort((u,-g.ensemble.to_numpy()))[:200]
        activity = np.lexsort((u,-g.last_day.to_numpy(),-g.qty.to_numpy()))
        dept = np.lexsort((u,-g.qty.to_numpy(),-g.dep_recent.to_numpy(),-g.dep_qty.to_numpy()))
        row = dict(period=date,product=j,n=total.get(j,0),retrieved=y.sum(),size=len(y),
                   act=y[activity[:100]].sum(),dept=y[dept[:100]].sum(),
                   learned=y[top[:100]].sum(),first200=y[top].sum())
        for i in range(3):
            row[f'm{i}'] = y[np.lexsort((u,-g[f'm{i}'].to_numpy()))[:100]].sum()
        for n in [5,20]:
            row[f'zero{n}'] = zero_probability(200,int(row['first200']),n)
        rows.append(row)
    return pd.DataFrame(rows)


def summary(r):
    print('products',len(r),'totals',r[['n','retrieved','act','dept','learned','m0','m1','m2','first200']].sum().to_dict(),
          'mean pool',r['size'].mean(),'zero 5/20',r.zero5.mean(),r.zero20.mean())


def main():
    seen, batches, outcomes_train = set(), [], []
    for date in TRAIN:
        x,_ = build(date)
        assert not seen.intersection(x.j)
        seen.update(x.j)
        print('train',date,x.j.nunique(),len(x),x.label.sum(),flush=True)
        batches.append(x[FEATURES].to_numpy(dtype='float32'))
        outcomes_train.append(x.label.to_numpy())
        del x
    a,y = np.vstack(batches),np.concatenate(outcomes_train)
    del batches
    models = []
    for seed in [17,29,43]:
        model = HistGradientBoostingClassifier(learning_rate=.08,max_leaf_nodes=7,
                min_samples_leaf=200,max_iter=60,l2_regularization=10,max_bins=64,
                early_stopping=False,random_state=seed)
        model.fit(a,y)
        models.append(model)
    del a
    rows = []
    for date in DATES:
        x,totals = build(date)
        assert not seen.intersection(x.j)
        seen.update(x.j)
        results = evaluate(x,totals,date,models)
        print(date)
        summary(results)
        rows.append(results)
        del x
    r = pd.concat(rows,ignore_index=True)
    assert len(r)==728 and r.n.sum()==36865
    r.to_csv(Path('runs/sprint/transfer.csv'),index=False)
    summary(r)
    print('P6',r.learned.sum()>max(r.dept.sum(),r.act.sum()),
          'P7',r.retrieved.sum()/r.n.sum()<.2,'P8',r.zero20.mean()>.9)


if __name__=='__main__':
    main()
