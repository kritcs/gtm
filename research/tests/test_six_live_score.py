"""Offline synthetic examples with hand-ordered frozen shortlists."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json

import pytest

from scripts import six_live_score as score

T = 10000


def fixture(t=T, offset=0):
    # First cell contains an uncontested question. Next cell selects 1 of 3.
    rows = [dict(id=offset+i, author="a"*64, t=t-3000+i, score=s, kind=kind,
                 rank=r, band=int(r > 30), at=t-150)
            for i, (s, kind, r) in enumerate([(1, 0, 6), (2, 2, 1), (2, 2, 2),
                                               (3, 2, 5), (1, 1, 31), (5, 2, 40)])]
    order = dict(recent=[5, 4], meta=[0, 4], score=[5, 3], feed=[1, 2], strata=[0, 3])
    actions = {p: [offset+i for i in ids] for p, ids in order.items()}
    freeze = dict(T=t, rows=rows, start=t-260, sealed=t-60, actions=actions, attempted=6,
                  missing=0, errors=0, feed_size=90, rank_size=100, old_streak=0)
    return freeze


def save(root, freeze, ys):
    t = freeze["T"]
    blob = json.dumps(freeze).encode()
    (root / f"{t}.freeze.json").write_bytes(blob)
    if ys is not None:
        reasons = {1: "visible", 0: "none", None: "story"}
        labels = [dict(id=r["id"], y=y, reason=reasons[y]) for r, y in zip(freeze["rows"], ys)]
        doc = dict(T=t, labels=labels[::-1], freeze_sha256=sha256(blob).hexdigest(),
                   start=t+7231, end=t+7683, errors=0)
        (root / f"{t}.outcome.json").write_text(json.dumps(doc))


def test_exact_bounds_and_cancellation(tmp_path):
    f = fixture()
    save(tmp_path, f, [None, 1, None, 1, 0, None])
    result = score.evaluate(tmp_path, [T])
    pool = result["pooled"]
    assert result["cohorts"][T]["audit"]["end_overrun_seconds"] == 3
    assert pool["hits"]["matched"] == [Fraction(2, 3), 2]
    assert pool["hits"]["score"] == [1, 2]
    contrasts = pool["contrasts"]
    assert contrasts["H1"]["bounds"] == [1, 1]  # unknown shared selection cancels
    assert contrasts["H3"]["known_losses"] == 1
    assert contrasts["H4"]["changes"] == Fraction(2, 3)
    assert contrasts["H4"]["bounds"] == [0, Fraction(1, 3)]
    assert [c["verdict"] for c in contrasts.values()] == ["hold", "unresolved", "unresolved", "unresolved"]
    output = json.dumps(result, default=score.rational)
    assert '"1/3"' in output and '"id"' not in output and "a"*64 not in output


def test_sharp_bounds_against_exhaustive_completions(tmp_path):
    # Compute hit differences directly for all completions of all 3^6 masks.
    f = fixture()
    chosen = score.reconstruct(f, T)
    for ys in product((0, 1, None), repeat=6):
        estimates = score.summarize(list(score.decisions(f["rows"], chosen, dict(enumerate(ys)))))
        feasible = []
        for a,b,c,d,e,g in product(*[(0,1) if y is None else (y,) for y in ys]):
            feasible.append((d-e, g+d-a-e, g+d-b-c, d-Fraction(b+c+d, 3)))
        for contrast, values in zip(estimates["contrasts"].values(), zip(*feasible)):
            assert contrast["bounds"] == [min(values), max(values)]
            target = {v > 0 if contrast["rule"] == ">0" else v <= 0 for v in values}
            assert contrast["verdict"] == ("unresolved" if len(target)>1 else "hold" if True in target else "fail")


def test_missing_and_empty(tmp_path):
    save(tmp_path, fixture(), None)
    empty = fixture(T+1800)
    empty.update(rows=[], actions={p: [] for p in empty["actions"]})
    save(tmp_path, empty, [])
    r = score.evaluate(tmp_path, [T, T+1800, T+3600])
    assert r["missing_freezes"] == [T+3600] and r["missing_outcomes"] == [T]
    assert r["pooled"]["unknown"] == 6 and r["pooled"]["slots"] == 2
    assert r["pooled"]["contrasts"]["H1"]["bounds"] == [-1,1]
    assert all(c["verdict"] == "unresolved" for c in r["omit_one"][T]["contrasts"].values())
    assert not r["gate"]["passes"]


def test_gate_and_leave_one(tmp_path):
    for i, t in enumerate(score.TIMES):
        save(tmp_path, fixture(t, i*10), [0,0,0,1,0,1])
    r = score.evaluate(tmp_path)
    assert r["gate"]["passes"]
    assert r["pooled"]["contrasts"]["H2"]["bounds"] == [16,16]
    assert r["omit_one"][score.TIMES[0]]["contrasts"]["H4"]["bounds"] == [Fraction(14,3)]*2
    for i, t in enumerate(score.TIMES[1:], 1):
        save(tmp_path, fixture(t, i*10), [0]*6)
    r = score.evaluate(tmp_path)
    assert r["gate"]["positive_all"] and not r["gate"]["passes"]


@pytest.mark.parametrize("mutate", [
    lambda f: f.update(sealed=T),
    lambda f: f["rows"][0].update(t=T-2100),
    lambda f: f["rows"][1].update(band=1),
    lambda f: f["rows"][1].update(id=0),
    lambda f: f["actions"]["recent"].reverse(),
    lambda f: f["actions"]["strata"].pop(),
    lambda f: f["actions"].update(feed=[True,2]),
])
def test_corrupt_freeze(tmp_path, mutate):
    f = fixture()
    mutate(f)
    save(tmp_path, f, None)
    with pytest.raises(ValueError):
        score.evaluate(tmp_path, [T])


@pytest.mark.parametrize("mutate", [
    lambda o: o.update(start=T+7199),
    lambda o: o.update(start=T+7680),
    lambda o: o.update(freeze_sha256="x"*64),
    lambda o: o["labels"].pop(),
    lambda o: o["labels"][0].update(id=0),
    lambda o: o["labels"][0].update(y=False),
    lambda o: o["labels"][0].update(reason="story"),
])
def test_corrupt_outcome(tmp_path, mutate):
    save(tmp_path, fixture(), [0]*6)
    path = tmp_path / f"{T}.outcome.json"
    o = json.loads(path.read_bytes())
    mutate(o)
    path.write_text(json.dumps(o))
    with pytest.raises(ValueError):
        score.evaluate(tmp_path, [T])
