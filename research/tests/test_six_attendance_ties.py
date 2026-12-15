"""Synthetic enumeration checks for quota probabilities and attendance pairs."""

from itertools import combinations, permutations, product

import numpy as np
import pytest

from scripts.six_attendance_ties import allocation, exactpair


def test_allocation_against_uniform_permutations():
    for scores in product(range(3), repeat=4):
        rankings = [sorted(order, key=scores.__getitem__, reverse=True)
                    for order in permutations(range(4))]
        for k in range(5):
            expected = np.mean([[i in ranking[:k] for i in range(4)]
                                for ranking in rankings], axis=0)
            weights = allocation(scores, k)
            assert weights.dtype == np.float64
            np.testing.assert_array_equal(weights, expected)


def test_exact_cutoffs():
    assert allocation([], 0).size == 0
    for scores in ([1., np.nextafter(1., 2.)], [2**53, 2**53 + 1]):
        np.testing.assert_array_equal(allocation(scores, np.int64(1)), [0, 1])
        assert exactpair(scores, [0, 1], [28, 28])["score"] == 1


def test_pair_enumeration():
    for p in product(range(3), repeat=4):
        for y in product(range(2), repeat=4):
            for history in ([0, 0, 0, 0], [0, 1, 1, 0], [0, 1, 2, 3]):
                signs = [(p[i] - p[j]) * (y[i] - y[j])
                         for i, j in combinations(range(4), 2)
                         if history[i] == history[j] and y[i] != y[j]]
                wins = sum(v > 0 for v in signs)
                losses = sum(v < 0 for v in signs)
                ties = signs.count(0)
                assert exactpair(p, y, history) == dict(
                    concordant=wins, discordant=losses, tied=ties, total=len(signs),
                    score=(wins + ties / 2) / len(signs) if signs else None)


def test_pair_weighting_and_empty():
    assert exactpair([], [], [])["score"] is None
    assert exactpair([0, 1, 2, 4, 3], [0, 1, 2, 0, 28], [0, 0, 0, 1, 1])["score"] == .75


@pytest.mark.parametrize("k", [-1, 3, 1., True, np.bool_(True)])
def test_invalid_budget(k):
    with pytest.raises(ValueError):
        allocation([1, 1], k)


@pytest.mark.parametrize("bad", [[np.nan], [np.inf], [[1]], ["1"], [1j]])
def test_invalid_vectors(bad):
    with pytest.raises(ValueError):
        allocation(bad, 1)
    with pytest.raises(ValueError):
        exactpair(bad, [0], [0])


@pytest.mark.parametrize("bad", [[-1], [29], [1.5], [], [np.nan]])
def test_invalid_counts_or_lengths(bad):
    with pytest.raises(ValueError):
        exactpair([1], bad, [0])
    with pytest.raises(ValueError):
        exactpair([1], [0], bad)
