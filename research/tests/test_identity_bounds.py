"""Unit tests on hand-constructed matched pairs only."""
from fractions import Fraction

import pytest

from scripts.identity_bounds import score


def roster(firm="S1"):
    return [dict(startup=firm, account=f"A{i}", pair=f"P{i // 2}",
                 arm="reveal" if i % 2 == 0 else "retest",
                 g="0.50", p0="pass", p1="1" if i % 2 == 0 else "pass", event="1")
            for i in range(20)]


def test_signs_and_ties():
    rows = roster()
    result = score(reversed(rows))
    assert result["lower"] == result["upper"] == Fraction(1, 4)
    assert result["p_value"] == Fraction(2, 1024)
    for r in rows:
        r["arm"] = "reveal" if r["arm"] == "retest" else "retest"
    assert score(rows)["lower"] == Fraction(-1, 4)
    for r in rows:
        r["p1"] = "pass"
    assert score(rows)["p_value"] == 1


def test_partial_outcomes_keep_pair_and_never_impute():
    rows = roster()
    rows[0].update(event="?", p0="0.10", p1="pass")
    rows[1].update(event="?", p0="pass", p1=".7")
    result = score(rows)
    # The unknown treatment and control gains range from -.24 to .56
    # and -.24 to .16, respectively. The other nine pairs contribute 2.25.
    assert result["lower"] == Fraction(185, 1000)
    assert result["upper"] == Fraction(305, 1000)
    assert result["by_startup"]["S1"]["missing"] == 2
    assert result["p_value"] is None


def test_single_missing_with_no_change_still_disables_inference():
    rows = roster()
    rows[1]["event"] = "?"
    result = score(rows)
    assert result["lower"] == result["upper"] == Fraction(1, 4)
    assert result["p_value"] is None


def test_multiple_firms_reuse_local_codes_but_no_pooled_test():
    other = roster("S2")
    for row in other:
        row["event"] = "0"
    result = score(roster() + other)
    assert result["by_startup"]["S2"]["lower"] == Fraction(-3, 4)
    assert result["lower"] == result["upper"] == Fraction(-1, 4)
    assert result["p_value"] is None


@pytest.mark.parametrize("field,value", [
    ("p0", ""), ("p1", "1.01"), ("p0", -.1), ("g", "pass"), ("g", "NaN"),
    ("event", "yes"), ("startup", "firm"), ("account", "A1"), ("pair", "P7"),
    ("arm", "retest"), ("arm", "other"), ("extra", "1"),
])
def test_bad_input(field, value):
    rows = roster()
    rows[0][field] = value
    with pytest.raises(ValueError):
        score(rows)


def test_bad_roster():
    rows = roster()
    for bad in ([], rows[:-2], rows[:-1]):
        with pytest.raises(ValueError):
            score(bad)
    del rows[0]["event"]
    with pytest.raises(ValueError):
        score(rows)
