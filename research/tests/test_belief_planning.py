"""Synthetic test fixtures only. No registered scenario grid."""
from math import comb

import pytest
from scipy.stats import beta

from scripts.belief_planning import ALPHA,power,threshold


def test_enumerate_integer_sign_threshold():
    for m,t in enumerate(threshold(24,0)):
        matches = [k for k in range(m+1) if 20*sum(comb(m,j) for j in range(k,m+1))<=2**m]
        assert t==min(matches,default=m+1)


def test_positive_cost_matches_direct_confidence_limits():
    n,cost = 27,.08
    for m,t in enumerate(threshold(n,cost)):
        lo = beta.ppf(.025,m,n-m+1) if m else 0
        for k in range(m+1):
            b = beta.ppf(.025,k,m-k+1) if k else 0
            assert (lo*max(0,2*b-1)>cost)==(k>=t)


def test_small_power_and_edges():
    assert power(4,1,1,0)==0
    assert power(5,.3,.9,0)==pytest.approx((.3*.9)**5)
    assert power(37,0,.9,0)==0
    assert power(59,.4,.5,0)<=ALPHA
    assert power(101,.4,.6,.08)<=ALPHA
    assert power(13,1,1,1)==0
