"""Synthetic tests for outcome-blind transfer support selection."""

from hashlib import sha256
import unittest

import numpy as np
from scipy.special import expit

from scripts.six_queries import _gain, queries


METHODS = ("uniform", "uncertainty", "high", "gap")


class QueriesTest(unittest.TestCase):
    def test_nested_and_order_invariant(self):
        rng = np.random.default_rng(17)
        u = rng.permutation(27) + 101
        b, d = rng.normal(size=(2, len(u)))
        r = rng.permutation(len(u))
        for method in METHODS:
            idx, prob = queries(u, b, d, method)
            self.assertEqual(idx.shape, (100, 20))
            self.assertTrue(all(len(set(row)) == 20 for row in idx))
            for k in (0, 5, 10, 20):
                j, q = queries(u[r], b[r], d[r], method, 8, k)
                np.testing.assert_array_equal(r[j], idx[:8, :k])
                np.testing.assert_array_equal(q, prob[:8, :k])

    def test_gain_is_variance_reduction(self):
        rng = np.random.default_rng(88)
        x = np.column_stack((np.ones(11), rng.normal(size=(11, 2))))
        p = expit(x[:, 1:].sum(axis=1))
        v = p * (1 - p)
        a = np.eye(3)
        for i in range(6):
            inv = np.linalg.inv(a)
            direct = [inv[2, 2] - np.linalg.inv(a + w * np.outer(y, y))[2, 2]
                      for y, w in zip(x, v)]
            np.testing.assert_allclose(_gain(inv[None], x, v)[0], direct, atol=1e-14)
            a += v[i] * np.outer(x[i], x[i])

    def test_scalar_replay_and_probabilities(self):
        u = np.array([57, 80, 33, 142, 82, 9, 1])
        b = np.array([0., 0., -2., .1, .9, -.7, -1.])
        d = np.array([1., 1., 0., -.1, -.2, .4, -2.])
        x = np.column_stack((np.ones(len(u)), b, d))
        p = expit(b + d)
        v = p * (1 - p)
        for method in METHODS:
            idx, prob = queries(u, b, d, method, 24, len(u))
            for seed, (choices, probs) in enumerate(zip(idx, prob), 1):
                left = set(range(len(u)))
                a = np.eye(3)

                def digest(tag, value):
                    return sha256(f"{tag}:{seed}:{value}".encode()).digest()

                for t, (j, q) in enumerate(zip(choices, probs), 1):
                    draw = min(left, key=lambda i: digest("draw", u[i]))
                    if method == "uniform":
                        self.assertEqual(j, draw)
                        self.assertEqual(q, 1 / len(left))
                    else:
                        if method == "uncertainty":
                            score = [-np.linalg.inv(a + w * np.outer(y, y))[2, 2]
                                     for y, w in zip(x, v)]
                        else:
                            score = abs(d) if method == "gap" else p
                        best = min(left, key=lambda i: (-score[i], digest("tie", u[i])))
                        self.assertEqual(j, draw if digest("explore", t)[0] < 64 else best)
                        self.assertEqual(q, .25 / len(left) + .75 * (j == best))
                    left.remove(j)
                    a += v[j] * np.outer(x[j], x[j])

    def test_affine_gap_ambiguity_survives_selection(self):
        b = np.linspace(-2, 2, 24)
        c, h = .35, -.6
        d = c + h * b
        delta = 2.
        for method in METHODS:
            idx, _ = queries(np.arange(len(b)), b, d, method)
            original = b + d
            shifted = -c * delta + (1 - h * delta) * b + (1 + delta) * d
            np.testing.assert_allclose(original[idx], shifted[idx], atol=1e-14)

    def test_invalid_inputs(self):
        for args in (([1, 1], [0, 0], [0, 1], "high"),
                     ([1.5], [0], [1], "gap"),
                     ([7], [0], [np.nan], "uncertainty"),
                     ([7], [], [1], "uniform"),
                     ([7], [0], [1], "other")):
            with self.assertRaises(ValueError):
                queries(*args, k=1)
        with self.assertRaises(ValueError):
            queries([1], [0], [0], "uniform", k=2)
