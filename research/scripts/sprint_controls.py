"""P4 department history will beat generic activity and matched swapped
department on pooled mean hits@100. P5 at least 25% of pairs have identical
department or largely overlapping lists. See results/sprint48.md.
"""
import numpy as np
import pandas as pd
from sprint_products import context, roster, outcomes
from sprint_panel import DATES


def match(r):
    # Greedy matching, pre-outcome. Sort older targets first and ID on ties.
    rows = {x.j:x for x in r.sort_values(['debut','j']).itertuples()}
    pairs = []
    while len(rows)>=2:
        j = next(iter(rows))
        a = rows.pop(j)
        def cost(k):
            b = rows[k]
            return (abs(a.debut-b.debut)/10+abs(a.latest-b.latest)/7+
                    abs(np.log(a.buyers/b.buyers)), k)
        k = min(rows,key=cost)
        rows.pop(k)
        pairs.append((j,k))
    return pairs


def rank(date):
    db = context(date)
    r = roster(db)
    pairs = match(r)
    early = db.execute('SELECT j,u FROM early SEMI JOIN targets USING(j)').df().groupby('j').u.apply(set).to_dict()
    profiles = db.execute("""SELECT j,dep,count(*) cnt FROM tx JOIN styles ON i=article_id
                        SEMI JOIN targets USING(j) WHERE d<0 GROUP BY 1,2 ORDER BY cnt DESC,dep ASC""").df()
    deps = profiles.drop_duplicates('j').set_index('j').dep.to_dict()
    activity = db.execute('SELECT u FROM active ORDER BY qty DESC, last_day DESC, u').fetchnumpy()['u']
    dep = db.execute("""SELECT dep,tx.u,count(*) AS purchases, max(d) AS recent, max(qty) AS qty
      FROM tx JOIN styles ON i=article_id JOIN active ON tx.u=active.u
      WHERE d<0 AND d>=-60 GROUP BY 1,2 ORDER BY dep,purchases DESC,recent DESC,qty DESC,tx.u""").df()
    dep_top = {k:x.u.to_list()[:150] for k,x in dep.groupby('dep',sort=False)}
    pred = {}
    for pairno,(j,k) in enumerate(pairs):
        for a,b in [(j,k),(k,j)]:
            def top(pool):
                eligible = dict.fromkeys(x for x in pool+activity[:150].tolist() if x not in early[a])
                return set(list(eligible)[:100])
            pred[a] = (pairno,deps[a]==deps[b],top([]),top(dep_top[deps[a]]),top(dep_top[deps[b]]))
            assert all(len(x)==100 and not x&early[a] for x in pred[a][2:])
    # Freeze recommendations before joining future outcomes.
    y = outcomes(db,r).groupby('j').u.apply(set).to_dict()
    result = []
    for j,(pid,same,base,dep,swap) in pred.items():
        ys = y.get(j,set())
        result.append(dict(date=date,pair=pid,same=same,overlap=len(dep&swap),
                           activity=len(base&ys),dept=len(dep&ys),swap=len(swap&ys),n=len(ys)))
    db.close()
    return pd.DataFrame(result)


def summarize(r):
    print('markets',len(r),'hits',r[['activity','dept','swap']].sum().to_list(),
          'mean',r[['activity','dept','swap']].mean().to_list(),
          'same department',r.same.sum(),'mean overlap',r.overlap.mean())
    pairs = r.groupby(['date','pair']).mean(numeric_only=True)
    share = (pairs.same.eq(1) | (pairs.overlap>=80)).mean()
    print('P5 high overlap',share)
    if r.date.nunique()>1:
        print('P4',r.dept.sum()>max(r.activity.sum(),r.swap.sum()),'P5',share>=.25)
        for key in ['activity','swap']:
            diff = (pairs.dept-pairs[key]).to_numpy()
            rng = np.random.default_rng(20261215)
            boot = rng.choice(diff,(5000,len(diff)),replace=True).mean(1)
            print('vs',key,'means, paired interval',diff.mean(),np.quantile(boot,[.025,.975]))
        print('different departments totals',r[~r.same][['activity','dept','swap']].sum().tolist())


if __name__=='__main__':
    rows = []
    for t in DATES:
        panel = rank(t)
        print(t)
        summarize(panel)
        rows.append(panel)
    summarize(pd.concat(rows,ignore_index=True))
