"""H3: swapping only unseen recommendation slots for seven-day popularity
gains >.10 overall MAP points and >.10 on first-only H&M targets, with no
repeat-only change. H4: full masked popularity still beats repaired first MAP.
S5: among Stack outside-thread first-comment pairs, predict positive top-100
hits from latest post on validation and old test. Both required. See sprint48.
"""
import json
from collections import defaultdict
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from sprint_ranks import ap

BASE = Path('data/relbench')


def replace(ranking, seen, fallback):
    fill = (x for x in fallback if x not in seen)
    return [x if x in seen else next(fill) for x in ranking]


def hm():
    db = duckdb.connect(config={'threads':2,'memory_limit':'650MB','temp_directory':'runs/sprint/tmp'})
    truth = pd.read_parquet(BASE/'rel-hm/tasks/user-item-purchase/test.parquet')
    t = truth.timestamp.max()
    y = truth[truth.timestamp==t].set_index('customer_id').article_id
    pred = pd.read_csv('runs/idgnn_hm/test_pred.csv',parse_dates=['timestamp'])
    p = pred[pred.timestamp==t].set_index('customer_id').article_id.map(json.loads)
    db.register('queries',y.reset_index()[['customer_id']])
    db.execute("CREATE VIEW sales AS SELECT * FROM 'data/relbench/rel-hm/db/transactions.parquet'")
    h = db.execute("""SELECT s.customer_id, list(distinct s.article_id)
                 FROM sales s SEMI JOIN queries USING (customer_id)
                 WHERE t_dat <= ? GROUP BY 1""",[t]).fetchall()
    past = {u:set(xs) for u,xs in h}
    pop = [x[0] for x in db.execute("""SELECT article_id FROM sales WHERE t_dat <= ?
           AND t_dat > ? GROUP BY 1 ORDER BY count(*) DESC, 1""",[t,t-pd.Timedelta(days=7)]).fetchall()]
    results = defaultdict(list)
    for u, items in y.items():
        seen = past.get(u,set())
        old = p.at[u][:12]
        fixed = replace(old,seen,pop)
        assert len(set(fixed)) == 12
        masked = [x for x in pop[:len(seen)+12] if x not in seen][:12]
        reps = set(items) & seen
        new = set(items)-seen
        for label, targets in [('all',set(items)),('first',new),('repeat',reps)]:
            if targets:
                results[label].append([ap(lst,targets,12) for lst in (old,fixed,masked)] +
                                      [len(targets.intersection(lst)) for lst in (old,fixed,masked)])
    for label, rows in results.items():
        a = np.array(rows)
        change = a[:,1] - a[:,0]
        print(label,'users',len(a),'means',a[:,:3].mean(0),'hits',a[:,3:].sum(0),
              'improved, worse', (change>0).sum(), (change<0).sum(),
              'delta, user SE',change.mean(),change.std(ddof=1)/np.sqrt(len(a)))
    delta = {k:np.mean([b-a for a,b,*_ in rows]) for k,rows in results.items()}
    print('H3',delta['all']>.1 and delta['first']>.1 and delta['repeat']==0,
          'H4',np.mean([m-b for _,b,m,*_ in results['first']])>0)


def stack(split):
    df = pd.read_parquet(BASE/f'rel-stack/tasks/user-post-comment/{split}.parquet')
    t = df.timestamp.max()
    df = df[df.timestamp==t]
    p = pd.read_parquet(BASE/'rel-stack/db/posts.parquet',columns=['Id','OwnerUserId','ParentId','CreationDate'])
    p = p[(p.CreationDate<=t)&p.OwnerUserId.notna()&(p.OwnerUserId!=-1)].copy()
    p['root'] = p.ParentId.fillna(p.Id)
    roots = p.set_index('Id').root.to_dict()
    owned = p[p.OwnerUserId.isin(df.UserId)].groupby('OwnerUserId').root.apply(set).to_dict()
    c = pd.read_parquet(BASE/'derived/stack_user_post.parquet')
    c = c[c.CreationDate<=t]
    hist = c[c.UserId.isin(df.UserId)].groupby('UserId').PostId.apply(set).to_dict()
    newest = p.sort_values(['CreationDate','Id'], ascending=[False,True]).Id.tolist()
    counts = c[c.CreationDate>t-pd.Timedelta(days=7)].groupby('PostId').size().to_dict()
    pop = sorted(newest,key=lambda x:-counts.get(x,0))
    out = []
    for row in df.itertuples():
        seen = hist.get(row.UserId,set())
        threads = owned.get(row.UserId,set())

        def allowed(x):
            return x in roots and x not in seen and roots[x] not in threads
        targets = {x for x in row.PostId if allowed(x)}
        if targets:
            import itertools
            l = [list(itertools.islice(filter(allowed,order),100)) for order in (newest,pop)]
            out.append([len(targets)]+[len(targets.intersection(xs)) for xs in l]+[ap(xs,targets,100) for xs in l])
    a = np.asarray(out)
    print(split,'users',len(a),'positives, latest hits, popular hits',a[:,:3].sum(0),
          'MAP',a[:,3:].mean(0))
    return a[:,1].sum()>0


if __name__=='__main__':
    hm()
    print('S5',all([stack('val'),stack('test')]))
