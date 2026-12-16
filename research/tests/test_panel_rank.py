"""No archival data. Deterministic identities on toy rosters."""
from itertools import product
import pytest
from scripts.panel_rank import compare
from scripts.panel_audit import check


@pytest.mark.parametrize('b,c',[
    ([.2,.4,.6,.8],[.49,.49,.89,.9]),
    ([.5]*4,[.1,.8,.4,.5]),
    ([.5,.5,.5,.2],[.2,.1,.5,.8]),
    ([.7,.6,.1,.8],[.7,.6,.1,.8]),
    ([.7,.6,.1,.8],[.9,.8,.1,.2]),
])
def test_assignment(b,c):
    for k in range(1,5):
        for y in product([0,1],repeat=4):
            a=compare(b,c,y,k)
            direct=check(b,c,y,k)
            assert a['assignment'][0]==pytest.approx(direct['assignment'])
            assert a['hits'][0]==pytest.approx(direct['blend']-direct['baseline'])
            assert a['distribution'][0]+a['assignment'][0]==pytest.approx(a['total'][0])


def test_unknown_bounds():
    b,c=[.1,.8,.8,.3],[.9,.4,.8,.2]
    z=compare(b,c,[None,1,None,0],2)
    for field in ['hits','total','distribution','assignment']:
        vals=[compare(b,c,[x,1,y,0],2)[field][0] for x,y in product([0,1],repeat=2)]
        assert z[field]==pytest.approx([min(vals),max(vals)])


def test_no_gain_from_rescaling():
    x=compare([.1,.4,.9],[.3,.4,.6],[0,1,0],2)
    assert x["total"][0]>0
    assert x["assignment"]==[0,0]
    assert x["changes"]==0
