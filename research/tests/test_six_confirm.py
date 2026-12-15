"""Synthetic only. Verify deletion gate, exact ties and aggregate controls."""
import numpy as np
import pandas as pd
import pytest
from scripts.six_confirm import DATES, report, gate


def test_boundary():
    s=dict(base=dict(changed=.05,loo=.01,upper=.05),swap=dict(loo=.01,upper=.05))
    assert gate(s)=="hold"
    s["swap"]["loo"]=0
    assert gate(s)=="unresolved"
    s["swap"]["upper"]=0
    assert gate(s)=="fail"


def test_integrated(tmp_path):
    from scripts.six_confirm_check import check
    rng=np.random.default_rng(22)
    data=[]
    for i,w in enumerate(DATES):
        for cat in range(6):
            n=18+cat
            data.append(pd.DataFrame(dict(u=np.arange(n)+100*i,wave=w,cat=cat,avg=.8,
                   r=rng.choice([.75,.9],n), y=rng.choice([0,1,np.nan],n),
                   **{k:rng.choice([.05,.1,.9],n) for k in ["full","base","raw","hist","swap","bit"]})))
    path=tmp_path/"toy.csv"
    pd.concat(data).to_csv(path,index=False)
    a,b=report(path),check(path)
    for k in ("base","swap"):
        for j in ("lower","upper","known","changed","loo"):
            assert abs(a[k][j]-b[k][j]) < 1e-10
    data[0].to_csv(path,index=False)
    with pytest.raises(ValueError):
        report(path)
