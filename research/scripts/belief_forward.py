"""41. Roster and all 28-day incidences must match an independent digest.
42. Expect adding own stars + certainty to improve forward pooled log loss
and top-one hits on multi-candidate person-months. Expect positive log
advantage over reassignment within people, but not within films or batches.
Hold iff those strict gains or nonpositive contrasts as stated, empty = NA.
No validation fit or tuning. Decision rules in results/belief_sprint.md.
"""
import hashlib
import json
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

if __package__:
    from . import belief_panel as bp, belief_graph as bg, belief_swaps as swaps
else:
    import belief_panel as bp, belief_graph as bg, belief_swaps as swaps

OUT = bp.ROOT / 'runs/field'
DAY = bp.DAY
U, I = bp.PAIR
TEST = bp.MONTHS[5]  # August 2023. Four fully resolved monthly origins before this.


def date(t):
    return str(pd.to_datetime(t,unit='s').date())


def targets(q,r):
    """First valid rating after T and through day 28. No selection on later activity."""
    if q.duplicated(bp.PAIR).any():
        raise ValueError('nonunique queries')
    j = r.merge(q[[U,I,'T']],on=bp.PAIR,how='inner')
    if (j.t <= j['T']).any():
        raise ValueError('prior rating on novel pair')
    hits = j.loc[j.t <= j['T']+28*DAY, bp.PAIR].drop_duplicates()
    ans = pd.MultiIndex.from_frame(q[bp.PAIR]).isin(pd.MultiIndex.from_frame(hits))
    return ans.astype(int)


def fingerprint(q):
    counts, keys = {}, []
    for T,x in q.groupby('T'):
        counts[date(T)] = dict(n=len(x), users=x.u.nunique(), films=x.i.nunique(), hits=int(x.y.sum()))
        keys.extend((date(T),str(u),str(i),int(y)) for u,i,y in zip(x.u,x.i,x.y))
    payload = json.dumps(sorted(keys),separators=(',',':'),ensure_ascii=True)
    return dict(origins=counts,sha256=hashlib.sha256(payload.encode('utf8')).hexdigest())


def features(q, history, recs, past, T):
    """All edges precede T. Past forecast controls are from earlier months."""
    g = bg.graph_features(history,q,T)
    for c in list(g):
        if c.endswith(('count','count28','span_days','mass')):
            g[c] = np.log1p(g[c])
        if c.endswith('recency_days'):
            g[c] = np.log1p(g[c]+1)
    g['age'] = np.log1p((T-q.t)/DAY)
    g['sys'] = q.system.fillna(0)
    g['sys2'] = g.sys**2
    for source in (1,2,3):
        g['source'+str(source)] = q.source.eq(source).astype(float)
    # Conservative one-day buffer for distinct recommendation log clock.
    old = recs.loc[recs.t < T-DAY]
    by_pair = old.groupby(bp.PAIR,sort=False).t.agg(['size','max'])
    joined = q[bp.PAIR].join(by_pair,on=bp.PAIR)
    g['shown'] = np.log1p(joined['size'].fillna(0))
    g['days_shown'] = np.log1p((T-joined['max'])/DAY).fillna(0)
    g['exposed'] = joined['size'].notna().astype(float)
    for key in [U,I]:
        g[key+'_shown'] = np.log1p(q[key].map(old[key].value_counts()).fillna(0))
        g[key+'_candidates'] = np.log(q.groupby(key)[key].transform('size'))
        g[key+'_answers'] = np.log1p(q[key].map(past[key].value_counts()).fillna(0))
        for c in ['stars','sure']:
            mean = past.groupby(key)[c].mean()
            g[key+'_'+c] = q[key].map(mean).fillna(3)
    g['batch_n'] = np.log(q.groupby(['u','t']).u.transform('size'))
    if not np.isfinite(g.to_numpy()).all():
        raise ValueError('nonfinite baseline')
    return g.add_prefix('x_')


