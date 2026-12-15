"""No survey files. Check account aggregation and missingness-only comparisons."""
import numpy as np
import pandas as pd
import pytest
from scripts.six_width import matrix,schedule


def test_joint_followup():
    z=np.arange(20)
    table=pd.concat([pd.DataFrame(dict(wave=201904,cat=i,u=z,base=z/20,full=(19-z)/20,
        swap=z/20,r=.95,missing=z%2==0)) for i in range(6)],ignore_index=True)
    a,missing,n=matrix(table)
    assert np.allclose(a.sum(0),2) and n==12
    assert a.any(1).sum()==4 and missing.sum()==10
    v=schedule(a[missing],1)
    assert v["needed"]==2 and v["widths"][0]["opt"]==pytest.approx(1.)
    assert v["widths"][5]["opt"]==0
    table.loc[0,"missing"]=False
    with pytest.raises(ValueError):
        matrix(table)


def test_no_change():
    assert schedule(np.zeros((0,2)),2)["widths"][20]["random"]==0
