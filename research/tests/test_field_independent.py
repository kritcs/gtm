"""Synthetic count checks only."""
from fractions import Fraction as F
from io import StringIO
from itertools import permutations
from unittest import TestCase

from scripts.field_independent import Launch, audit, evaluate, split


class IndependentTest(TestCase):
    def test_one_hit_is_either_seen_or_left(self):
        # If observed, it cannot be won. If unobserved, the probe ties.
        k, r, win, tie, score_k, score_r, oracle = split(1, 0)
        self.assertEqual((k, r, win, tie, score_k, score_r, oracle),
                         (F(1, 2), 0, F(1, 2), F(1, 2), F(1, 2), 0, F(1, 2)))
        a = audit([Launch("a", "x", 1, 1, 0, 0)], "split")
        self.assertEqual(a["fair_vs_coin"], -F(1, 4))
        self.assertEqual(a["hindsight"], F(3, 4))
        self.assertIsNone(a["fair_vs_matched"])

    def test_full_count_grid_and_symmetry(self):
        rows = [Launch("a", str((k, r)), k, r, 0, 0) for k in range(21) for r in range(21)]
        for row in rows:
            self.assertEqual(split(row.k0, row.r0)[4], split(row.r0, row.k0)[5])
        self.assertEqual(audit(rows, "split")["tie_shift"], 0)

    def test_temporal_reversal_and_tie(self):
        a = audit([Launch("d", "x", 2, 0, 0, 4), Launch("d", "y", 1, 1, 3, 1)], "temporal")
        self.assertEqual(a["signed_persistence"], -2)
        self.assertEqual(a["tie_shift"], F(1, 2))
        self.assertEqual(a["fair_vs_coin"], -1)
        self.assertEqual(a["tie_K_vs_coin"], -F(1, 2))
        self.assertEqual(a["tie_R_vs_coin"], -F(3, 2))
        self.assertEqual(a["hindsight"], F(7, 2))

    def test_derangement_enumeration_and_singletons(self):
        rows = [Launch("d", str(i), *v) for i, v in enumerate(
            [(1, 0, 2, 1), (1, 1, 0, 5), (0, 2, 1, 4), (0, 3, 3, 0)])]
        rows.append(Launch("e", "4", 20, 0, 0, 20))
        a = audit(rows, "temporal")
        deranged = []
        for perm in permutations(range(4)):
            if all(i != j for i, j in enumerate(perm)):
                deranged.append(sum(rows[i].k1 if j in (0, 1) else rows[i].r1
                                    for i, j in enumerate(perm)))
        self.assertEqual(a["tie_K_matched_score"], F(sum(deranged), 4 * len(deranged)))
        self.assertEqual(a["tie_K_vs_swap_singleton_self"], a["tie_K_vs_matched"] * F(4, 5))
        self.assertEqual(a["tie_K_vs_swap_singleton_coin"], a["tie_K_vs_swap_singleton_self"] - 2)

    def test_ledger(self):
        head = "source,date,product,K0,R0,K1,R1\n"
        first = "s,a,x,20,0,0,0\n"
        a = evaluate(StringIO(head + first + "s,a,y,0,0,0,20\ns,b,x,0,0,0,0\n"))
        self.assertEqual(a["singleton_fraction"], F(1, 3))
        self.assertEqual(a["split"]["fair_vs_matched"], 10)
        for bad in ("", first * 2, "s,a,x,20,0,1,0", "s,a,x,-1,0,0,0", first + "t,b,y,0,0,0,0"):
            with self.assertRaises(ValueError):
                evaluate(StringIO(head + bad))

    def test_both_retail_sources(self):
        from scripts.field_independent import by_source
        head = "source,date,product,K0,R0,K1,R1\n"
        a, b = "a,d,item,1,0,1,0\n", "b,d,item,1,1,1,1\n"
        self.assertEqual(list(by_source(StringIO(head+a+b))),
                         [evaluate(StringIO(head+s)) for s in (a,b)])
        for bad in ("", a+b+a, a+"b", a+"a,d,item,0,0,0,1"):
            with self.assertRaises(ValueError):
                list(by_source(StringIO(head+bad)))
