import pytest
from scripts.six_panel import assemble,plus,report,num,indexed,month


def test_timing():
    assert plus(202212)==202304 and plus(202304,-4)==202212
    with pytest.raises(ValueError):
        month(202313)
    h={(202212,1):([1]*9,[80]*7),(202304,1):([None]*9,[None]*7),
       (202212,2):([0]*9,[40]*7),(202212,3):([1]*9,[0]*7)}
    c={(202211,1):1,(202212,1):2,(202203,2):1,(202212,2):10,(202301,3):1}
    rows=assemble(c,h)
    assert rows[2][3] is None and rows[3][3]==6 and rows[3][2] is None
    t=report(rows,c,h)
    assert t['early']==dict(n=1,returned=1) and t['late']==dict(n=1,returned=0)
    assert t['holds']==[False,True,True,False]


def test_identity():
    for v in ['','NA','.',None]:
        assert num(v) is None
    assert num('1.0')==1 and num('1.2',False)==1.2
    with pytest.raises(ValueError):
        num('1.5')
    with pytest.raises(ValueError):
        indexed([(1,2),(1,3)])
