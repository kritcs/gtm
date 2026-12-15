"""Synthetic rows only, including empty outcomes and unresolved origins."""

from datetime import date, timedelta
from fractions import Fraction

import pytest

from scripts import field_fallback as ff


def row(day, product, *counts):
    return ff.Row(date(2000, 1, 1) + timedelta(days=day), product, *counts)


def test_complete_before_origin_and_default():
    rows = [row(0, "a", 0, 0, 0, 2), row(27, "b", 0, 0, 2, 0),
            row(28, "c", 0, 0, 3, 0), row(28, "d", 1, 0, 0, 5),
            row(55, "e", 0, 0, 0, 1)]
    result = ff.analyze(rows[::-1])
    steps = list(result["by_date"].values())
    assert [t["prior_net"] for t in steps] == [0, 0, 2, 0]
    assert [t["fallback"] for t in steps] == ["K", "K", "R", "K"]
    assert steps[2]["history"] == 5 and steps[2]["follow"] == 0
    assert result["pooled"]["vs_history"] == -5
    omitted = result["omit_date"]["2000-01-01"]
    assert omitted["frozen"]["vs_history"] == -5
    assert omitted["replay"]["vs_history"] == 0


def test_distinct_matched_donors_and_tie_cost():
    rows = [row(0, "a", 1, 0, 1, 0), row(0, "b", 0, 1, 0, 4),
            row(0, "c", 1, 0, 0, 1), row(0, "d", 1, 1, 2, 5),
            row(28, "a", 0, 1, 0, 3)]
    result = ff.analyze(rows)
    t = result["pooled"]
    assert t["matched"] == Fraction(1, 2) + 0 + Fraction(1, 2) + 2 + 3
    assert t["singleton"] == 2 and t["mixed_nonzero"] == 3
    assert t["tie_K"] == t["follow"] == 10
    assert t["tie_R"] == 13 and t["tie_coin"] == Fraction(23, 2)
    assert result["repeat_products"] == result["repeat_rows"] == 1
    assert result["first_only"]["follow"] == 7


def test_more_agreements_can_lose_hits():
    rows = [row(0, "a", 0, 1, 0, 1), row(0, "b", 0, 1, 0, 1),
            row(0, "c", 0, 1, 5, 0)]
    result = ff.analyze(rows)
    t = result["pooled"]
    assert t["sign_net"] == 1 and t["transfer"] == t["vs_history"] == -3
    assert result["holds"] == {"F1": True, "F2": True, "F3": True}
    assert not result["advance"]


def test_strict_gate_and_concentration():
    rows = [r for day in (0, 30) for r in
            (row(day, f"a{day}", 1, 0, 1, 0), row(day, f"b{day}", 0, 1, 0, 1))]
    assert ff.analyze(rows)["advance"]
    one = ff.analyze(rows[:2] + [row(30, "empty", 0, 0, 0, 0)])
    assert not any(one["holds"].values()) and not one["advance"]
    zero = ff.analyze([row(0, "empty", 0, 0, 0, 0)])
    assert all(zero["holds"].values()) and not zero["advance"]


@pytest.mark.parametrize("counts", ["20,0,1,0", "0,19,0,2", "-1,0,0,0", "0,0,0,0.5", "0,0,0"])
def test_invalid_csv(tmp_path, counts):
    path = tmp_path / "fake.csv"
    path.write_text(",".join(ff.HEADER) + "\nmovies,2000-01-01,a," + counts + "\n")
    with pytest.raises(ValueError):
        ff.read_panel(path, {"movies"})


def test_duplicates(tmp_path):
    path = tmp_path / "fake.csv"
    line = "movies,2000-01-01,a,2,0,18,20\n"
    path.write_text(",".join(ff.HEADER) + "\n" + line)
    assert ff.read_panel(path, {"movies"})["movies"] == [row(0, "a", 2, 0, 18, 20)]
    path.write_text(path.read_text() + line)
    with pytest.raises(ValueError):
        ff.read_panel(path, {"movies"})
