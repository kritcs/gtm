import numpy as np
import pytest
from scripts.early_trust import evaluate
from scripts.early_replay import path, contrasts


@pytest.mark.parametrize("y", [0., .5, 1.])
def test_label_update_path(y):
    h = np.array([.1,.9,.56])
    w = np.array([.9,.3,.2])
    z = np.array([.2,.35,.1])
    row = evaluate(h, .55, y, w, .3, z, 5) | path(.55, h, y, w, z)
    r = contrasts(row)
    anchor = .55 + z*(h-.55)
    move = .55 + w*(h-.55)-anchor
    oracle = np.mean((anchor + r["oracle_fraction"]*move-y)**2)
    assert r["max_gain_vs_blind"] == pytest.approx(row["blind"]-oracle)
    assert oracle <= min(row["blind"], row["local"], row["quarter"])+1e-14
    for alpha in np.linspace(0, 1, 21):
        assert np.mean((anchor+alpha*move-y)**2) >= oracle-1e-14


def test_no_cost_no_movement():
    h, w = np.array([.2,.8]), np.array([.3,.3])
    row = evaluate(h,.5,1.,w,.3,w,2) | path(.5,h,1.,w,w)
    assert contrasts(row)["max_gain_vs_blind"] == 0.


def test_output_preserves_distinct_costs():
    import pandas as pd
    from scripts.early_replay import stats
    h = np.array([.5, .9])
    w = np.array([.2, .2])
    z = np.array([.1, .1])
    row = evaluate(h,.5,1.,w,.3,z,2) | path(.5,h,1.,w,z)
    report = stats(pd.DataFrame([dict(week=i, **row) for i in (6,7)]))
    assert report["cost"] == pytest.approx(0.)
    assert report["path_cost"] == report["C"] > 0.
