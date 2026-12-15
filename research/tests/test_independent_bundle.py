"""Synthetic checks only. No project outcome files are opened."""

from collections import defaultdict
from fractions import Fraction
from itertools import product

import pytest

from scripts.independent_bundle import loss_distribution, parse_rows, reports, summarize


@pytest.mark.parametrize("choices", [
    [(2, 2)], [(1, 4), (3, 5)], [(3, 0), (2, 2)], [(2, 0), (0, 2)],
    [(4, 1), (0, 1), (1, 1), (2, 4), (2, 3)], [(0, 7), (3, 0)],
])
def test_brute_force(choices):
    result = summarize(choices)
    best = max(map(sum, zip(*choices)))
    keep = sum(x[0] for x in choices)
    oracle = sum(map(max, choices))
    gaps = [abs(a - b) for a, b in choices if a != b]
    assert result["perfect_vs_fixed"] == oracle - best
    assert result["unequal"] == len(gaps)
    for p in (6, 7, 8):
        brute = defaultdict(Fraction)
        for answers in product((0, 1), repeat=len(choices)):
            probability = Fraction(1)
            hits = 0
            for pair, index in zip(choices, answers):
                hits += pair[index]
                if pair[0] == pair[1]:
                    probability *= Fraction(1, 2)
                else:
                    probability *= Fraction(p if pair[index] > pair[1-index] else 10-p, 10)
            brute[hits] += probability
        mass, total = loss_distribution(gaps, p)
        assert {oracle - k: Fraction(v, total) for k, v in mass.items()} == brute
        assert result[f"prob_positive_vs_fixed_{p}0"] == sum(
            prob for hits, prob in brute.items() if hits > best)
        if p == 7:
            expected = sum(hits * prob for hits, prob in brute.items())
            assert result["expected70_vs_fixed"] == expected - best
            assert result["expected70_vs_keep"] == expected - keep


def test_date_strata_and_sources():
    first = dict(date="A", product="01", source="x", W="2", L="0",
                 discordant="1", gain_possible="1", old="1", offer="3")
    second = dict(first, date="B", product="02", old="3", offer="1",
                  W="0", L="2", gain_possible="0")
    rows = list(reports(parse_rows([first, second, dict(first, source="y")])))
    assert [(s, d) for s, d, r in rows] == [
        ("x", "ALL"), ("x", "A"), ("x", "B"), ("y", "ALL"), ("y", "A")]
    pooled = rows[0][2]
    assert pooled["signed_switch"] == 0
    assert pooled["expected70_vs_fixed"] == Fraction(4, 5)
    assert pooled["expected70_vs_date_fixed"] == Fraction(-6, 5)
    assert pooled["prob_positive_vs_fixed_70"] == Fraction(49, 100)
    with pytest.raises(ValueError):
        parse_rows([first, first])
    with pytest.raises(ValueError):
        parse_rows([dict(second, discordant="0")])


def test_audience_counts():
    row = dict(date="A", product="toy", old="3", alternative="3",
               entering="1", lost="1", auto="3", auto_switch="0", control="3", matched="1")
    result = next(reports(parse_rows([row])))[2]
    assert result["unequal"] == 0
    for bad in (dict(old="2"), dict(entering="4", lost="4"), dict(lost="-1"), dict(old="3.1")):
        with pytest.raises(ValueError):
            parse_rows([dict(row, **bad)])
