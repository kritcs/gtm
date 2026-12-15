"""Synthetic tests only."""
import numpy as np
from scripts.six_half import components


def test_resampling_cost():
    p=np.array([.3,.6,.2])
    q=np.array([.5,.2,.1])
    y=np.array([np.nan,1.,1.])
    weights=np.array([0.,1.])
    a,_=components(y,p,q,weights)
    assert abs(a["directional"])+abs(a["stable"]) < 1e-12
    assert a["variable"]>0 and abs(a["gain"]-a["full_gain"]/4)<1e-12
    b,_=components(y,p,q,np.ones(10))
    assert b["variable"]==0 and b["directional"]>0


def test_endpoints_agree():
    p=np.array([.4,.8,.2])
    y=np.array([1.,0.,1.])
    a,_=components(y,p,p,np.linspace(0,1,10))
    assert max(abs(a[k]) for k in ["directional","stable","variable","gain"]) < 1e-12
