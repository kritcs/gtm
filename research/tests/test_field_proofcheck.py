"""Small synthetic fixtures for the split proofs."""
from fractions import Fraction as F
from scripts.field_proofcheck import fixed, independent, moments, witnesses


def test_fixed_support():
    for s in (1, 2):
        fixed((0, 1, 0, 0, 0, 0), s)
        fixed((1, 0, 1, 1, 1, 1), s)


def test_risk_penalty():
    half = F(1, 2)
    assert independent((half,)*6, 2) == (0, 0)
    assert independent(tuple(map(F, (1, 0, 1, 0))), 1) == (0, -2)
    assert independent((F(1), half, F(0), F(0)), 1) == (F(3, 2), 2)


def test_moment_cases():
    for means in ((0,0), (-2,0,2), (1,2), (-1,1)):
        moments(means)


def test_counterexamples():
    witnesses()
