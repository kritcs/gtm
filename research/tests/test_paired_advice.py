import pytest
from scripts.paired_advice import prepare,lock,digest,score


def fixture():
    rows=[dict(market='x',block='g',target='t',keep='k'+i,offer='o'+i,
               keep_card='blue'+i,offer_card='red'+i) for i in '12']
    labs=[dict(market='x',account=k,y=int(k in ['k2','o1'])) for k in ['k1','k2','o1','o2']]
    return rows,labs


def test_commit_and_control():
    rows,labs=fixture()
    cards,key=prepare(rows,17)
    for c,p in zip(cards,key['pairs']):
        assert set(c)=={'code','target','A','B','pick'}
        c['pick']=p['offer_side'] if p['keep']=='k1' else 'pass'
    seal=lock(key,cards)
    h=digest(seal)
    t=score(seal,h,labs)['totals']
    assert (t['chosen'],t['matched'],t['baseline'],t['wins'],t['losses'])==(2,1,1,1,0)
    for bad in [labs[:-1],labs+[labs[0]],[dict(labs[0],y=None),*labs[1:]]]:
        with pytest.raises(ValueError):
            score(seal,h,bad)
    cards[0]['A']='changed'
    with pytest.raises(ValueError):
        score(seal,h,labs)
    with pytest.raises(ValueError):
        lock(key,cards)


def test_fail_closed():
    rows,_=fixture()
    for r in [rows[:1],rows*2,[dict(row,outcome=1) for row in rows]]:
        with pytest.raises(ValueError):
            prepare(r,2)
    cards,key=prepare(rows,2)
    with pytest.raises(ValueError):
        lock(key,cards)
