"""Synthetic fixtures only."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import field_cards as fc


def sample():
    rows, names = fc.packet.fiction()
    data = []
    for i, row in enumerate(rows):
        row["date"] = fc.DATES[i//4]
        data.append(fc.display(row, names))
    g = pd.DataFrame(data).assign(source="tower", old=0, offer=1, incumbent=1,
                                  keep=False, replace=True, learned=False,
                                  summed=True, previous=False)
    return g


def test_packet_precision():
    rows, names = fc.packet.fiction()
    r = rows[0]
    r["alt"] = (3.25, .125, .03192, -2.76)
    shown = fc.display(r, names)
    assert shown["A" if shown["alt_a"] else "B"] == [3.2, .1, 3.2, 2.8]
    assert shown["type"] == "Cloud cape"
    page = fc.packet.card(1, r, names)
    assert ("<td>3.2%</td><td>6.7%</td>" in page) == shown["alt_a"]


def test_past_only_and_side_swap():
    g = sample()
    a, b = g.iloc[:4], g.iloc[4:8]
    pred = fc.choose(a, b)
    swapped = fc.choose(a, b.assign(A=b.B, B=b.A, alt_a=~b.alt_a, offer=0, old=20))
    assert pred.leader.eq("replace").all()
    np.testing.assert_allclose(pred.margin_a, -swapped.margin_a)
    np.testing.assert_allclose(pred.prob_alt_a, 1-swapped.prob_alt_a)
    assert pred.card.equals(swapped.card)
    with pytest.raises(ValueError):
        fc.choose(a, b.assign(date="2020-02-28"))
    with pytest.raises(ValueError):
        fc.choose(a, b.assign(product=a["product"].values))
    later = fc.choose(g.iloc[:8], g.iloc[8:])
    result = fc.summary(pd.concat([pred, later]).join(g[["old","offer","incumbent"]]),
                        np.random.default_rng(42))
    assert result["hindsight"] == result["rolling"] == 12


def test_matched_volume_and_singleton():
    g = sample().iloc[:3].assign(type="one", buyers=[5, 10, 11],
                                 card=[True, False, True], offer=[2, 0, 3])
    m = fc.matched(g, np.random.default_rng(99))
    assert m["mixed"] == m["movable"] == 2
    assert m["matched_mean"] == 7 and m["wrong_mean"] == 6
    assert .47 < m["p"] < .53
    assert fc.matched(g.assign(card=True), np.random.default_rng(99))["p"] == 1


def test_synthetic_pipeline(tmp_path, monkeypatch):
    monkeypatch.setattr(fc.packet, "ROOT", tmp_path)
    monkeypatch.setattr(fc.packet, "categories", lambda path: {})
    monkeypatch.setattr(fc, "OUT", tmp_path)
    rows = []
    for j in range(728):
        rows.append([j, 2, 3, 7, fc.DATES[j%3], 4, 1, .25, -3, 5, 1, .2, -4])
    cards = pd.DataFrame(rows, columns=fc.packet.FIELDS)
    tables = []
    for source in fc.REFERENCE:
        cards.to_csv(tmp_path/f"auto_{source}_cards.csv", index=False)
        tables.append(cards[["product","date"]].assign(
            source=source, keep=False, replace=True, previous=True, summed=False,
            learned=True, old=0, offer=(cards.index%13 == 0).astype(int),
            incumbent=(cards.index<361).astype(int), expanded=(cards.index<357).astype(int)))
    launches = pd.concat(tables)
    launches.to_csv(tmp_path/"auto_launches.csv", index=False)
    launches[fc.KEY+fc.RULES].to_csv(tmp_path/"auto_predictions.csv", index=False)
    fc.main()
    report = pd.read_csv(tmp_path/"cards_summary.csv")
    assert report.loc[report.date=="pooled", "n"].tolist() == [485,485]
    launches.iloc[0, launches.columns.get_loc("previous")] = False
    launches.to_csv(tmp_path/"auto_launches.csv", index=False)
    with pytest.raises(ValueError):
        fc.load()
