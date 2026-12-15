import pandas as pd
import pytest
from scripts.belief_fixed import evaluate,reconcile


def test_displacement_and_duplicate_coverage():
    x = pd.DataFrame(dict(T=[0]*6,u=['a']*3+['b']*2+['c'],i=list('123123'),
                          p=[.9,.5,.1,.3,.3,.1],a=[.1,.3,.5,.5,.2,.1],
                          stars=[2,4,4,3,5,1],system=[1,2,4,3,1,1],y=[1,0,1,0,1,1]))
    t = evaluate(x,2)
    assert t['slots']==4 and t['decisions']==2 and t['discretionary']==1
    assert t['stars']['changed']==0 and t['system']['gained']==1
    assert t['system']['hits']==3 and t['system']['covered']==2
    assert t['random']==dict(hits=2.5,covered=2)
    assert evaluate(x.iloc[::-1],2)==t
    assert evaluate(x,8)['stars']['changed']==0
    reconcile({2:t},{'2':t})
    with pytest.raises(ValueError):
        reconcile({1:evaluate(x,1)},{'1':t})