def panel():
    b,r = bp.read(bp.NAMES[0]),bp.read(bp.NAMES[1])
    r = r.loc[r.r.between(.5,5) & (r.r*2%1).eq(0)].copy()
    r['t'] = bp.align(r.t)
    q = bp.eligible(b,r)
    if len(q)!=23373 or r.t.max() < max(bp.MONTHS)+28*DAY:
        raise ValueError('roster size or inadequate calendar coverage')
    q['y'] = targets(q,r)
    expected = json.loads((OUT/'belief_verify.json').read_text())
    if fingerprint(q)!=expected:
        raise ValueError('independent labels or cohort mismatch')
    print('Independent digest and counts agree.',flush=True)
    # Only users with a recorded answer (seen or unseen) strictly before T.
    first = b.loc[b.seen.ne(-1)].groupby('u').t.min()
    answers = b.loc[b.seen.eq(0),[U,I,'t','stars','sure']].copy()
    del b
    recs = bp.read(bp.NAMES[2])
    recs = recs.loc[recs.u.isin(first.index)].copy()
    parts = []
    for prev,T in zip(bp.MONTHS,bp.MONTHS[1:]):
        users = first.index[first<T]
        h = r.loc[(r.t<T)&r.u.isin(users)]
        # Each edge contributes once with the most recently recorded valid stars.
        h = h.sort_values('t',kind='stable').drop_duplicates(bp.PAIR,keep='last')
        current = q.loc[q['T']==T, ['u','i','T','t','source','system','stars','sure','y']].copy()
        g = features(current.drop(columns=['y','stars','sure']), h,
                     recs.loc[recs.u.isin(users)],answers.loc[answers.t<prev],T)
        current['exposed'] = g.x_exposed.astype(bool)
        current['nprior'] = current.u.map(answers.loc[answers.t<prev].u.value_counts()).fillna(0)
        parts.append(pd.concat([current,g],axis=1))
        print(date(T),len(current),flush=True)
    return pd.concat(parts,ignore_index=True)


def advice(x):
    return np.column_stack([x.stars,x.stars**2,*[x.sure.eq(i).astype(float) for i in (2,3,4,5)]])


def fit(X,y):
    if len(np.unique(y))<2:
        prior = (y.sum()+.5)/(len(y)+1)
        return lambda x: np.full(len(x),prior)
    scale = StandardScaler()
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning)
        model = LogisticRegression(C=.1,max_iter=2000,tol=1e-9).fit(scale.fit_transform(X),y)
    return lambda x: np.clip(model.predict_proba(scale.transform(x))[:,1],1e-7,1-1e-7)


def loss(y,p):
    return np.where(y==1,-np.log(p),-np.log1p(-p))


def forward(q):
    features = [c for c in q if c.startswith('x_')]
    blocks, matches = [], []
    for T in sorted(q['T'].unique()):
        if T<TEST:
            continue
        train = q.loc[q['T'] + 28*DAY < T]
        x = q.loc[q['T'].eq(T)].copy().reset_index(drop=True)
        X0,X1 = train[features].to_numpy(),x[features].to_numpy()
        A0,A1 = advice(train),advice(x)
        x['p'] = fit(X0,train.y.to_numpy())(X1)
        rich = fit(np.column_stack((X0,A0)),train.y.to_numpy())
        x['a'] = rich(np.column_stack((X1,A1)))
        x['delta'] = loss(x.y,x.p)-loss(x.y,x.a)
        for mode in ['user','movie','slate']:
            ix = swaps.pairs(x[['u','i','T','t','source','system','exposed','stars','sure','p']],mode)
            if len(ix):
                j,k = ix.ravel(),ix[:,::-1].ravel()
                matched = x.iloc[j].copy()
                matched['swapped'] = rich(np.column_stack((X1[j],A1[k])))
                matched['advantage'] = loss(matched.y,matched.swapped)-loss(matched.y,matched.a)
                matched['discordant'] = np.repeat(x.y.to_numpy()[ix].sum(axis=1)==1,2)
                matches.append(matched.assign(mode=mode))
        blocks.append(x)
    if not blocks:
        raise ValueError('empty evaluation')
    return pd.concat(blocks,ignore_index=True),pd.concat(matches,ignore_index=True) if matches else None


