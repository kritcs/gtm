"""62. Does specialist advice identify which member reverses?

T1 gain in complete Brier vs B including month omissions. T2 gain vs flat.
T3 and T4 positive hit gains over B and W. T5 nonpositive vs E. Require whole
paired range on predicted side, opposite fails, overlap unresolved. T6 exact
reference agreement. Full gates in results/third_party.md. Aggregate output.
"""
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
import io
import json
import tarfile

from scripts.court_intake import ROOT, NAMES
from scripts import court_ties, court_reference

ARMS = ('B','M','R','E','W','flat')
COLS = 'bry gin ken ocon rehn scal sout stev thom'.split()


def mean(a):
    return sum(a, F()) / len(a)


def inputs():
    raw = (ROOT / 'vectors.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == '36bda1c8970d618b09afb4d19b5c421a409f6f4f1565ad9cee622a6751624805'
    data = (ROOT / 'final.tar.gz').read_bytes()
    assert hashlib.sha256(data).hexdigest() == 'f6227c64177fa9188ceeb4ea703fa46e94a49e691037642270e0c045a88c253a'
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        def read(name):
            return csv.DictReader(archive.extractfile('final/'+name+'.csv').read().decode('latin1').splitlines())
        totals, hits = Counter(), Counter()
        for row in read('training'):
            direction = row['lctdir']
            if direction not in ('conser','liberal') or not 1994 <= int(row['term']) <= 2001:
                continue
            for idx, col in enumerate(COLS):
                code = row[col+'dir']
                if code in ('1','0'):
                    reverse = code == {'conser':'0','liberal':'1'}[direction]
                    for key in (direction, None):
                        totals[key,idx] += 1
                        hits[key,idx] += reverse
        dirs = {}
        for row in read('final5'):
            if row['term']=='2002':
                dirs.setdefault(row['docket'].strip(),[]).append(row['lctdir'])
    for key, case in json.loads(raw).items():
        model,*panels,outcome = case['votes']
        experts = [x for x in panels if x]
        if not (case['date'] and model and len(experts)>=2):
            continue
        labels = dirs.get(case['docket'],[])
        direction = labels[0] if labels in (['conser'],['liberal']) else None
        R = [F(1+hits[direction,i],2+totals[direction,i]) for i in range(9)]
        M = [F(j in model[0]) for j in NAMES]
        E = [F(sum(j in e[0] for e in experts),len(experts)) for j in NAMES]
        y = [int(j in outcome[0]) if outcome else None for j in NAMES]
        yield key, case['date'].split()[0], M, R, E, y, direction is None


def scores(M,R,E):
    def blend(a,b):
        return [(x+y)/2 for x,y in zip(a,b,strict=True)]
    wrong = E.copy()
    order = sorted(range(9),key=lambda i:(M[i],R[i],i))
    while order:
        i = order.pop(0)
        if order and M[i]==M[order[0]]:
            j = order.pop(0)
            wrong[i],wrong[j] = E[j],E[i]
    B = blend(M,R)
    return dict(B=B,M=M,R=R,E=E,C=blend(B,E),W=blend(B,wrong),flat=blend(B,[mean(E)]*9))


def pick(p):
    edge = sorted(p)[-3]
    share = F(3-sum(x>edge for x in p),p.count(edge))
    return [share if x==edge else F(x>edge) for x in p]


def loss(p,y):
    errors = [a-b for a,b in zip(p,y)]
    pooled = mean([v*v for v in errors])
    across = mean(errors)**2
    within = mean([(e-mean(errors))**2 for e in errors])
    assert across+within == pooled
    return pooled,across,within


def contrast(p,x,y,arm):
    delta = [a-b for a,b in zip(x['C'],x[arm])]
    changed = sum(max(d,0) for d in delta)
    gains = sum(max(d,0) for d,v in zip(delta,y) if v==1)
    lost = sum(max(-d,0) for d,v in zip(delta,y) if v==1)
    lo = gains-lost + sum(min(0,d) for d,v in zip(delta,y) if v is None)
    hi = gains-lost + sum(max(0,d) for d,v in zip(delta,y) if v is None)
    assert (lo,hi)==court_ties.bounds(x['C'],x[arm],y)
    pairs = [[(b-a)*(a+b-2*v) for v in ((0,1) if obs is None else (obs,))]
             for a,b,obs in zip(p['C'],p[arm],y)]
    low,high = [mean([fn(row) for row in pairs]) for fn in (min,max)]
    assert (low,high)==court_ties.brier_bounds(p['C'],p[arm],y)
    return dict(changes=changed,gained=gains,lost=lost,lo=lo,hi=hi,brier_lo=low,brier_hi=high)


def run():
    if not __debug__:
        raise RuntimeError("enable assertions for verification")
    check = court_reference.replay()
    allrows = []
    for key,month,M,R,E,y,fallback in inputs():
        p = scores(M,R,E)
        assert p == check.pop(key)
        x = {a:pick(v) for a,v in p.items()}
        for a in p:
            assert x[a] == court_ties.marginals(p[a])
        assert x['flat']==x['B'] and sum(p['flat'])==sum(p['C'])==sum(p['W'])
        c = {a:contrast(p,x,y,a) for a in ARMS}
        known = y[0] is not None
        errors = {a:loss(v,y) for a,v in p.items()} if known else {}
        actual = {a:sum(z*t for z,t in zip(v,y)) for a,v in x.items()} if known else {}
        if known:
            for a in ARMS:
                assert actual['C']-actual[a]==c[a]['lo']==c[a]['hi']
                assert errors[a][0]-errors['C'][0]==c[a]['brier_lo']==c[a]['brier_hi']
        allrows.append((month,c,errors,actual,fallback))
    assert not check and len(allrows)==68
    months = sorted({r[0] for r in allrows})
    seen = [r for r in allrows if r[2]]
    assert len(seen)==61
    out = {}
    for a in (*ARMS,'C'):
        b,across,within = [mean([r[2][a][i] for r in seen]) for i in range(3)]
        out[a] = dict(brier=b,case_mean=across,within=within,hits=sum(r[3][a] for r in seen))
        if a=='C':
            continue
        row = out[a]
        for k in allrows[0][1][a]:
            values = [r[1][a][k] for r in allrows]
            row[k] = mean(values) if k.startswith('brier') else sum(values)
        row['omit_low'] = min(sum(r[1][a]['lo'] for r in allrows if r[0]!=m) for m in months)
        row['omit_gain'] = min(mean([r[2][a][0]-r[2]['C'][0] for r in seen if r[0]!=m]) for m in months)
    def decision(a,positive):
        if out[a]['lo']<=0<out[a]['hi']:
            return 'unresolved'
        return 'hold' if (out[a]['lo']>0)==positive else 'fail'
    t1 = out['B']['brier']>out['C']['brier'] and out['B']['omit_gain']>0
    t2 = out['flat']['brier']>out['C']['brier']
    verdict = [t1,t2,decision('B',True),decision('W',True),decision('E',False),True]
    gate = t1 and t2 and all(min(out[a]['lo'],out[a]['omit_low'])>0 for a in ARMS)
    return dict(scores=out,verdict=verdict,gate=gate,months=len(months),fallback=sum(r[-1] for r in allrows))


if __name__ == '__main__':
    print(json.dumps(run(),indent=1,default=float))
