"""Only synthetic panels."""
from itertools import combinations
from random import Random

import pytest

from scripts import field_overlap as fo


def brute(book, drop=None):
    transfer = k = r = policy = 0
    for roster in book.values():
        def hits(side, lo, hi):
            return sum(u != drop and s == side and lo <= d <= hi
                       for u, (s, d) in roster.items())
        a, b = hits("K", 0, 13), hits("R", 0, 13)
        c, d = hits("K", 14, 27), hits("R", 14, 27)
        k += c
        r += d
        policy += c if a > b else d if b > a else (c + d) / 2
        transfer += c - d if a > b else d - c if b > a else 0
    return transfer, policy - max(k, r)


def test_every_deletion_against_rescoring():
    rng = Random(517)
    for _ in range(30):
        book = {(i % 3, i): {u: (side, rng.choice([-1, 0, 13, 14, 27]))
                             for side, u in zip("KKKRRR", rng.sample(range(11), 6))}
                for i in range(19)}
        a = fo.audit(book)
        assert (a["transfer"], a["gain"]) == brute(book)
        accounts = set().union(*book.values())
        assert a["deleted"] == {u: brute(book, u) for u in accounts}
        intersections = [len(book[x].keys() & book[y].keys())
                         for x, y in combinations(book, 2) if x[0] == y[0]]
        assert (a["shared"], a["pairs"]) == (sum(intersections), len(intersections))


D = "2000-01-01"
P = [("movies", D, "a", "1", "0", "0", "1")]
A = [("movies", D, "a", "K", "u", "13"), ("movies", D, "a", "R", "v", "14")]


def test_reconcile():
    book = fo.reconcile(P, A[::-1], ("movies",), 1)["movies"]
    assert fo.audit(book)["against"]["distinct"] == 1
    with pytest.raises(ValueError, match="after success"):
        fo.reconcile(P + [("movies", "2000-02-01", *P[0][2:])],
                     A + [("movies", "2000-02-01", *x[2:]) for x in A], ("movies",), 1)


@pytest.mark.parametrize("panel,detail", [
    (P + P, A), (P, A[:1]), (P, A + A), (P, [A[0], (*A[1][:4], "u", "14")]),
    (P, [A[0], (*A[1][:5], "13")]), (P, [A[0], (*A[1][:5], "28")]),
    (P, [A[0], (*A[1][:3], "K", "v", "14")]), (P, [("other", *A[0][1:]), A[1]]),
])
def test_corruption(panel, detail):
    with pytest.raises(ValueError):
        fo.reconcile(panel, detail, ("movies",), 1)


def test_retail_identity():
    panel = [(s, *P[0][1:]) for s in ("nearby", "tower")]
    detail = [(s, *row[1:]) for s in ("nearby", "tower") for row in A]
    fo.reconcile(panel, detail, ("nearby", "tower"), 1)
    detail[2] = (*detail[2][:4], "different", "13")
    with pytest.raises(ValueError, match="retail K"):
        fo.reconcile(panel, detail, ("nearby", "tower"), 1)


def test_concentration_and_loss():
    book = {(D, "a"): {"u": ("K", 0), "v": ("K", 14)},
            (D, "b"): {"u": ("R", 13), "w": ("R", 27)}}
    a = fo.audit(book)
    assert a["support"]["distinct"] == a["net_positive"] == 2
    assert a["exposure"]["effective"] == 16/6
    assert a["gain"] == 1 and a["deleted"]["u"] == (0, 0)
    assert "O1 holds. O2 holds." in fo.report("toy", a)
    empty = fo.audit({(D, "a"): {"u": ("K", -1)}})
    assert "O1 unavailable. O2 holds." in fo.report("toy", empty)
