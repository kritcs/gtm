"""65. Test the single locked 90-day panel conditional on passing 64b.

R1 Brier over B through source deletion. R2 positive rank component.
R3/4 hit gains vs B and W. R5 no Brier gain vs H. R6/7 Brier gains vs BP
and S. Require whole range above 1e-9 for a gain, at most 1e-9 for R5,
opposite fails, otherwise unresolved. R8 all audits match to 1e-9.
"""
from collections import defaultdict
from itertools import product
import json
from math import fsum
from statistics import mean

from scripts.panel_original import assemble
from scripts.panel_rank import compare
from scripts.panel_audit import check

EPS=1e-9
FIELDS=('hits','total','assignment','distribution')


def group(rows):
    # Input is sorted by (source, string ID).
    b,h,p,a,n,y=([r[k] for r in rows] for k in ('B','H','P','A','N','y'))
    def blend(z):
        return [(v+w)/2 for v,w in zip(b,z,strict=True)]
    order=sorted(range(len(b)),key=b.__getitem__)
    swap=h.copy()
    for i,j in zip(order[::2],order[1::2],strict=True):
        swap[i],swap[j]=h[j],h[i]
    c=blend(h)
    controls=dict(B=b,H=h,N=n,BP=blend(p),W=blend(swap),S=blend([mean(b)]*len(b)))
    reports={}
    for arm,ref in [*controls.items(),('BA_vs_B',b)]:
        candidate=blend(a) if arm=='BA_vs_B' else c
        out=compare(ref,candidate,y,5)
        stats=defaultdict(list)
        for yy in product(*[(0,1) if t is None else (t,) for t in y]):
            v=check(ref,candidate,yy,5)
            stats['hits'].append(v['blend']-v['baseline'])
            stats['assignment'].append(v['assignment'])
            improvement=mean([(z-t)**2-(w-t)**2 for z,w,t in zip(ref,candidate,yy)])
            stats['total'].append(improvement)
            stats['distribution'].append(improvement-v['assignment'])
        for k,values in stats.items():
            if max(abs(x-z) for x,z in zip(out[k],(min(values),max(values))))>EPS:
                raise ValueError("audit failed for "+arm+" "+k)
        reports[arm]=out
    return reports


def aggregate(sources):
    result={}
    for arm in sources[0]:
        cells=[s[arm] for s in sources]
        result[arm]={k:fsum(c[k] for c in cells) for k in ('slots','gained','lost','changes','missing')}
        for field in FIELDS:
            reducer=fsum if field=='hits' else mean
            result[arm][field]=[reducer(c[field][i] for c in cells) for i in (0,1)]
    return result


def run():
    rows,_=assemble()
    by=defaultdict(list)
    for r in rows:
        by[r['source']].append(r)
    cells={s:group(g) for s,g in by.items()}
    pooled=aggregate(list(cells.values()))
    omit={s:aggregate([v for k,v in cells.items() if k!=s]) for s in cells}
    def decide(key,field='total',positive=True,robust=False):
        cases=[pooled]+(list(omit.values()) if robust else [])
        lo,hi=(min(r[key][field][j] for r in cases) for j in (0,1))
        if lo<=EPS<hi:
            return 'unresolved'
        return 'hold' if (lo>EPS)==positive else 'fail'
    decisions=[decide('B',robust=True),decide('B','assignment'),decide('B','hits'),decide('W','hits'),
               decide('H',positive=False),decide('BP'),decide('S'),'hold']
    robust={k:decide(k,'hits',robust=True) for k in ['B','W','H','BP','N']}
    passes=(all(d=='hold' for i,d in enumerate(decisions) if i!=4)
            and all(v=='hold' for v in robust.values()) and decide('BA_vs_B','hits')=='hold')
    return dict(decisions=decisions,gate=passes,robust=robust,pooled=pooled,cells=cells,omit=omit)


if __name__=='__main__':
    print(json.dumps(run(),indent=2,allow_nan=False))
