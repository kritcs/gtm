"""Synthetic fixtures only."""
from fractions import Fraction
from itertools import combinations_with_replacement, product
import unittest

import numpy as np

from scripts.six_coarse import retention, threshold


class CoarseTest(unittest.TestCase):
    def test_literal_threshold(self):
        for n in range(1, 22):
            for p in combinations_with_replacement([0, .25, 1], n):
                def key(t):
                    rate = Fraction(sum(x >= t for x in p), n)
                    return abs(rate - Fraction(1, 10)), -t

                self.assertEqual(threshold(p[::-1]), min(set(p), key=key))
        # 1/20 and 3/20 are equidistant even though float arithmetic disagrees.
        self.assertEqual(threshold([.4, 1, .4] + [0] * 17), 1)

    def test_common_completions(self):
        full = np.array([1, 0, .5, .5, 0])
        compressed = np.array([1, .5, 0, 0, .5])
        base = np.array([0, .5, 1, .5, 0])
        for ratio in (0, .8, 1):
            for labels in product([0, 1, np.nan], repeat=len(full)):
                y = np.array(labels)
                missing = np.isnan(y)
                values = []
                for bits in product([0, 1], repeat=int(missing.sum())):
                    z = y.copy()
                    z[missing] = bits
                    h = base @ z
                    values.append((compressed @ z - h) - ratio * (full @ z - h))
                result = retention(y, full, compressed, base, ratio)
                expected = dict(
                    known_net=values[0], lower=min(values), upper=max(values),
                    missing_plus_mass=max(values) - values[0],
                    missing_minus_mass=values[0] - min(values),
                )
                self.assertEqual(result.keys(), expected.keys())
                for k, v in expected.items():
                    self.assertAlmostEqual(result[k], v)

    def test_shared_unknowns(self):
        # Same list vs base on both contrasts leaves only 20% of its range.
        result = retention([np.nan, np.nan], [1, 0], [1, 0], [0, 1])
        self.assertAlmostEqual(result["lower"], -.2)
        self.assertAlmostEqual(result["upper"], .2)

    def test_validation(self):
        self.assertRaises(ValueError, threshold, [])
        p = [.5, .5]
        for bad in ([np.nan, 0], [np.inf, 1], [-.1, 1.1], [[1, 0]], ["0", "1"]):
            self.assertRaises(ValueError, threshold, bad)
            for i in range(3):
                policies = [p, p, p]
                policies[i] = bad
                self.assertRaises(ValueError, retention, [0, 1], *policies)
        for y in ([1], [.5, 0], [np.inf, 1]):
            self.assertRaises(ValueError, retention, y, p, p, p)
        for ratio in (np.nan, -1, 1.1, [.8]):
            self.assertRaises(ValueError, retention, [0, 1], p, p, p, ratio)
        for i in range(3):
            policies = [p, p, p]
            policies[i] = [1, 1]
            self.assertRaises(ValueError, retention, [0, 1], *policies)
