"""Synthetic model comparison and paired controls."""
import numpy as np
from scripts.six_mix import odds, oracle, moments, loss, decision, summary


def test_count_conditioning():
    p=np.array([[.9,.9],[.3,.3]])
    q=np.full_like(p,.1)
    y=np.array([[1,1],[0,0]])
    assert np.array_equal(odds(p,q,y,True),[.5,.5])
    assert np.allclose(odds(p,q,y),[.81/.82,.49/1.3])


def test_best_static_and_identity():
    p=np.array([.9,.1,.3,.5])
    q=np.array([.1,.9,.4,.6])
    y=np.array([1.,1.,0.,np.nan])
    w,val=oracle(moments(p,q,y))
    assert abs(val-loss(q+w*(p-q),y)) < 1e-12
    assert 0<=w<=1 and val<=min(loss(p,y),loss(q,y))


def test_negative_control():
    rng=np.random.default_rng(0)
    def obj(first):
        b = rng.uniform(.01,.90,30)
        p = rng.uniform(.01,.90,30)
        return np.arange(first,first+30), rng.integers(0,2,30).astype(float), {"B":b,"F":p,"exchange":p}
    x=decision(obj(0),obj(40),seeds=4)
    cells=[dict(wave=w,cat=c,**x) for w in range(3) for c in range(6)]
    s=summary(cells)
    for v in s["methods"].values():
        assert v["metrics"]["swapped"]["mean"] == 0
        assert v["metrics"]["shared"]["mean"] == 0
