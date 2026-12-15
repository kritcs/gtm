"""Synthetic roster checks only."""
from hashlib import sha256
from itertools import product
import unittest

import numpy as np

from scripts.six_batch import actions, contrasts


class BatchTest(unittest.TestCase):
    def test_order(self):
        rng = np.random.default_rng(17)
        for n in (10, 19, 20, 57):
            u = rng.permutation(n) - 3
            scores = rng.integers(0, 4, (100, n), dtype=np.uint64)
            scores[0] = 1
            scores[1, 3] = np.iinfo(np.uint64).max
            expected = np.zeros_like(scores, dtype=bool)
            for row, s in enumerate(scores):
                ranked = sorted(range(n), key=lambda i: (
                    -int(s[i]), sha256(str(int(u[i])).encode()).hexdigest()))
                expected[row, ranked[:n // 10]] = True
            np.testing.assert_array_equal(actions(u, scores), expected)
            np.testing.assert_array_equal(actions(u[::-1], scores[:, ::-1]), expected[:, ::-1])

    def test_exhaustive(self):
        a = np.array([[1, 1, 0, 0], [1, 0, 1, 0], [0, 0, 1, 1]])
        b = np.array([[0, 0, 1, 1], [1, 1, 0, 0], [1, 0, 0, 1]])
        for new, old in ((a, b), (a[:1], b), (a, b[:1]), (a[:1], b[:1])):
            d = new - old
            for labels in product((0, 1, np.nan), repeat=4):
                y = np.array(labels)
                missing = np.isnan(y)
                totals = []
                for bits in product((0, 1), repeat=int(missing.sum())):
                    filled = y.copy()
                    filled[missing] = bits
                    totals.append(d @ filled / 2)
                totals = np.array(totals)
                expected = dict(
                    known=totals[0].mean(),
                    lower=totals.mean(axis=1).min(), upper=totals.mean(axis=1).max(),
                    changed=np.abs(d.mean(axis=0)).sum() / 4,
                    seed_lower=totals.min(axis=0).mean(), seed_upper=totals.max(axis=0).mean(),
                    seed_changed=np.abs(d).sum(axis=1).mean() / 4)
                got = contrasts(y, new.astype(bool), old.astype(np.uint8))
                self.assertEqual(got.keys(), expected.keys())
                for key in expected:
                    self.assertAlmostEqual(got[key], expected[key])

    def test_invalid_inputs(self):
        u, s = np.arange(10), np.ones((2, 10))
        for ids, scores in ((u, s[0]), (u, s[:0]), (u, s[:, :-1]), (u, s * np.inf),
                            (u, s * np.nan), (u.astype(float), s), (u * 0, s),
                            (u[None], s), (u[:9], s[:, :9])):
            with self.assertRaises(ValueError):
                actions(ids, scores)
        a = np.eye(3)
        y = np.array([0, np.nan, 1])
        for labels, new, old in ((y, a[0], a), (y, a[:0], a), (y, a[:2], a),
                                 (y, a, a[:, :1]), (y[:1], a, a), (y[None], a, a),
                                 (y * 2, a, a), (y, a, a * .5), (y, a, 1 - a),
                                 (y, a, a * np.nan), (y, a * 0, a * 0),
                                 (y, a, np.vstack([a[:2], [1, 1, 0]]))):
            with self.assertRaises(ValueError):
                contrasts(labels, new, old)
