"""Synthetic only. No saved outcomes or registry reads."""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import field_retail as fr


def test_first_active_new_and_dev_only():
    with duckdb.connect() as db:
        db.execute("CREATE TABLE styles(article_id,j) AS SELECT * FROM (VALUES (1,10),(2,10),(3,11))")
        db.execute("CREATE TABLE tx(i,u,d) AS SELECT * FROM (VALUES (1,1,14),(2,1,0),(1,1,0),"
                   "(1,2,13),(1,3,14),(1,4,27),(1,5,28),(1,6,-1),(1,7,1),(1,8,2),(3,2,5))")
        db.execute("CREATE TABLE active AS SELECT range AS u FROM range(1,8)")
        db.execute("CREATE TABLE early AS SELECT 10 AS j, 7 AS u")
        result = fr.first_events(db, pd.DataFrame({"j": [10]}))
    assert result.set_index("u").first_day.to_dict() == {1: 0, 2: 13, 3: 14, 4: 27}


def fixture():
    rows = [(1, "nearby", np.arange(100), np.arange(100), np.arange(100, 120))]
    first = np.full(120, -1)
    first[[0, 80, 100, 101, 119]] = [3, 13, 0, 13, 27]
    a = fr.selections(rows, "a", np.arange(120), first)
    check = fr.auto.counts(rows, first >= 0, "a").assign(
        buyers=8, keep=False, replace=True, learned=False, previous=False, summed=False)
    return a, check


def test_cells_and_replay():
    a, check = fixture()
    cells = fr.aggregate(a)
    assert cells[fr.CELLS].values.tolist() == [[1, 2, 0, 1]]
    assert fr.cross_halves(a).item() == 1
    g = fr.verify(cells, check, check.copy()).assign(cross=1)
    r = fr.report(g)
    assert r["overlap"] == r["agree"] == r["T"] == r["follow"] == r["best"] == 1
    assert r["learned"] == r["keep"] == 0
    for field in ["W", "incumbent", "expanded", "learned"]:
        with pytest.raises(AssertionError):
            fr.verify(cells, check, check.assign(**{field: 9}))
    with pytest.raises(AssertionError):
        fr.verify(cells.assign(K1=1), check, check)
    with pytest.raises(AssertionError):
        fr.aggregate(a.assign(account=1))
    with pytest.raises(AssertionError):
        fr.aggregate(a.iloc[:-1])


def test_controls_match_strata_and_depletion():
    g = pd.DataFrame(dict(date=["a", "a", "b"], buyers=[8, 30, 8], K0=[0, 1, 0],
                          R0=[20, 0, 0], K1=[1, 0, 0], R1=[0, 0, 1]), index=[3, 5, 7])
    r = fr.controls(g, draws=999)
    assert r["matched_mean"] == r["depletion_mean"] == -1
    assert abs(r["date_mean"]) < .15
    assert r["matched_p"] == r["depletion_p"] == r["date_p"] == 1
    assert r == fr.controls(g, draws=999)


def test_zero_overlap_and_ties():
    _, check = fixture()
    g = check.assign(K0=0, R0=0, K1=0, R1=1, cross=0, learned=True)
    r = fr.report(g)
    assert r["follow"] == r["learned"] == 1
    assert r["overlap"] == r["T"] == 0
    assert fr.controls(g, draws=9)["matched_p"] == 1
