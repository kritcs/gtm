import numpy as np
import pandas as pd
import pytest

from scripts import belief_forward as bf


def test_time_gate_and_fingerprint():
    q = pd.DataFrame({'u':['a','b','c','d'],'i':['m']*4,'T':[10]*4})
    t = 10+28*bf.DAY
    r = pd.DataFrame({'u':['a','b','c','c'],'i':['m']*4,'t':[t,t+1,11,12]})
    q['y'] = bf.targets(q,r)
    assert q.y.tolist()==[1,0,1,0]
    fp = bf.fingerprint(q)
    assert fp==bf.fingerprint(q.iloc[::-1])
    assert fp['origins']['1970-01-01']['hits']==2
    r.loc[0,'t']=10
    with pytest.raises(ValueError):
        bf.targets(q,r)


def test_no_future_graph_or_exposure():
    T = bf.TEST
    q = pd.DataFrame(dict(u=['a','a'], i=['m','n'],t=[T-5*bf.DAY]*2,system=[3,4],source=[1,2]),index=[7,11])
    history = pd.DataFrame(dict(u=['a','b'],i=['o','m'],t=[T-5,T],r=[4,2]))
    rec = pd.DataFrame(dict(u=['a','a'],i=['m','n'],t=[T-bf.DAY,T-bf.DAY-1]))
    past = pd.DataFrame(dict(u=['a'],i=['k'],stars=[2],sure=[1]))
    a = bf.features(q,history,rec,past,T)
    b = bf.features(q,history.iloc[:1],rec.iloc[1:],past,T)
    pd.testing.assert_frame_equal(a,b)
    assert a.x_exposed.tolist()==[0,1]
    assert list(a.index)==[7,11]
    assert not any(k in a.columns for k in ('stars','sure','y'))


def synthetic():
    s = []
    for j,t in enumerate([bf.TEST-50*bf.DAY,bf.TEST,bf.TEST+31*bf.DAY]):
        for u in range(4):
            for i in range(3):
                s.append(dict(u=f'u{u}',i=f'i{i}-{j}',T=t,t=t-9*bf.DAY,
                    x_a=1,system=3,source=2,exposed=False,stars=2+i,sure=1+u,
                    nprior=0,y=int(i==2 and u!=1)))
    return pd.DataFrame(s)


def test_forward_control():
    q = synthetic()
    x,m = bf.forward(q)
    a = bf.summary(x,m)
    assert a['pooled']['top']['decisions']==8
    assert a['pooled']['top']['gain']==6
    assert a['pooled']['top']['oracle']==6
    assert a['pooled']['gain_per_1000']>0
    assert not a['advance']
    assert a['matched']['user']['pairs']==8
    assert a['matched']['slate']['pairs']==8
    assert a['matched']['movie']['pairs']==12
    q.loc[q['T']>=bf.TEST,'y']=0
    b,_ = bf.forward(q)
    # A change in current or later labels cannot alter first-test predictions.
    np.testing.assert_allclose(x.loc[x['T']==bf.TEST,['p','a']],b.loc[b['T']==bf.TEST,['p','a']])


def test_constant_fold():
    q = synthetic()
    q['y']=0
    x,m = bf.forward(q)
    a = bf.summary(x,m)
    assert a['pooled']['gain_per_1000']==0 and not a['advance']
    assert bf.top(x.drop_duplicates(['u','T']))['decisions']==0
