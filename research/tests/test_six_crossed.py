from itertools import combinations, product

import numpy as np
import pytest

from scripts.six_crossed import crossed


def literal(x, y, baseline):
    """Enumerate every unordered household pair and unordered category pair."""
    residual = y - baseline
    products = []
    for i, j in combinations(range(len(x)), 2):
        for a, b in combinations(range(6), 2):
            def difference(z):
                return (z[i, a] - z[i, b]) - (z[j, a] - z[j, b])
            products.append(difference(x) * difference(residual))
    return np.mean(products)


def panel(n):
    rng = np.random.default_rng(13 + n)
    x = rng.random((n, 6)) - rng.random((n, 6))
    return x, rng.integers(2, size=x.shape).astype(float), rng.random(x.shape)


@pytest.mark.parametrize("n", [2, 3, 11])
def test_all_pairs_and_coefficients(n):
    x, y, baseline = panel(n)
    result = crossed(x, y, baseline)
    assert result.pairs == 15 * n * (n - 1) // 2
    assert result.n == n and result.missing == result.incomplete == 0
    assert result.score == pytest.approx(literal(x, y, baseline), abs=1e-13)
    assert result.score == pytest.approx(result.offset + (result.weights * y).sum())
    for axis in (0, 1):
        np.testing.assert_allclose(result.weights.sum(axis), 0, atol=1e-14)
    if n == 3:
        for index in np.ndindex(y.shape):
            toggle = y.copy()
            toggle[index] = 1 - y[index]
            delta = literal(x, toggle, baseline) - literal(x, y, baseline)
            assert delta == pytest.approx((1 - 2*y[index]) * result.weights[index])


def test_missing_bounds_exact_even_without_complete_rows():
    x, y, baseline = panel(3)
    y[0] = np.nan
    y[1, 3] = y[2, 5] = np.nan
    mask = np.isnan(y)
    result = crossed(x, y, baseline)
    assert result.missing == 8 and result.incomplete == result.n == 3
    assert result.pairs == 45 and result.score is None
    values = []
    for bits in product([0, 1], repeat=8):
        filled = y.copy()
        filled[mask] = bits
        values.append(literal(x, filled, baseline))
    assert (result.lower, result.upper) == pytest.approx((min(values), max(values)))
    assert result.upper - result.lower == pytest.approx(abs(result.weights[mask]).sum())


@pytest.mark.parametrize("incomplete", [False, True])
def test_additive_nuisance(incomplete):
    x, y, baseline = panel(5)
    if incomplete:
        y[0, 3:] = np.nan
        y[2] = np.nan
    additive = np.arange(5)[:, None] - np.arange(6)[None, :]
    original = crossed(x, y, baseline)
    for shifted in [crossed(x + additive, y, baseline),
                    crossed(x, y, baseline - additive)]:
        np.testing.assert_allclose(shifted.weights, original.weights, atol=1e-14)
        assert (shifted.lower, shifted.upper) == pytest.approx(
            (original.lower, original.upper), abs=1e-13)


def test_no_interaction_all_missing():
    x = np.arange(4)[:, None] + np.arange(6)[None, :]
    result = crossed(x, np.full(x.shape, np.nan), x * 0.)
    assert result.score == 0 and result.missing == 24


def test_reject_bad_inputs():
    x, y, baseline = panel(4)
    for bad in (x[:1], x[:, :5], x.ravel(), x * np.nan):
        with pytest.raises(ValueError):
            crossed(bad, y, baseline)
    for bad in (baseline[:1], baseline * np.nan):
        with pytest.raises(ValueError):
            crossed(x, y, bad)
    for bad in (y[:, :5], y + 0.5, np.full_like(y, np.inf)):
        with pytest.raises(ValueError):
            crossed(x, bad, baseline)
