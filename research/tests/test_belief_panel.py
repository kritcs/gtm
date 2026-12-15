"""Synthetic time-boundary cases."""
import pandas as pd
from scripts.belief_panel import DAY, eligible, matched_capacity


def test_eligibility():
    T = 30*DAY
    b = pd.DataFrame([['x',i,t,s,3.5,2,1] for i,t,s in [
        ('a',T-DAY,0), ('b',T-DAY+1,0), ('c',2,0), ('c',T,1),
        ('d',1,0),('d',T+1,1),('e',1,0),('e',1,0),('f',1,0),
        ('g',-1,0),('g',1,0),('h',0,0),('h',1,0)]],
        columns=['u','i','t','seen','stars','sure','source'])
    r = pd.DataFrame([['x','f',T],['x','a',T+1]],columns=['u','i','t'])
    actual = eligible(b,r,(0,T))
    assert sorted(actual.i) == ['a','d','h']
    assert 'rated_at' not in actual and 'seen_at' not in actual
    assert actual.loc[actual.i.eq('h'),'t'].item()==0
    assert actual.equals(eligible(b[b.t<=T],r[r.t<=T],(0,T)))


def test_matching():
    q = pd.DataFrame(dict(u=['a']*7, i=list('abcdefg'), source=[1]*5+[2]*2,
                         stars=[1,1,1,1,2,2,3], T=[100]*7))
    assert matched_capacity(q,'u')==2
    assert matched_capacity(q,'i')==0


def test_alignment():
    from scripts.belief_panel import anchors,align
    t = pd.Series([pd.Timestamp(s,tz='UTC').timestamp() for s in ['2023-08-06','2023-12-04']])
    u = t + pd.Series([5,6])*3600
    assert align(t).equals(u)
    b = pd.DataFrame(dict(u=['a','b'],i=['x','y'],t=u,seen=[1,0],reported=[3,4]))
    r = pd.DataFrame(dict(u=['a','b'],i=['x','y'],t=t,r=[3,4]))
    assert anchors(b,r)['n']==1
    assert anchors(b,r)['aligned']==1


def test_clock_strings():
    from scripts.belief_panel import clock_seconds
    assert clock_seconds(pd.Series(['1970-01-01 00:00:01'])).item()==1
