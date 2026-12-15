"""43. Positive control on the already scored registration 42 respondents.

V1 Direct expectations beat the logged platform score in mean squared error
on later recorded stars. V2 Own expectation beats assigning the other matched
movie's expectation within a person on that rated subset. V3 A chronological
machine + expectation ridge improves on machine ridge in pooled MSE.
Hold iff strict reduction, NA if no support. Further conditions in
results/belief_sprint.md. Conditional ratings only, no tuning or new horizons.
"""
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

if __package__:
    from . import belief_forward as f
else:
    import belief_forward as f
bp = f.bp


def attach(q,ratings):
    """Obtain first valid stars on the original interval, rejecting conflicting ties."""
    hits = ratings.merge(q[['u','i','T']],on=['u','i'],how='inner')
    if (hits.t<=hits['T']).any():
        raise ValueError('past rating')
    hits = hits.loc[hits.t<=hits['T']+28*f.DAY]
    hits = hits.loc[hits.t==hits.groupby(['u','i']).t.transform('min')]
    if (hits.groupby(['u','i']).r.nunique()>1).any():
        raise ValueError('conflicting first star values')
    result = q.merge(hits[['u','i','r']].drop_duplicates(),on=['u','i'],how='left',validate='1:1')
    if not np.array_equal(result.r.notna().astype(int),result.y):
        raise ValueError('incidence mismatch')
    return result


def ridge(tr,te,rich):
    # Three direct, already present machine summaries. Shrink to the training mean.
    cols = ['x_sys','x_g_cf_stars','x_g_i_shrunk','x_g_u_shrunk']
    if rich:
        cols += ['stars','sure']
    scale = StandardScaler()
    model = Ridge(alpha=10).fit(scale.fit_transform(tr[cols]),tr.r)
    return np.clip(model.predict(scale.transform(te[cols])),.5,5.)


def score_ridge(q):
    hits = q.loc[q.y==1].copy()
    blocks = []
    for T,te in hits.loc[hits['T']>=f.TEST].groupby('T'):
        tr = hits.loc[hits['T']+28*f.DAY<T]
        if tr.empty:
            raise ValueError('no past rated examples')
        blocks.append(te.assign(machine=ridge(tr,te,False), augmented=ridge(tr,te,True),
                                n_train=len(tr)))
    return pd.concat(blocks,ignore_index=True)


def compare(x,left,right):
    if x.empty:
        return None
    a,b = x[left]-x.r,x[right]-x.r
    d = b**2-a**2
    worst = {}
    for key in ['u','i','T']:
        blocks = d.groupby(x[key]).sum()
        worst[key] = float(d.sum()-blocks.max())
    return dict(n=len(x),users=x.u.nunique(),films=x.i.nunique(),
                left_mse=float((a**2).mean()),right_mse=float((b**2).mean()),
                left_mae=float(a.abs().mean()),right_mae=float(b.abs().mean()),
                mse_reduction=float(d.mean()),wins=int((d>0).sum()),losses=int((d<0).sum()),
                ties=int((d==0).sum()),worst_total=worst)


def controls(x,frame):
    result = {}
    for mode in ('user','movie','slate'):
        other = []
        for _,block in frame.groupby('T'):
            block = block.reset_index(drop=True)
            ix = f.swaps.pairs(block[['u','i','T','t','source','system','exposed','stars','sure','p']],mode)
            s = block.iloc[ix.ravel()][['u','i','T']].copy()
            s['other'] = block.stars.to_numpy()[ix[:,::-1].ravel()]
            other.append(s)
        shared = x.merge(pd.concat(other),on=['u','i','T'],validate='1:1')
        result[mode] = compare(shared,'stars','other')
    return result


def main():
    # Rebuild all eligible cohorts including the original four training months.
    q = f.panel()
    r = bp.read(bp.NAMES[1])
    r = r.loc[r.r.between(.5,5)&(r.r*2%1).eq(0)].copy()
    r['t'] = bp.align(r.t)
    q = attach(q,r)
    x = score_ridge(q)
    test,_ = f.forward(q.drop(columns=['r']))
    frozen = pd.read_csv(f.OUT/'belief_predictions.csv',dtype={'u':'str','i':'str'})
    keys = ['T','u','i']
    if len(x)!=74 or len(frozen)!=16301:
        raise ValueError('wrong denominator')
    check = test.merge(frozen,on=keys,validate='1:1',suffixes=('_new','_old'))
    if len(check)!=len(test) or len(test)!=len(frozen) or any(
            not np.allclose(check[k+'_old'],check[k+'_new'],rtol=0,atol=1e-10) for k in ['y','p','a']):
        raise ValueError('forecast replay disagreement')
    ok = x.system.between(.5,5.)
    p = compare(x.loc[ok],'stars','system')
    learned = compare(x,'augmented','machine')
    matched = controls(x,test)
    report = dict(system_excluded=int((~ok).sum()),direct=p,learned=learned,
            vs_collaborative=compare(x,'stars','x_g_cf_stars'),
            matched=matched,aged_week=compare(x.loc[ok & (x['T']-x.t>=7*f.DAY)],'stars','system'),
            by_date={f.date(t):dict(n_train=int(v.n_train.iloc[0]),n=len(v),
                direct=compare(v.loc[ok.loc[v.index]],'stars','system'),
                learned=compare(v,'augmented','machine')) for t,v in x.groupby('T')})
    report['holds'] = [z['mse_reduction']>0 if z is not None else None for z in (p,matched['user'],learned)]
    report['positive_control'] = bool(all(report['holds']) and matched['user']['n']>=10 and
        min(p['worst_total'].values())>0 and report['aged_week'] and report['aged_week']['mse_reduction']>0)
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__=='__main__':
    main()
