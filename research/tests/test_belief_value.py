import numpy as np
import pandas as pd
import pytest
from scripts import belief_value as bv
from tests.test_belief_forward import synthetic


def test_first_stars():
    q = synthetic().iloc[:3]
    t = q['T'].iloc[0]
    r = pd.DataFrame(dict(u=['u0']*3,i=['i2-0']*3,t=[t+5,t+1,t+1],r=[4,3,3]))
    assert bv.attach(q,r).r.dropna().tolist()==[3]
    r.loc[2,'r']=2
    with pytest.raises(ValueError):
        bv.attach(q,r)


def test_score_and_swap():
    q = synthetic()
    for c in ['sys','g_cf_stars','g_i_shrunk','g_u_shrunk']:
        q['x_'+c] = 3.
    q['y']=1
    q['r']=q.stars
    hits = bv.score_ridge(q)
    assert bv.compare(hits,'augmented','machine')['mse_reduction']>0
    assert bv.compare(hits.iloc[:0],'stars','system') is None
    frame = q.loc[q['T']>=bv.f.TEST].assign(p=.1)
    match = bv.controls(hits,frame)
    assert match['user']['mse_reduction']>0
    assert match['movie']['mse_reduction']==0
    q.loc[q['T']>=bv.f.TEST,'r']=1
    refit = bv.score_ridge(q)
    for c in ['machine','augmented']:
        np.testing.assert_allclose(hits.loc[hits['T']==bv.f.TEST,c],refit.loc[refit['T']==bv.f.TEST,c])
