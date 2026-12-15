"""Synthetic transfer episodes, no external inputs."""
import numpy as np
import pandas as pd
import pytest
from scripts.six_transfer import (role, predict, masked_donor, learn, roster, zero, batch,
                                  check_optimizer, aggregate, inputs)


def examples():
    rng = np.random.default_rng(301)
    rows = []
    for i in range(1400):
        w, v = (201808,201812) if role(i)<2 else (201904,201908) if role(i)==2 else (201912,202004)
        probs = rng.integers(0,100,size=7)
        rows.append([w,i,2,2,[0]*7+[1,0],list(probs)])
        if rng.random() < .9:
            hits = (rng.random(6) < .2+probs[:6]/400).astype(int).tolist()
            rows.append([v,i,6,6,hits+[0, int(not sum(hits)),0],list(probs)])
    return rows


def test_holdout_and_tiny_fit():
    rows = examples()
    df,_ = roster(rows,202004,range(6))
    d=masked_donor(rows,0,202004)
    models,rate,m,h = learn(d,201912,0)
    assert m>=h and h>100 and 0<rate<1
    a = df.loc[(df.wave==201904)&df.y0.notna()]
    b = df.loc[df.wave==201912]
    test = predict(models,b,0)
    support = predict(models,a,0)
    for k,p in test[2].items():
        assert np.array_equal(p,predict(models,b.assign(y0=1),0)[2][k])
    assert check_optimizer(support)<1e-6
    res=zero(test,rate)
    assert res["slots"] == len(b)//10
    for method in ["uncertainty","gap","high","uniform"]:
        got=batch(support,test,"correct",method,seeds=3)
        assert got[20][1][0].shape == (3,len(b))
    with pytest.raises(ValueError):
        learn(d,201812,0)


def test_context_and_aggregation():
    raw = np.array([.2,.3])
    a=np.arange(8).reshape(2,-1)/10
    x,z=inputs(raw,a),inputs(raw[::-1],a[:,::-1])
    assert np.array_equal(x["B"],z["B"])
    cells=[dict(wave=w,cat=c,z={"foo":{"gain":c+w}, "bar":{"gain":w}}) for c in range(6) for w in range(4)]
    assert aggregate(cells,"z",["foo","bar"])["gain"]["mean"]==2.75
    with pytest.raises(ValueError):
        aggregate(cells[:-1],"z",["foo"])


def test_recalibration_does_not_break_ties_and_clips():
    from scipy.special import logit
    from scripts.six_transfer import local_score
    b = logit(np.linspace(.01,.99,10))
    f = np.full(10,.2)
    d = logit(f)-b
    theta = np.array([[0.,1.,1.],[100.,.9,.9],[-200.,.7,.7]])
    p = local_score(theta,b,d,f,"recal")
    assert (p[0] == .2).all() and (p[1] == .99).all() and (p[2] == .01).all()
    q = local_score(theta,b,d,f,"free")
    assert (q[0] == .2).all() and (q[1] == .99).all() and (q[2] == .01).all()
