"""Exhaustive synthetic checks for follow-up design."""
from itertools import combinations, product
import unittest
from unittest.mock import patch

import numpy as np

from scripts.six_audit_budget import choose


class AuditBudgetTest(unittest.TestCase):
    def check_optimum(self, a, budget):
        original = a.copy()
        selected, remaining, value = choose(a, budget)
        np.testing.assert_array_equal(a, original)
        np.testing.assert_array_equal(selected, np.unique(selected))
        self.assertEqual(len(selected), min(budget, a.any(axis=1).sum()))
        np.testing.assert_array_equal(remaining, np.delete(a, selected, axis=0).sum(axis=0))
        self.assertEqual(value, remaining.max())
        best = min(np.delete(a, subset, axis=0).sum(axis=0).max()
                   for k in range(min(len(a), budget) + 1)
                   for subset in combinations(range(len(a)), k))
        self.assertAlmostEqual(value, best, delta=a.sum(axis=0).max() * 1e-10)

    @patch("scripts.six_audit_budget.milp", side_effect=AssertionError)
    def test_binary(self, _):
        for counts in product(range(4), repeat=3):
            a = np.repeat([[1, 1], [0, 1], [1, 0], [0, 0]], [*counts, 1], axis=0)
            for k in range(len(a) + 1):
                self.check_optimum(a, k)

    def test_general(self):
        rng = np.random.default_rng(928)
        for m in (1, 2, 3, 6):
            for scale in (1e-14, 1., 1e14):
                a = rng.random((7, m)) * scale
                a[rng.random(a.shape) < .35] = 0
                for k in range(8):
                    self.check_optimum(a, k)
        a = np.array([[1, 1, 0], [0, 1, 1], [1, 0, 1]] * 2)
        self.check_optimum(a, 3)
        np.testing.assert_array_equal(choose(a, 3)[0], choose(a, 3)[0])

    def test_inputs(self):
        self.check_optimum(np.empty((0, 2)), 4)
        self.check_optimum(np.zeros((3, 4)), 5)
        for a in ([], [[]], [[-1]], [[np.nan]], [[np.inf]], [[1j]]):
            with self.assertRaises(ValueError):
                choose(a, 1)
        for k in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                choose([[1]], k)

    @patch("scripts.six_audit_budget.milp")
    def test_reject_uncertified_results(self, solve):
        result = solve.return_value
        result.status = 1
        with self.assertRaises(RuntimeError):
            choose([[2], [3]], 1)
        result.status, result.success = 0, True
        result.x = np.array([0., 1., 4000.])
        result.fun, result.mip_dual_bound = 4000., 4000.
        result.mip_gap = .01
        with self.assertRaises(RuntimeError):
            choose([[2], [3]], 1)
        result.mip_gap = 0
        result.mip_dual_bound = 3999.
        with self.assertRaises(RuntimeError):
            choose([[2], [3]], 1)
