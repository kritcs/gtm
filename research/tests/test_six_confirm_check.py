"""Synthetic confirmation rosters with hand-calculated paired bounds."""
import csv

import pytest

from scripts.six_confirm_check import check

DATES = (202312, 202404, 202408)


def roster(n=10):
    return [dict(wave=date, cat=cat, u=i, y=0, base=1-i/n, hist=.1, raw=.1,
                 full=.25, swap=.25, r=1, avg=.1, bit=.1)
            for date in DATES for cat in range(6) for i in range(n)]


def replay(tmp_path, rows):
    path = tmp_path / "synthetic.csv"
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    return check(path)


def test_equal_cells_and_worst_deletion(tmp_path):
    rows = roster()
    # One promotion per active cell. Quotas differ across dates.
    rows[:10] = roster(20)[:20]
    rows[2].update(full=.9, y=1)
    rows[70].update(y=None)
    rows[71].update(full=.9)
    rows[131].update(full=.9, y=None)
    result = replay(tmp_path, rows)
    for name in ("base", "swap"):
        assert result[name] == pytest.approx(dict(
            lower=-.5/18, known=.5/18, upper=1.5/18, changed=2.5/18, loo=-1/12))


def test_shared_unknowns_cancel_and_response_stays_fixed(tmp_path):
    rows = roster(20)
    for row in rows:
        if row["u"] in (0, 1):
            row.update(y=None)
        if row["u"] == 2:
            row.update(full=.95, swap=.95, y=None)
        if row["u"] == 3:
            row.update(full=.8, y=1)
        if row["u"] == 4:
            row.update(swap=.8)
        if row["u"] == 5:
            row.update(swap=1, r=.1, y=1)
    result = replay(tmp_path, rows)
    assert result["base"] == dict(lower=-.5, known=.5, upper=1, changed=1, loo=-.5)
    assert result["swap"] == dict(lower=.5, known=.5, upper=.5, changed=.5, loo=.5)


def test_keep_incumbent_on_ties(tmp_path):
    result = replay(tmp_path, roster())
    assert all(value == 0 for metrics in result.values() for value in metrics.values())


@pytest.mark.parametrize("defect", ["missing", "date", "category", "duplicate"])
def test_reject_invalid_roster(tmp_path, defect):
    rows = roster()
    if defect == "missing":
        del rows[:10]
    elif defect == "duplicate":
        rows.append(rows[0])
    else:
        rows.extend(dict(r, **({"wave": 202412} if defect == "date" else {"cat": 6}))
                    for r in rows[:10])
    with pytest.raises(ValueError):
        replay(tmp_path, rows)
