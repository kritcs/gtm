"""Synthetic checks for registration 47."""

import csv
from io import StringIO

from scripts.belief_fixed_audit import audit


def test_pooled_fixed_prefix():
    rows = csv.DictReader(StringIO("""T,u,i,p,a,stars,system,y
1,01,2,9,3,5,2,0
1,01,10,9,4,1,2,1
1,01,1,1,8,5,8,1
2,01,2,2,1,5,3,0
2,01,10,1,3,5,1,1
1,1,10,1,1,1,1,1
"""))
    result = audit(rows)
    one = result["1"]
    assert (one["slots"], one["decisions"]) == (2, 2)
    assert one["p"] == dict(hits=1, covered=1, changed=0, gained=0, lost=0)
    assert one["a"] == dict(hits=2, covered=2, changed=2, gained=1, lost=0)
    assert one["stars"] == dict(hits=0, covered=0, changed=1, gained=0, lost=1)
    assert one["system"] == dict(hits=1, covered=1, changed=1, gained=0, lost=0)
    assert one["random"] == dict(hits=2/3 + 0.5, covered=2/3 + 0.5)
    two = result["2"]
    assert (two["slots"], two["decisions"]) == (4, 2)
    assert two["a"] == two["system"] == dict(hits=3, covered=2, changed=1, gained=1, lost=0)
    assert two["p"] == two["stars"] == dict(hits=2, covered=2, changed=0, gained=0, lost=0)
    assert two["random"] == dict(hits=2.5, covered=2)
    assert result["4"] == result["8"]
    assert result["8"]["slots"] == 5
    assert result["8"]["random"] == dict(hits=3, covered=2)


def test_last_movie_can_replace_eighth():
    rows = [dict(T=0, u="x", i=str(i), p=-i, a=i, stars=i, system=i, y=int(i == 9))
            for i in range(10)]
    for budget, stats in audit(rows).items():
        assert stats["slots"] == int(budget)
        assert stats["a"] == dict(hits=1, covered=1, changed=1, gained=1, lost=0)
        assert stats["random"]["covered"] == 1 / (11 - int(budget))
