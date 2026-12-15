"""Synthetic probes for 51. Never read the real panel."""
import csv
import io

import numpy as np
import pytest

from scripts.six_purchase import (roster, policy, evaluate, select, blocks,
                                  PAIRS, POLS, valid, context)
from scripts.six_policy_replay import replay


def row(w, i, m=3, b=None, p=None):
    if p is None:
        p = [(i+j*7) % 101 for j in range(7)]
    if b is None:
        b = [0]*7 + [1, 0]
    return [w, i, 7, m, b, p]


def test_calendar_maturation_and_missing():
    data = [row(201912, 1), row(202004, 1), row(201912, 2), row(202008, 2),
            row(201912, 3, m=9), row(202004, 3), row(201912, 4, p=[None]*7),
            row(202004, 4), row(201912, 5), row(202004, 5, b=[0]*9)]
    df, c = roster(data, 202008)
    assert df.u.tolist() == [1, 2, 5]
    assert df.due.tolist() == [202004]*3
    assert df.y0.isna().tolist() == [False, True, True]
    assert c[201912] == dict(first=5, age_out=1, incomplete=1, observed=1, invalid=1, absent=1)
    assert not valid([1]*9) and valid([0]*6+[1, 0, 0])


def test_no_target_in_context_or_return_in_choices():
    data = [row(201812, i) for i in range(120)] + [row(201912, i+120) for i in range(21)]
    df, _ = roster(data, 202004)
    train, cur = df.iloc[:120].copy(), df.iloc[120:].copy()
    train["y0"] = (train.u % 3 == 0).astype(float)
    a, _ = policy(train, cur, 0, .5)
    other = cur.assign(y0=1, p0=0.)
    assert np.array_equal(context(cur, 0), context(other, 0))
    b, _ = policy(train, cur.assign(y0=1), 0, .5)
    for k in a:
        assert np.array_equal(a[k], b[k])
    with pytest.raises(ValueError):
        policy(train.assign(due=201912), cur, 0, .5)


def test_risk_set_weights_and_independent_replay():
    rng = np.random.default_rng(2)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["wave", "cat", "u", "y", *POLS])
    w.writeheader()
    checks = []
    for c in range(6):
        u = np.arange(15+c*3)
        s = {k: rng.integers(0, 3, len(u))/2 for k in POLS}
        y = rng.choice([0., 1., np.nan], len(u))
        checks.append(evaluate(y, u, s))
        for i in u:
            w.writerow(dict(wave=202012, cat=c, u=i, y=y[i] if np.isfinite(y[i]) else "",
                            **{k:v[i] for k,v in s.items()}))
    buf.seek(0)
    out = replay(buf)
    for key, data in dict(**out["contrasts"], retention=out["retention"]).items():
        for metric, target in data.items():
            assert abs(np.mean([d[key][metric] for d in checks])-target) < 1e-10
    assert select(u, s["full"]).sum() == len(u)//10
    assert len(PAIRS) == 7
    assert abs(blocks([2, 3, 4])["loo"] - 2.5) < 1e-9
