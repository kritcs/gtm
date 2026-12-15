"""Synthetic support sets only."""

import unittest

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

from scripts.six_tiny import fit


MODES = ("free", "fixed", "off", "recal")


def reference(b, d, y, mode):
    """Single-environment BFGS with explicit parameter constraints."""
    center = np.array([0., 1., 1.]) if mode == "free" else np.array([0., 1.])

    def expand(t):
        if mode == "free":
            return t
        return np.array([t[0], t[1], t[1] if mode == "recal" else float(mode == "fixed")])

    def objective(t):
        a, s, w = expand(t)
        logit = a + s * b + w * d
        error = expit(logit) - y
        grad = [error.sum(), error @ b]
        if mode == "free":
            grad.append(error @ d)
        elif mode == "recal":
            grad[1] += error @ d
        loss = (np.logaddexp(0, logit) - y * logit).sum()
        return loss + 0.5 * np.sum((t - center)**2), np.asarray(grad) + (t - center)

    result = minimize(objective, np.zeros_like(center), jac=True, method="BFGS",
                      options={"gtol": 1e-10})
    np.testing.assert_allclose(result.jac, 0, atol=1e-6)
    return expand(result.x)


class TinyFitTest(unittest.TestCase):
    def test_against_scipy(self):
        rng = np.random.default_rng(58)
        for k in (0, 5, 10, 20):
            b, full = rng.uniform(-4.6, 4.6, (2, 7, k))
            y = rng.integers(2, size=b.shape)
            y[0], y[1] = 0, 1
            full[2], full[3], full[4] = b[2], -b[3], 0
            b[5], full[5], y[5] = 4.6, -4.6, 1
            d = full - b
            for mode in MODES:
                with self.subTest(k=k, mode=mode):
                    actual = fit(b, d, y, mode)
                    expected = [reference(*row, mode) for row in zip(b, d, y)]
                    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-6)
                    np.testing.assert_array_equal(actual[:1], fit(b[:1], d[:1], y[:1], mode))
                    if mode == "recal":
                        np.testing.assert_array_equal(actual[:, 1], actual[:, 2])
                    if mode in ("fixed", "off"):
                        np.testing.assert_array_equal(actual[:, 2], float(mode == "fixed"))

    def test_empty(self):
        for mode in MODES:
            x = np.empty((3, 0))
            np.testing.assert_array_equal(fit(x, x, x, mode), [[0, 1, int(mode != "off")]] * 3)
            x = np.empty((0, 5))
            self.assertEqual(fit(x, x, x, mode).shape, (0, 3))

    def test_invalid(self):
        x = np.zeros((2, 5))
        for args in [(x, x, x, "other"), (x[0], x[0], x[0], "free"),
                     (x, x, x[:1], "fixed"), (x, x + np.inf, x, "off"),
                     (x, x, x + 0.5, "free"), (x, x, x + np.nan, "recal")]:
            with self.assertRaises(ValueError):
                fit(*args)
