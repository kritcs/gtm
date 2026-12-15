"""D5–7 rules in discovery_sprint.md. Out-of-time augmented-pool model
must exceed 339, source-aware must beat 346 and augmented, and the
source-aware expansion must beat its own original-pool ablation.
"""
import gc
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from discovery_pack import DEST
from sprint_transfer import make_pool, pool_features, FEATURES, TRAIN, DATES
from sprint_products import outcomes

FOLDER = DEST.parent/'d17'
AUGMENT = ['extension','depth']


def expanded(date,k):
    db,r = make_pool(date)
    with np.load(DEST/f'local{k}.npz') as ids:
        u, j = ids['u'], ids['j']
    assert np.array_equal(j,r.j) and np.array_equal(u,db.execute('SELECT u FROM prof ORDER BY u').fetchnumpy()['u'])
    with np.load((FOLDER if k<2 else DEST)/f'out{k}.npz') as pack:
        ix = pack['extra']
        assert ix.shape==(len(j),500) and ix.min()>=0 and ix.max()<len(u)
    extension = pd.DataFrame({'j':np.repeat(j,500),'u':u[ix.ravel()],
                              'position':np.tile(np.arange(1,501),len(j))})
    db.register('addition',extension)
    db.execute('INSERT INTO pool SELECT j,u FROM addition')
    assert db.execute('SELECT count(*) FROM pool JOIN early USING (j,u)').fetchall()[0][0]==0
    x = pool_features(db).merge(extension,on=['j','u'],how='left',validate='one_to_one')
    x['extension'] = x.position.notna().astype('int8')
    x['depth'] = np.log1p(x.position.fillna(0))
    assert x.groupby('j').extension.sum().eq(500).all()
    y = outcomes(db,r)
    x['label'] = pd.MultiIndex.from_frame(x[['j','u']]).isin(pd.MultiIndex.from_frame(y[['j','u']]))
    db.close()
    return x


def evaluate(x,models):
    for label,features in [('aug',FEATURES),('aware',FEATURES+AUGMENT)]:
        a = x[features].to_numpy(dtype='float32')
        seeds = []
        for i,model in enumerate(models[label]):
            key = label+str(i)
            seeds.append(key)
            x[key] = model.predict_proba(a)[:,1]
        x[label] = x[seeds].mean(axis=1)
        del a
    rows = []
    for j,g in x.groupby('j'):
        y, ext, u = g.label.to_numpy(), g.extension.to_numpy()==1, g.u.to_numpy()
        row = dict(product=j,hits=y[ext].sum(),old=y[~ext].sum())
        for name in models:
            for key in [name]+[name+str(i) for i in range(3)]:
                order = np.lexsort((u,-g[key].to_numpy()))
                end = order[:100]
                row[key] = y[end].sum()
                if key==name:
                    start = order[~ext[order]][:100]
                    row[name+'_start'] = y[start].sum()
                    row[name+'_entrants'] = ext[end].sum()
                    row[name+'_in'] = (ext[end]&y[end]).sum()
                    row[name+'_lost'] = y[np.setdiff1d(start,end)].sum()
                    assert row[key]-row[name+'_start']==row[name+'_in']-row[name+'_lost']
        rows.append(row)
    return pd.DataFrame(rows)


def fit_models():
    batches, labels = [],[]
    for i,t in enumerate(TRAIN):
        x = expanded(t,i)
        print(t,'rows',len(x),'positives',x.label.sum(),'extra',(x.label & (x.extension==1)).sum())
        batches.append(x[FEATURES+AUGMENT].to_numpy(dtype='float32'))
        labels.append(x.label.to_numpy())
        del x
    a,y = np.vstack(batches), np.concatenate(labels)
    del batches
    models = {}
    for name, count in [('aug',len(FEATURES)),('aware',len(FEATURES+AUGMENT))]:
        models[name]=[]
        for seed in [17,29,43]:
            lr = HistGradientBoostingClassifier(learning_rate=.08,max_leaf_nodes=7,
                       min_samples_leaf=200,max_iter=60,l2_regularization=10,max_bins=64,
                       early_stopping=False,random_state=seed)
            models[name].append(lr.fit(a[:,:count],y))
    del a
    gc.collect()
    return models


def main():
    models = fit_models()
    rows = []
    for i,t in enumerate(DATES,2):
        r = evaluate(expanded(t,i),models)
        print(t,r.drop(columns='product').sum().to_dict())
        rows.append(r)
    new = pd.concat(rows,ignore_index=True)
    b = pd.read_csv(DEST/'scored.csv')
    df = new.merge(b,on='product',validate='one_to_one')
    assert len(df)==728 and (df.hits==df.extra).all()
    old = pd.read_csv('runs/sprint/transfer.csv').set_index('product')
    assert (df.old==df['product'].map(old.retrieved)).all()
    df.to_csv(FOLDER/'comparison.csv',index=False)
    print('all',new.drop(columns='product').sum().to_dict())
    print('D5',df.aug.sum()>339,'D6',df.aware.sum()>max(346,df.aug.sum()),
          'D7',df.aware.sum()>df.aware_start.sum())
    rng = np.random.default_rng(20261215)
    for first,second in [('aug','served_extra'),('aware','aug'),('aware','aware_start'),('aware','prior')]:
        v = (df[first]-df[second]).to_numpy()
        print(first,second,'net',v.sum(),'mean CI',v.mean(),
              np.quantile(rng.choice(v,(5000,len(v))).mean(1),[.025,.975]))


if __name__=='__main__':
    main()
