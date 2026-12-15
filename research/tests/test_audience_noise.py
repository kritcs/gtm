import numpy as np
import pytest
from scripts.audience_noise import allocations,metrics


def test_noise_fixed_total():
    draws=allocations(np.array([0,1,15,39,40]),5000,np.random.default_rng(789))
    assert (draws[:,0]==0).all() and (draws[:,-1]==20).all()
    assert draws[:,3].min()==19 and draws[:,3].max()==20
    assert abs(draws[:,1].mean()-.5)<.03
    assert abs(draws[:,2].mean()-7.5)<.1
    with pytest.raises(ValueError):
        allocations(np.array([41]),2,np.random.default_rng(1))


def test_metrics():
    d=np.array([[2,0,-1,1],[0,0,0,0],[-1,1,-3,0]])
    assert metrics(d,np.array([1,0,0,1])).tolist()==[[1,1,3],[0,0,0],[1,-1,3]]
