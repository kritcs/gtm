"""Artificial forecasts, no real data."""
import numpy as np
import pandas as pd
import pytest

from scripts.six_attendance import matrix, ridge, estimate, value, binary, DAYS, WEEKS, PCT, PREF


def records(n,wave):
    rng=np.random.default_rng(34)
    return pd.DataFrame(dict(wave=wave,visits=rng.integers(0,29,n),
         type_of_info=rng.choice(["0-none","1-onlygraph"],n),past4=rng.integers(0,29,n),
         visits_100days=rng.integers(0,100,n),avevisits_20wks=rng.uniform(0,7,n),
         **{k:rng.integers(0,8,n) for k in WEEKS},**{k:rng.integers(0,29,n) for k in DAYS}))


def test_design_leave_answer_out():
    a=records(35,"spring")
    for arm in ["0","7"]:
        x=matrix(a,arm)
        z=matrix(a.assign(**{f"days_{arm}":27}),arm)
        for k in ("H","other","past","opposite"):
            assert np.array_equal(x[k],z[k])
        assert not np.array_equal(x["all"],z["all"])
    with pytest.raises(ValueError):
        estimate(records(85,"winter"),a,"0")


def test_inverse_and_marginal_ties():
    rng=np.random.default_rng(58)
    p,err=ridge(rng.normal(size=(40,12)),np.full(40,2.),rng.normal(size=(5,12)))
    assert err<1e-10 and (p==2).all()
    assert abs(value(np.ones(10),np.arange(10))-4.5)<1e-12


def test_threshold_is_a_fixed_score():
    tab=records(121,"spring").assign(treatment="threshold80_12",incentive=np.nan,
                                     **{PCT:37,PREF:1})
    out=binary(tab)
    assert sum(d["n"] for d in out.values())==121
    assert all(d["exact"]["score"]==.5 for d in out.values())


def test_output_format():
    import json
    from scripts.six_attendance import as_json
    assert json.loads(as_json(dict(count=np.int64(7),p=np.float32(.5)))) == dict(count=7,p=.5)
    with pytest.raises(ValueError):
        as_json(dict(bad=np.nan))
