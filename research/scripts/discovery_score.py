"""D1 extension >404 total, D2 direct >341 total, D3 fixed score beats
unchanged, activity and department expansions, D4 >10% net conversion.
See results/discovery_sprint.md. Retain zeros and all seeds.
"""
import numpy as np
import pandas as pd
from discovery_pack import DEST
from sprint_feedback import train
from sprint_transfer import make_pool, pool_features, FEATURES, DATES
from sprint_products import outcomes
from sprint_retrieve import take

SEEDS = ['17','29','43','']


def score(date,k,models):
    db,r = make_pool(date)
    ids = np.load(DEST/f'local{k}.npz')
    predict = np.load(DEST/f'out{k}.npz')
    uids = ids['u']
    assert np.array_equal(ids['j'],r.j) and np.array_equal(uids,db.execute('select u from prof order by u').fetchnumpy()['u'])
    old = db.execute('SELECT j,u FROM pool').df().groupby('j').u.apply(set).to_dict()
    e = db.execute('SELECT j,u FROM early SEMI JOIN specs USING(j)').df().groupby('j').u.apply(set).to_dict()
    order = db.execute('SELECT u FROM active ORDER BY qty DESC,last_day DESC,u LIMIT 2050').fetchnumpy()['u']
    d = db.execute("""SELECT dep,u,q,last_d,qty FROM by_dep JOIN prof USING(u)
             QUALIFY row_number() OVER(PARTITION BY dep ORDER BY q DESC,last_d DESC,qty DESC,u)<=2050
             ORDER BY dep,q DESC,last_d DESC,qty DESC,u""").df()
    by_dep = {i:g.u.to_numpy() for i,g in d.groupby('dep',sort=False)}
    dep = dict(db.execute('SELECT j,dep FROM specs').fetchall())
    sets, blocks = {}, []
    for i,j in enumerate(ids['j']):
        ban = old[j]|e[j]
        a = {'activity': take([],ban,order),'department': take(by_dep[dep[j]],ban,order)}
        for seed in SEEDS:
            for kind,limit in [('direct',100),('extra',500)]:
                ix = predict[kind+seed][i]
                assert ix.min()>=0 and ix.max()<len(uids)
                s = set(uids[ix].tolist())
                assert len(s)==limit and not s&e[j]
                if kind=='extra':
                    assert not s&ban
                a[kind+seed] = s
        sets[j]=a
        all_u = old[j].union(a['activity'],a['department'],a['extra'])
        blocks.append(pd.DataFrame({'j':j,'u':sorted(all_u)}))
    expanded = pd.concat(blocks,ignore_index=True)
    db.execute('DROP TABLE pool')
    db.register('pool',expanded)
    x = pool_features(db)
    assert len(x)==len(expanded) and not x.duplicated(['j','u']).any()
    inputs = x[FEATURES].to_numpy(dtype='float32')
    x['pred'] = np.mean([model.predict_proba(inputs)[:,1] for model in models],axis=0)
    y = outcomes(db,r).groupby('j').u.apply(set).to_dict()
    out = []
    for j,g in x.groupby('j'):
        a = sets[j]
        actual = y.get(j,set())
        rank = g.sort_values(['pred','u'],ascending=[False,True]).u.tolist()
        start = set([u for u in rank if u in old[j]][:100])
        row = dict(product=j,date=date,prior=len(actual&start),total=len(actual))
        row.update({s:len(v&actual) for s,v in a.items()})
        for name in ['activity','department','extra']:
            new = old[j]|a[name]
            end = set([u for u in rank if u in new][:100])
            assert len(end)==len(start)==100
            row['served_'+name]=len(end&actual)
            row['slots_'+name]=len(end-start)
            row['lost_'+name]=len((start-end)&actual)
        out.append(row)
    db.close()
    return pd.DataFrame(out)


def main():
    models = train()
    df = pd.concat([score(t,k,models) for k,t in enumerate(DATES,2)],ignore_index=True)
    df.to_csv(DEST/'scored.csv',index=False)
    a = pd.read_csv('runs/sprint/transfer.csv').set_index('product')
    b = pd.read_csv('runs/sprint/retrieval.csv').set_index('product')
    assert len(df)==728
    for field,prev in [('prior',a.learned),('total',a.n),('department',b.dept),('activity',b.generic)]:
        assert (df[field]==df['product'].map(prev)).all(),field
    for name,g in [*df.groupby('date'),('all',df)]:
        print(name,g.drop(columns=['date','product']).sum().to_dict())
    s = df.sum(numeric_only=True)
    net = s.served_extra-s.prior
    print('D1',s.extra>404,'D2',s.direct>341,'D3',s.served_extra>max(s.prior,s.served_activity,s.served_department),
          'D4',net>.1*s.extra and s.extra>0,'net',net)
    rng = np.random.default_rng(20261215)
    for field in ['prior','served_activity','served_department']:
        delta = (df.served_extra-df[field]).to_numpy()
        print('vs',field,delta.mean(),np.quantile(rng.choice(delta,(5000,len(delta))).mean(1),[.025,.975]),
              'wins/losses',sum(delta>0),sum(delta<0))


if __name__=='__main__':
    main()
