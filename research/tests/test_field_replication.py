"""Synthetic tests only. Never open the 100K archive here."""
import csv
import json
from datetime import date

import numpy as np
import pandas as pd
import pytest

from scripts import field_replication as rep

fm = rep.fm
D = fm.DAY
DATE = date(1997, 11, 1)
T = fm.epoch(DATE)


def test_strict_ingestion():
    lines = [f"1\t{i}\t3\t{T-30*D+i}".encode() for i in range(1, 20)]
    final = f"1\t20\t4\t{fm.epoch(date(1998, 4, 1))}".encode()
    def parse(last):
        return rep.read_events([last, *lines], 20, 1, 20)
    assert parse(final)[-1, 2] == 20
    for invalid in (final.replace(b"\t4\t", b"\t0\t"), final.replace(b"20\t", b"19\t"),
                    final+b"\t", b"1\t20\t3\t0", f"1\t20\t3\t{T}".encode()):
        with pytest.raises(ValueError):
            parse(invalid)
    valid = b"1|t|d||url|1" + b"|0"*17 + b"|1"
    assert rep.read_genres([valid], 1).tolist() == [0, 1+2**18]
    for bad in ([valid, valid], [valid+b"|0"], [valid[:-1]+b"2"], []):
        with pytest.raises(ValueError):
            rep.read_genres(bad, 1)


def test_common_list_logic_boundaries_and_export(monkeypatch, tmp_path, capsys):
    past = ([(T-28*D, u, m) for u in range(1, 21) for m in (3, 4)]
            + [(T-D, u, 5) for u in range(21, 41)]
            + [(T-D, u, m) for u in range(41, 46) for m in (1, 2)])
    future = [(T, 1, 1), (T+14*D-1, 21, 1), (T+14*D, 2, 1),
              (T+28*D-1, 22, 1), (T+28*D, 3, 1)]
    events = fm.first_pairs(np.array(past+future))
    genres = np.array([0, 1, 1, 2, 2, 1])
    before = list(rep.score(fm.first_pairs(np.array(past)), genres, DATE))
    after = list(rep.score(events, genres, DATE))
    assert [r[1][1:] for r in after] == [r[1][1:] for r in fm.score(events, genres, DATE)]
    assert [a[:-1] for _, _, rows in before for a in rows] == [
        a[:-1] for _, _, rows in after for a in rows]
    with pytest.raises(ValueError):
        list(rep.score(events[::-1], genres, DATE))
    monkeypatch.setattr(rep, "read_archive", lambda: (events, genres))
    monkeypatch.setattr(rep, "ORIGINS", (DATE,))
    monkeypatch.setattr(fm, "OUT", tmp_path)
    rep.main()
    assert json.loads(capsys.readouterr().out)["pooled"]["markets"] == len(after)
    with (tmp_path/"ml100k.csv").open() as f:
        rows = list(csv.reader(f))
    with (tmp_path/"ml100k_accounts.csv").open() as f:
        details = list(csv.reader(f))
    assert rows[0] == rep.PANEL and details[0] == rep.DETAIL
    assert ["ml100k", str(DATE), "1", "1", "1", "1", "1"] in rows
    target = [a for a in details[1:] if a[2] == "1"]
    assert len(set(a[4] for a in target)) == len(target) == 40
    assert sorted(int(a[-1]) for a in target if a[-1] != "-1") == [0, 13, 14, 27]
    assert {a[4] for a in target} == {rep.token(u) for u in range(1, 41)}


def test_transfer_controls_and_decisions():
    rows = [("ml100k", "a", 1, 0, 1, 0, 3), ("ml100k", "a", 2, 1, 0, 1, 0),
            ("ml100k", "b", 1, 0, 0, 2, 0), ("ml100k", "b", 2, 0, 2, 0, 1)]
    s = rep.summarize(rows)
    assert s["transfer"] == 5 and s["shuffle_mean"] == -.5
    assert rep.decisions(s)["temporal_advance"]
    fair = rep.fs.evaluate(pd.DataFrame(rows, columns=rep.PANEL))
    for key in ("best", "matched"):
        assert s["ties"]["fair"]["held_vs_"+key] == pytest.approx(fair["gain_vs_"+key])
    assert [s["ties"][t]["late_vs_K"] for t in ("K", "fair", "R")] == [4, 3, 2]
    # One R success. With probability half, support ties and R has a held hit.
    assert [rep.heldout(0, 1, t)[1] for t in (0, .5, 1)] == [0., .25, .5]
    assert not rep.decisions(rep.summarize(rows[:2]+[("ml100k","a",3,0,0,0,10)]))["temporal_advance"]
    with pytest.raises(ValueError):
        rep.decisions(rep.summarize(rows[:1]))
