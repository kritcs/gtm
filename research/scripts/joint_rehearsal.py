"""Registration 60 J4. Pinned fictional run only. Hold if all assertions pass.

Require unchanged aggregate scores, a blocked pass with an absent operator,
strict clock and digest checks, and a two-column coded output without ranks.
"""
from hashlib import sha256
import csv
import json
import stat

import pytest

from scripts import belief_fixture, belief_joint, belief_queue


def test_j4(tmp_path):
    p = tmp_path / "fictional"
    belief_fixture.example(p)
    auto = belief_queue.prepare(p/"accounts.csv", p/"contacts.csv", p/"auto.json")
    locked = p/"locked"
    freeze = belief_queue.lock(p/"auto.json", p/"answers.csv", locked, auto)
    path = p/"followup.csv"
    original = path.read_bytes()
    args = dict(digest=freeze["bundle"], automatic_sha256=auto,
                followup_sha256=sha256(original).hexdigest(),
                tracked_through=1_750_000_000, now=1_800_000_000)
    unchanged = belief_queue.score(locked, path, **args)
    private = {}
    assert unchanged == belief_queue.score(locked, path, audit=private, **args)
    assert sorted(s["n_prior"] for s in unchanged["by_startup"].values()) == [0, 1, 5, 10, 20]
    assert "operator" not in private["S05"]
    output = p/"for_reviewer.csv"
    report = belief_joint.plan(locked, path, output, budget=20, **args)
    assert report["finite_list_check"] == unchanged["finite_list_check"] != "hold"
    assert report["excluded"] == ["operator"]
    assert report["joint_margin"] is report["min_for_hold"] is None
    assert report["checks"] == report["checks_for_exact"] > 0
    assert max(report["width_if_verified"].values()) == 0
    assert report["queue_sha256"] == sha256(output.read_bytes()).hexdigest()
    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    with output.open(newline="") as f:
        reader = csv.reader(f)
        assert next(reader) == ["startup", "account"]
        rows = [tuple(row) for row in reader]
    assert len(rows) == report["checks"]
    assert set(rows) == {(s, a) for s, vals in private.items()
                         for arm, (_, keys) in vals.items() if arm != "operator" for a in keys}
    assert all(s not in json.dumps(report) and a not in json.dumps(report) for s, a in rows)
    with pytest.raises(FileExistsError):
        belief_joint.plan(locked, path, output, budget=20, **args)
    invalid = p/"bad.csv"
    for key, value, reason in (("now", 100, "still open"), ("tracked_through", 100, "watermark"),
                               ("digest", "changed", "digest"), ("automatic_sha256", "changed", "digest")):
        with pytest.raises(ValueError, match=reason):
            belief_joint.plan(locked, path, invalid, budget=5, **{**args, key:value})
        assert not invalid.exists()
    path.write_bytes(original + b"\n")
    with pytest.raises(ValueError, match="digest"):
        belief_joint.plan(locked, path, invalid, budget=5, **args)
    assert not invalid.exists()
