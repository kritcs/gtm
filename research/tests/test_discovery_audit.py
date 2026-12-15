import math
from itertools import combinations
from statistics import mean, pvariance
from scripts.discovery_audit import moment


def test_design():
    for values in [[], [0], [1], [-1,1,1,0,0], [1,-1,0,0,0,0,0]]:
        for cap in [1,2,5,20]:
            N = len(values)
            var,p,n = moment(N,values.count(1),values.count(-1),cap)
            draws=list(combinations(values,n))
            est=[sum(d)*N/max(n,1) for d in draws]
            assert math.isclose(mean(est),sum(values),abs_tol=1e-9)
            assert math.isclose(pvariance(est),var,abs_tol=1e-9)
            assert math.isclose(mean(any(d) for d in draws),p,abs_tol=1e-9)
