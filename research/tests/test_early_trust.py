from itertools import permutations
import numpy as np
import pytest
from scripts.early_trust import train, evaluate, decompose, side


def test_policy_and_mask():
    x = np.array([[.8,.1],[.5,.9]])
    b = np.array([.2,.25])
    y = np.array([.0,1.])
    a, g, blind = train(x,b,y,0)
    assert np.all(a == .5) and g == .5 and np.all(blind == .5)
    for actual, expected in zip(train(x,b,y,1), train(x,b,np.zeros(2),1)):
        assert np.allclose(actual, expected)
    assert np.allclose(side(np.array([.49,.5,.51])), [0,.5,1])


@pytest.mark.parametrize("y", [0., .5, 1.])
def test_exact_counterfactual(y):
    w = np.array([.1, .8, .6])
    h = np.array([.41,.82,.91])
    b = .62
    r = evaluate(h, b, y, w, .55, np.array([.22,.21,.2]), 4)
    naive = np.mean([np.mean((b+np.array(t)*(h-b)-y)**2) for t in permutations(w)])
    assert r["random_assignment"] == pytest.approx(naive)
    assert r["uniform_mean"] == pytest.approx(np.mean((b+w.mean()*(h-b)-y)**2))
    assert r["full_local"] == pytest.approx((3*r["local"] + r["B"])/4)
    d = decompose(r)
    assert d["oracle"] == pytest.approx(np.mean((b+d["v"]*(h-b)-y)**2))
    assert d["calibration_gap"] >= -1e-14
    if y == .5:
        assert r["accuracy_local"] == .5


def test_no_disagreement():
    r = evaluate(np.full(4,.6), .6, 1., np.arange(4)/4, .6, .3, 5)
    assert decompose(r)["local_gain_over_oracle"] == 0.
