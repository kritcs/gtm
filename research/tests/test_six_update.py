"""Synthetic enumeration of 52 conditional maximin and ties."""
from itertools import combinations
import numpy as np
import pytest
from scripts.six_update import change, at_churn, diff


def test_worst_value_optimum():
    rng = np.random.default_rng(41)
    u = np.arange(8)
    old = (u < 3).astype(float)
    for _ in range(30):
        p = rng.random(8)
        r = rng.random(8)
        a = change(u,old,p,r)
        # Equivalent direct worst completion at the expected-value level.
        value = lambda x: ((x-old) * (r*p + (1-r)*old)).sum()
        assert abs(a.sum()-3) < 1e-12
        assert value(a) >= -1e-12
        assert abs(value(a) - max(value(np.isin(u, z)) for z in combinations(u,3))) < 1e-12
        m = int(a[old==0].sum())
        c = at_churn(u, old, p, m)
        assert c.sum() == a.sum() and c[old==0].sum() == m
        assert p@c >= p@a-1e-12


def test_no_unjustified_changes_or_credit():
    u = np.arange(4)
    old = np.array([1., 1., 0., 0.])
    p = 1-old
    assert np.array_equal(change(u,old,p,.5), old)
    assert np.array_equal(change(u,old,p,.75), p)
    assert np.array_equal(change(u,old,p,0.), old)
    with pytest.raises(ValueError):
        change(u,old,p,1.01)
    a = diff(np.array([np.nan, 0., 1., 1.]),p,old)
    assert a == dict(changed=1., swaps=2, empty=0, lower=.5, known=1., upper=1.)


def test_absolute_pessimist_can_hurt_relative_value():
    u, old = np.arange(2), np.array([1.,0.])
    prob, response = np.array([.60,.42]), np.array([.60,1.])
    assert (prob*response).argmax() == 1
    assert np.array_equal(change(u,old,prob,response),old)
