"""Synthetic launches only, no archive or external data."""
import io
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import audience_auto as aa
from audience_packet import read_features


class Constant:
    def predict_proba(self, a):
        return np.full((len(a), 2), .5)


def fixture():
    x = pd.DataFrame(0., index=range(280), columns=aa.FEATURES)
    x["j"] = np.repeat([2, 3], 140)
    x["u"] = np.tile(np.arange(140)[::-1], 2)
    x["extension"] = x.u.ge(120)
    x["qty"], x["last_day"] = 3, -5
    rows, f, gaps = aa.plans(x, [Constant()]*3)
    y = x.u.isin([81, 100, 103]).to_numpy()
    jan = aa.counts(rows, y, "2020-01-01")
    return x, rows, f, gaps, jan


def test_ranks_and_pairs():
    x, rows, _, _, jan = fixture()
    for _, source, base, _, alt in rows:
        assert x.u.iloc[base].tolist() == list(range(100))
        start = 100 if source == "nearby" else 120
        assert x.u.iloc[alt].tolist() == list(range(start, start+20))
    assert jan.W.tolist() == [2, 0]*2 and jan.L.tolist() == [1, 1]*2
    saved = jan[aa.KEY+aa.COUNTS].iloc[::-1].copy()
    aa.verify(jan, saved)
    saved.loc[0, "W"] += 1
    with pytest.raises(AssertionError):
        aa.verify(jan, saved)
    with pytest.raises(ValueError):
        aa.verify(jan, pd.concat([saved, saved]))


def test_frozen_choices_and_cards():
    _, rows, f, gaps, jan = fixture()
    specs = pd.DataFrame(dict(typ=1, dep=4, buyers=6), index=[2, 3])
    models = aa.fit_selectors(f, jan)
    previous = aa.last_choice(jan)
    choices, cards = aa.freeze("2020-02-01", rows, f, gaps, specs, models, previous)
    assert choices.previous.tolist() == choices.learned.tolist() == [True, False]*2
    assert not choices.summed.any()
    for s in aa.SOURCES:
        assert len(read_features(io.StringIO(cards[s].to_csv(index=False)))) == 2
    jan["offer"] = 0
    assert not any(aa.last_choice(jan).values())
    assert choices.previous.sum() == 2


def test_random_and_strongest():
    g = pd.DataFrame(dict(date=["a", "a", "b"], incumbent=[1, 2, 0], old=[0, 2, 0],
                          offer=[3, 0, 1], learned=[True, False, False],
                          previous=[False, False, True], keep=False, replace=True, summed=False))
    r = aa.summary(g)
    assert r["learned_random"] == 3.5 and r["previous_random"] == 4
    assert r["fixed"] == 5 and r["best"] == 6 and r["oracle"] == 7
    assert r["net_70_70"] == -.8 and r["net_100_50"] == 0
    assert not any(r[k] for k in ("B1", "B2", "B3"))
