"""Synthetic source isolation tests. SHA residues for users 11, 2, 3, 1 are 0, 1, 2, 3."""
import numpy as np
import pandas as pd
import pytest

from scripts.six_donor import donor


def row(w=201612, u=11, age=2, checked=(7,)):
    return [w, u, 10, age, [int(i in checked) for i in range(9)], [100, 20, 35, 0, 20, 80, 70]]


def test_expansion_and_exact_followup():
    rows = [row(201604), row(checked=(1,)), row(201704, checked=(3,)),
            row(u=2, age=8), row(201708, u=2, checked=(4,)), row(201708, u=5)]
    df = donor(reversed(rows), 2, 201708)
    assert df.columns.tolist() == "wave u due cat own other0 other1 other2 other3 y".split()
    assert df.wave.eq(201612).all() and df.due.eq(201704).all()
    a, b = df[df.u == 11], df[df.u == 2]
    assert a.cat.tolist() == [0, 3, 4, 5] and a.y.tolist() == [0, 1, 0, 0]
    assert a.iloc[1, 4:9].tolist() == [0, .2, .2, .8, 1]
    assert b.cat.tolist() == [0, 1, 3, 4, 5] and b.y.isna().all()
    assert donor(rows, 2, 201703).empty


@pytest.mark.parametrize("target", range(6))
def test_excluded_inputs_cannot_affect_roster_features_or_labels(target):
    rows = [row(), row(201704, checked=((target + 1) % 6,)), row(u=2)]
    expected = donor(rows, target, 201704)
    assert len(expected) == 10 and target not in expected.cat.values
    for r in rows:
        r[4][target] = object()
        r[5][target] = object()
        r[5][6] = object()
    rows[1][5] = None  # follow-up forecasts irrelevant
    for u in (1, 3):
        for w in (201612, 201704):
            rows.append([w, u, None, 2, object(), object()])
    pd.testing.assert_frame_equal(expected, donor(rows, target, 201704))


@pytest.mark.parametrize("checked,valid", [
    ((0,), False), ((), False), ((7, 8), False), ((0, 7), True), ((8,), True), ((6,), True)])
def test_visible_checklist_at_both_dates(checked, valid):
    assert len(donor([row(checked=checked)], 0, 201704)) == (5 if valid else 0)
    df = donor([row(), row(201704, checked=checked)], 0, 201704)
    assert len(df) == 5 and df.y.notna().eq(valid).all()


@pytest.mark.parametrize("age", [None, 1, 9])
def test_invalid_age_consumes_first_appearance(age):
    assert donor([row(age=age), row(201704)], 0, 201708).empty


@pytest.mark.parametrize("bad", [None, np.nan, -1, 101])
def test_all_five_forecasts_required_even_for_purchased_category(bad):
    first = row(checked=(4,))
    first[5][4] = bad
    assert donor([first, row(201704)], 0, 201708).empty


def test_reject_duplicates_and_invalid_targets():
    with pytest.raises(ValueError, match="duplicate"):
        donor([row(), row()], 0, 201704)
    for target in (-1, 6, None):
        with pytest.raises(ValueError, match="target"):
            donor([row()], target, 201704)


def test_followup_only_affects_labels():
    origin = row(201608)
    missing = donor([origin], 5, 201612)
    observed = donor([origin, row(checked=(2,))], 5, 201612)
    assert len(missing) == 5 and missing.y.isna().all()
    assert observed.y.tolist() == [0, 0, 1, 0, 0]
    pd.testing.assert_frame_equal(missing.drop(columns="y"), observed.drop(columns="y"))
    invalid = row()
    invalid[4][1] = None
    pd.testing.assert_frame_equal(missing, donor([origin, invalid], 5, 201612))


def test_other_roles_excluded_even_when_eligible():
    assert donor([row(u=1), row(u=3)], 5, 201704).empty
