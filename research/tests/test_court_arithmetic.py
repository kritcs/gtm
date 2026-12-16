"""Small fixtures for the archived court comparison. No private files."""
from fractions import Fraction as F

from scripts import court_score as s
from scripts import court_ties as t


def test_uniform_ties_and_shared_unknowns():
    all_equal = [F(1,2)]*9
    one = [F(1)] + [F(0)]*8
    picked = s.pick(all_equal)
    assert picked == t.marginals(all_equal) == [F(1,3)]*9
    assert s.pick(one) == [1]+[F(1,4)]*8
    assert t.bounds(picked,picked,[None]*9) == (0,0)
    assert t.bounds(s.pick(one),picked,[None]*9) == (F(-2,3),F(2,3))


def test_case_mean_and_placement():
    m = [F(i%2) for i in range(9)]
    rates = [F(i,10) for i in range(9)]
    e = rates[::-1]
    p = s.scores(m,rates,e)
    assert sum(p["C"])==sum(p["W"])==sum(p["flat"])
    assert s.pick(p["B"])==s.pick(p["flat"])
    for k in (0,1):
        assert sum(p["C"][i]-p["W"][i] for i in range(9) if m[i]==k)==0
    shrunk = [(v+s.mean(p["B"]))/2 for v in p["B"]]
    assert s.loss(shrunk,m)[2] == s.loss(p["flat"],m)[2]