def delete_one(x,metric):
    total = x[metric].sum()
    return {key:float(total-x.groupby(key)[metric].sum().max()) for key in ['u','i','T']}


def top(x):
    """Each user-month with at least two candidates gets one choice."""
    keys = ['T','u']
    m = x.loc[x.groupby(keys).i.transform('size')>=2]
    def choose(c):
        return m.sort_values([c,I],ascending=[False,True]).drop_duplicates(keys).set_index(keys).sort_index()
    p,a = choose('p'),choose('a')
    d = a.y-p.y
    return dict(decisions=len(p),users=p.index.get_level_values('u').nunique(),
                changed=int((p.i!=a.i).sum()),base=int(p.y.sum()),rich=int(a.y.sum()),
                system=int(choose('system').y.sum()),stars=int(choose('stars').y.sum()),
                oracle=int(m.groupby(keys).y.max().sum()),gained=int((d>0).sum()),
                lost=int((d<0).sum()),gain=int(d.sum()))


def metrics(x):
    if not len(x):
        return None
    return dict(n=len(x),users=x.u.nunique(),movies=x.i.nunique(),hits=int(x.y.sum()),
                hit_users=x.loc[x.y==1].u.nunique(),hit_movies=x.loc[x.y==1].i.nunique(),
                base_loss=float(loss(x.y,x.p).mean()),rich_loss=float(loss(x.y,x.a).mean()),
                gain_per_1000=float(x.delta.mean()*1000),worst_total=delete_one(x,'delta'),top=top(x))


def reassigned(x):
    if x is None or not len(x):
        return None
    return dict(pairs=len(x)//2,discordant=int(x.discordant.sum())//2,targets=metrics(x),
                own_vs_wrong_per_1000=float(x.advantage.mean()*1000),
                worst_total=delete_one(x,'advantage'))


def summary(x,m):
    result = dict(pooled=metrics(x),by_date={date(T):metrics(b) for T,b in x.groupby('T')},
                  by_prior={k:metrics(x.loc[mask]) for k,mask in [
                      ('0',x.nprior==0),('1-20',x.nprior.between(1,20)),('21+',x.nprior>20)]},
                  aged_week=metrics(x.loc[x['T']-x.t>=7*DAY]),
                  matched={mode:reassigned(m.loc[m['mode']==mode] if m is not None else None)
                           for mode in ('user','movie','slate')})
    a = result['pooled']
    def swap(mode):
        v = result['matched'][mode]
        return None if v is None else v['own_vs_wrong_per_1000']>0
    def negative(mode):
        s = swap(mode)
        return None if s is None else not s
    result['holds'] = [a['gain_per_1000']>0,a['top']['gain']>0,swap('user'),
                       negative('movie'),negative('slate')]
    result['advance'] = (all(result['holds'][:3]) and min(a['worst_total'].values())>0
                         and a['top']['rich']>max(a['top']['system'],a['top']['stars'])
                         and result['aged_week'] is not None and result['aged_week']['gain_per_1000']>0
                         and all(v is not None and v['discordant']>=10 and v['own_vs_wrong_per_1000']>0
                                 and v['targets']['gain_per_1000']>0 for v in result['matched'].values()))
    return result


if __name__ == '__main__':
    frame = panel()
    x,m = forward(frame)
    report = summary(x,m)
    (OUT/'belief_result.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    x.to_csv(OUT/'belief_predictions.csv',index=False)
    if m is not None:
        m.to_csv(OUT/'belief_matches.csv',index=False)
    print('Wrote aggregate report to runs/field/belief_result.json')
