"""Synthetic fixtures only. No MovieLens archive access."""
from itertools import permutations

import numpy as np
import pytest

from scripts import field_movies as fm

DATE = fm.ORIGINS[0]
T = fm.epoch(DATE)
D = fm.DAY
GENRES = np.array([0, 1, 2, 2, 2, 2, 3, 2])


def history():
    return ([(T - 28 * D, u, m) for u in range(1, 21) for m in (2, 3, 4, 5)]
            + [(T - D, u, 6) for u in range(21, 41)]
            + [(T - D, u, 7) for u in range(41, 61)]
            + [(T - D, u, 1) for u in range(61, 66)]
            + [(T - 28 * D - 1, 90, 6)])


def target(rows):
    events = fm.first_pairs(np.array(rows))
    return next(result for result in fm.score(events, GENRES, DATE) if result[1][2] == 1)


def test_freeze_and_count():
    _, empty, before = target(history())
    assert empty[3:] == (0, 0, 0, 0)
    future = [(T, 1, 1), (T + 14 * D - 1, 21, 1), (T + 14 * D, 2, 1),
              (T + 28 * D - 1, 22, 1), (T + 28 * D, 3, 1),
              (T + 18 * D, 1, 1), (T, 61, 1), (T, 99, 1)]
    band, row, after = target((history() + future)[::-1])
    assert band == 5
    assert row == ("movies", DATE.isoformat(), 1, 1, 1, 1, 1)
    assert [a[:-1] for a in before] == [a[:-1] for a in after]
    assert len({a[4] for a in after}) == len(after) == 40
    for side, users in [("K", range(1, 21)), ("R", range(21, 41))]:
        assert {a[4] for a in after if a[3] == side} == {fm.token("user", i) for i in users}
    assert sorted(a[-1] for a in after if a[-1] >= 0) == [0, 13, 14, 27]


def test_eligibility():
    with pytest.raises(ValueError):
        list(fm.choose(np.array([(T, 1, 1)]), GENRES, T))
    for rows in ([r for r in history() if r[1] != 61],
                 [r for r in history() if r[1] < 40 or r[1] > 60],
                 [(T - 29 * D if m == 1 else t, u, m) for t, u, m in history()]):
        assert 1 not in {m for _, m, _, _ in fm.choose(np.array(rows), GENRES, T)}
    for n, band in [(50, 5), (51, 51), (500, 51), (501, 501)]:
        assert target(history() + [(T - 80 * D, u, 1) for u in range(100, 100+n-5)])[0] == band


def test_transfer_by_date():
    rows = [("movies", "a", 1, 0, 1, 0, 3), ("movies", "a", 2, 1, 0, 1, 0),
            ("movies", "a", 3, 0, 0, 2, 0), ("movies", "b", 1, 0, 2, 0, 1)]
    s = fm.summarize(rows)
    assert s["transfer"] == 5
    assert s["shuffle_mean"] == np.mean([x-y+1 for x, y, z in permutations([3, -1, -2])])
    assert s["oracle_gain"] == s["follow_gain"] == s["follow_vs_R"] == 3
    assert s["follow_vs_K"] == 4
    assert s["both_differ"] == 3
    assert fm.summarize([])["markets"] == 0


def test_csv_export(monkeypatch, tmp_path):
    import csv

    events = fm.first_pairs(np.array(history() + [(T + 21 * D, 21, 1)]))
    monkeypatch.setattr(fm, "read_archive", lambda: (events, GENRES))
    monkeypatch.setattr(fm, "OUT", tmp_path)
    monkeypatch.setattr(fm, "ORIGINS", (DATE,))
    fm.main()
    with (tmp_path / "movies.csv").open() as f:
        panel = list(csv.DictReader(f))
    with (tmp_path / "movies_accounts.csv").open() as f:
        accounts = list(csv.DictReader(f))
    assert list(panel[0]) == "source date product K0 R0 K1 R1".split()
    assert list(accounts[0]) == "source date product side account first".split()
    assert len(accounts) == 40 * len(panel)
    assert next(row for row in panel if row["product"] == "1")["R1"] == "1"
    assert [row["first"] for row in accounts if row["first"] != "-1"] == ["21"]
