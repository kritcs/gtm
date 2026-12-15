from scripts import six_live as l


def item(**kw):
    d=dict(id=3,time=6000,type='story',by='demo',descendants=0,score=1,title='Ask HN: test')
    return dict(d,**kw)


def feat(**kw):
    return l.feature(item(**kw),9000,501,b'key',8900)


def test_filter_and_privacy():
    q=feat()
    assert q['kind']==0 and q['band']==4
    assert not {'title','by','text','url'}&q.keys() and 'demo' not in str(q)
    assert feat(time=5100) and not feat(time=6900) and not feat(dead=True)
    assert feat(kids=[1]) is None and not feat(descendants=1)


def test_plan():
    v=[feat(id=i,time=5100+i,score=20-i,title='Ask HN: test' if i==5 else '') for i in range(6)]
    assert l.plan(v)==l.plan(v[::-1])
    a=l.plan(v)
    assert a['score']==[0,1] and a['recent']==[5,4] and a['strata']==[5,0]


class Stub:
    def __init__(self,t=9000,by='someone',missing=False):
        self.t,self.by,self.missing=t,by,missing
    def get(self,url,end):
        if url=='item/3':
            return item(kids=[7],descendants=1)
        if not self.missing:
            return dict(id=7,parent=3,type='comment',by=self.by,time=self.t)


def test_horizon_no_self():
    run=lambda **kw:l.resolve(Stub(**kw),feat(),9000,b'key',20000)
    assert run()['y']==1 and run(t=8999)['y']==0 and run(t=16200)['y']==0
    assert run(by='demo')['y']==0 and run(missing=True)['y'] is None
