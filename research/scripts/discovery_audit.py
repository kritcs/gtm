"""Registration 18. At 20 draws, SD ratio <.5 for both, revelation below
.1/.2 respectively, |net| > 2 SD only for aware. Reused results, no new fits.
"""
import csv
import math
from pathlib import Path


def moment(N, a, b, cap):
    """Design variance of HT total, revelation probability, cost."""
    assert 0 <= a+b <= N and min(a,b) >= 0 and cap > 0
    n = min(cap, N)
    var = 0 if n == N else (N-n)*(N*(a+b)-(a-b)**2)/(n*(N-1))
    return var, 1-math.comb(N-a-b, n)/math.comb(N, n), n


def report(rows, key):
    pairs = [tuple(int(r[key+'_'+f]) for f in ['entrants','in','lost']) for r in rows]
    assert all(0 <= max(a,b) <= m <= 100 for m,a,b in pairs)
    assert all(int(r[key])-int(r[key+'_start'])==a-b for r,(_,a,b) in zip(rows,pairs))
    net = sum(a-b for m,a,b in pairs)
    print(key, 'net', net, 'non-tied',sum(a!=b for m,a,b in pairs),
          'no signal in census',sum(a+b==0 for m,a,b in pairs))
    for cap in [5,20]:
        sd = {}
        for subset in [False,True]:
            design = [moment(2*m if subset else 100+m,a,b,cap) for m,a,b in pairs]
            v,p,c = map(sum,zip(*design))
            sd[subset] = math.sqrt(v)
            print(cap,'diff' if subset else 'union', 'sd',sd[subset],
                  'reveal',p/len(rows),'labels',c)
    return sd[True] < .5*sd[False], p/len(rows)<(.1 if key=='aug' else .2), abs(net)>2*sd[True]


if __name__=='__main__':
    with Path('runs/sprint/d17/comparison.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==len({r['product'] for r in rows})==728
    x,y = [report(rows,k) for k in ['aug','aware']]
    print('E1',x[0] and y[0],'E2',x[1] and y[1],'E3',not x[2] and y[2])
