"""Synthetic checks against explicit Bernoulli outcome enumeration."""
from itertools import product

import numpy as np
import pytest
from scipy.special import expit

from scripts.six_conditional import evidence


def test_all_patterns():
    n = 8
    y = np.array(list(product([0, 1], repeat=n)))
    b, f = np.random.default_rng(42).normal(size=(2, n))
    counts = y.sum(axis=1)

    def conditional(z):
        mass = np.where(y, expit(z), expit(-z)).prod(axis=1)
        return mass / np.bincount(counts, weights=mass)[counts]

    expected = np.log(conditional(f) / conditional(b))
    actual = evidence(np.broadcast_to(b, y.shape), np.broadcast_to(f, y.shape), y)
    np.testing.assert_allclose(actual, expected, atol=1e-12)
    np.testing.assert_array_equal(actual[[0, -1]], [0., 0.])


def test_row_specific_intercepts():
    rng = np.random.default_rng(75)
    b, f = rng.normal(size=(2, 30, 20))
    y = rng.integers(2, size=b.shape)
    shifts = rng.uniform(-1000, 1000, size=(2, len(b), 1))
    np.testing.assert_allclose(evidence(b + shifts[0], f + shifts[1], y),
                               evidence(b, f, y), atol=1e-12)
    np.testing.assert_array_equal(evidence(b, b, y), np.zeros(len(b)))


def test_extreme_logits_and_degenerate_rosters():
    b = np.array([[1000., -1000.]] * 3)
    y = np.array([[False, True], [True, True], [False, False]])
    np.testing.assert_array_equal(evidence(b, -b, y), [2000., 0., 0.])
    empty = np.empty((3, 0))
    np.testing.assert_array_equal(evidence(empty, empty, empty), np.zeros(3))


def test_invalid_inputs():
    with pytest.raises(ValueError):
        evidence([[0]], [[0]], [[0.5]])
    with pytest.raises(ValueError):
        evidence([[0]], [[np.inf]], [[1]])
    with pytest.raises(ValueError):
        evidence([[0]], [[0]], [1])
