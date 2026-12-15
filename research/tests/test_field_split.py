from itertools import combinations, product
import numpy as np
import pandas as pd
import pytest
from scripts.field_split import evaluate,exact


def test_enumerate_support():
    for k,r in product(range(5),repeat=2):
        vals=[]
        for l,t in product(combinations(range(4),2),repeat=2):
            x=sum(i<k for i in l)
            y=sum(i<r for i in t)
            a=(y>x)+.5*(y==x)
            gap=r-y-k+x
            vals.append([a,a*gap,gap,max(0,gap)])
        assert np.allclose(np.mean(vals,axis=0),exact(k,r,4,2))


def test_single_and_derangement():
    frame=pd.DataFrame(dict(date=['a']*2,product=[0,1],K0=[1,0],R0=[0,1],K1=0,R1=0))
    a=evaluate(frame)
    assert a['gain_vs_coin']==0 and a['best_hindsight']==.5
    assert a['single_share']==1
    assert a['gain_vs_matched']==.25
    with pytest.raises(ValueError):
        evaluate(frame.iloc[:1])
    with pytest.raises(ValueError):
        evaluate(frame.assign(R1=21))
