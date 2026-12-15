"""Synthetic checks for the blind trial-start verification plan."""
import csv
import hashlib
import itertools
import json
import subprocess
import sys
from unittest.mock import patch

import pytest

from scripts import belief_pilot as pilot
from scripts import belief_trace as trace


@pytest.fixture
def study(tmp_path):
    directory = tmp_path / "study"
    pilot.example(directory)
    path = directory / "freeze.json"
    digest = pilot.freeze(directory / "forecasts.csv", path)
    return path, directory / "audit.csv", digest, directory / "followup.csv"


def read(path):
    with path.open(newline="") as stream:
        return list(csv.reader(stream))


def test_every_prefix_minimax():
    priority = {i: 5-i for i in range(5)}
    for masks in itertools.product(range(4), repeat=5):
        base, swapped = ({i for i, mask in enumerate(masks) if mask & bit} for bit in (1, 2))
        order = trace.schedule(base, swapped, priority)
        assert set(order) == base | swapped
        assert len(order) == len(set(order))
        assert set(order[:len(base & swapped)]) == base & swapped

        def loss(chosen):
            widths = len(base.difference(chosen)), len(swapped.difference(chosen))
            return max(widths), sum(widths)

        for n in range(len(order)+1):
            assert loss(order[:n]) == min(map(loss, itertools.combinations(priority, n)))


def test_ties_and_shared_first():
    assert trace.schedule({1, 2, 3}, {3, 4}, {1: 2, 2: 1, 3: 4, 4: 0}) == [3, 2, 4, 1]
    assert trace.schedule({2}, {1}, {1: 0, 2: 0}) == [1, 2]


def test_cli_blind_and_nested(study):
    path, dest, digest, _ = study
    prev = set()
    for n in (0, 1, 2, 3, 20):
        target = dest.with_suffix(f".{n}.csv")
        cmd = [sys.executable, "-m", "scripts.belief_trace", path, target, "--sha256", digest]
        output = subprocess.check_output(cmd + (["--budget", str(n)] if n < 20 else []), text=True)
        assert "A01" not in output
        header, *checks = read(target)
        assert header == ["startup", "account"]
        assert target.stat().st_mode & 0o077 == 0
        current = set(map(tuple, checks))
        assert prev <= current
        prev = current
        assert len(current) == len(checks) == 5 * min(n, 3)
        for startup, stats in json.loads(output)["by_startup"].items():
            assert stats["checks_for_exact"] == 3
            assert stats["width_before"] == {"base": 2, "swapped": 2}
            assert stats["exact_if_verified"] == (n >= 3)
            assert stats["width_if_verified"] == {"base": max(0, 2-n), "swapped": [2, 1, 1, 0][min(n, 3)]}
            if n:
                assert (startup, "A06") in current


def test_followup_and_ignore_values(study):
    path, dest, digest, labels = study
    with patch.object(trace.SystemRandom, "shuffle", autospec=True) as shuffle:
        result = trace.plan(path, dest, digest, labels)
        shuffle.assert_called_once()
    assert read(dest)[1:] == [["S03", "A05"], ["S04", "A06"]]
    scores = pilot.score(path, labels, digest)["by_startup"]
    for stats, score in zip(result["by_startup"].values(), scores, strict=True):
        for arm, data in [("base", score), ("swapped", score["wrong_account"])]:
            low, high = data["extra_hits_bounds"]
            assert stats["width_before"][arm] == high-low
            assert stats["width_if_verified"][arm] == 0
        assert stats["exact_if_verified"]
    header, *rows = read(labels)
    with labels.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        for s, a, event, usage in reversed(rows):
            writer.writerow([s, a, "1", "?"] if event == "0" else
                            [s, a, "0", "NA"] if event == "1" else [s, a, event, usage])
    other = dest.with_suffix(".other")
    assert trace.plan(path, other, digest, labels) == result
    assert sorted(read(other)) == sorted(read(dest))


def test_reject_bad_freeze(study):
    path, dest, digest, _ = study
    with pytest.raises(ValueError, match="digest"):
        trace.plan(path, dest, "0"*64)
    other = path.with_suffix(".bad")
    for change in [
        lambda obj: obj.update(version=True),
        lambda obj: obj.update(rows=[]),
        lambda obj: obj["rows"].pop(),
        lambda obj: obj["rows"][0].update(account="A02"),
        lambda obj: obj["rows"][0].update(startup="invalid"),
        lambda obj: obj["rows"][0].update(priority="2"),
        lambda obj: obj["rows"][0].update(base_pick=1),
        lambda obj: obj["rows"][0].update(blend_pick=False),
        lambda obj: obj["rows"][0].pop("swapped_pick"),
        lambda obj: obj["rows"][0].update(event="0"),
    ]:
        obj = json.loads(path.read_bytes())
        change(obj)
        raw = json.dumps(obj, sort_keys=True).encode()
        other.write_bytes(raw)
        with pytest.raises(ValueError):
            trace.plan(other, dest, hashlib.sha256(raw).hexdigest())
        assert not dest.exists()


def test_reject_bad_followup_and_budget(study):
    path, dest, digest, labels = study
    for budget in (-1, 21, 1.5, True):
        with pytest.raises(ValueError):
            trace.plan(path, dest, digest, budget=budget)
    header, first, *rows = read(labels)
    for tail in [[], [rows[0]], [["S01", "A99", "?", "NA"]], [first[:2]+["?", "0"]],
                 [first[:2]+["1", "NA"]], [first[:2]+["invalid", "NA"]]]:
        with labels.open("w", newline="") as stream:
            csv.writer(stream).writerows([header]+rows+tail)
        with pytest.raises(ValueError):
            trace.plan(path, dest, digest, labels)
        assert not dest.exists()
    dest.write_text("keep")
    with pytest.raises(FileExistsError):
        trace.plan(path, dest, digest)
    assert dest.read_text() == "keep"
