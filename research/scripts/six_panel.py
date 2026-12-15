"""50. Intake only. No paired outcome scores, correlations or model fitting.

S1 >=95% same-month core linkage. S2 scheduled proxy (calendar months 2–8)
returns more often at four months than 9–12. S3 >=70% of proxy returns next
wave. S4 >=90% have all seven forecasts in range. S5 independent digest
and counts agree exactly. Stop on malformed data or discrepancies. See
results/six_hours.md for masks, held-out period and conditions.
"""
from collections import Counter
from hashlib import sha256,file_digest
from pathlib import Path
import json
import math
import os

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/six'
OUT=ROOT/'runs/six'
SCE='households.xlsx'
PINS={
    SCE:'28a7db5ab148914c03e5a54883f583ce628ed1ee178f188f29c2c70a0f615ad2',
    'frbny-sce-public-microdata-complete-13-16.xlsx':'4107965060e133a9e2d8c672a97eec2e11e3c2768c649a68a71ee6db966ea05a',
    'frbny-sce-public-microdata-complete-17-19.xlsx':'a88e5a225c9a566dd8cdfdd77abef9ac456eb52d1a120c5ec208184a88c745c9',
    'frbny-sce-public-microdata-20-24.xlsx':'1b57ffb75c2170d767f46a001002db8c40c228fe5691f6dd19e39777ffe469c6',
    'frbny-sce-public-microdata-latest.xlsx':'91ed17a541aea463158a38dee9f3f2a5613a432dd5d5b458962b31224ba05d65'}
BUY=[f'qsp3_{i}' for i in range(1,10)]
EXPECT=[f'qsp4_{i}' for i in range(1,8)]


def month(d):
    if not 201301<=d<=202612 or not 1<=d%100<=12:
        raise ValueError('invalid month')
    return d//100*12+d%100-1


def plus(d,n=4):
    y,m=divmod(month(d)+n,12)
    return y*100+m+1


def num(x,integer=True,mandatory=False):
    if x is None or str(x).strip().lower() in ('','na','null','.'):
        if mandatory:
            raise ValueError('missing key')
        return None
    v=float(x)
    if not math.isfinite(v) or integer and not v.is_integer():
        raise ValueError('nonfinite or nonintegral field')
    return int(v) if integer else v


def records(name):
    from openpyxl import load_workbook
    path=DATA/name
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=PINS[name]:
            raise ValueError('pin mismatch')
    w=load_workbook(path,read_only=True,data_only=False)
    try:
        rows=w['Data'].iter_rows(min_row=2,max_col=21 if name==SCE else 3,values_only=True)
        head=next(rows)
        fields=['date','userid']+(BUY+EXPECT if name==SCE else ['tenure'])
        cols=[head.index(k) for k in fields]
        for row in rows:
            if all(x is None for x in row):
                continue
            data=[row[i] for i in cols]
            d,u=[num(x,mandatory=True) for x in data[:2]]
            month(d)
            if name==SCE:
                if not 201608<=d<=202608:
                    continue
                if d%100 not in (4,8,12):
                    raise ValueError('unexpected wave')
                yield (d,u),([num(v) for v in data[2:11]],[num(v,integer=False) for v in data[11:]])
            else:
                yield (d,u),num(data[2])
    finally:
        w.close()


def indexed(pairs):
    out={}
    for k,x in pairs:
        if k in out:
            raise ValueError('duplicate panel key')
        out[k]=x
    return out


def assemble(core,hh):
    start={}
    for d,u in core:
        start[u]=min(start.get(u,d),d)
    rows=[]
    for d,u in sorted(hh):
        elapsed=1+month(d)-month(start[u]) if start.get(u,999999)<=d else None
        b,p=hh[d,u]
        rows.append([d,u,core.get((d,u)),elapsed,b,p])
    return rows


def canonical(rows):
    return json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode()


def counts(core,hh,rows):
    a={}
    for name,t in [('core',core),('household',hh)]:
        a[name+'_rows']=len(t)
        a[name+'_users']=len(set(u for d,u in t))
        a[name+'_min']=min(d for d,u in t)
        a[name+'_max']=max(d for d,u in t)
    return dict(**a,sha256=sha256(canonical(rows)).hexdigest())


def report(rows,core,hh):
    end=max(d for d,u in hh)
    origins=[r for r in rows if plus(r[0])<=end]
    linked=sum((d,u) in core for d,u,*_ in rows)
    complete=sum(all(a is not None and 0<=a<=100 for a in p) for *_,p in rows)
    def group(lo,hi):
        g=[(d,u) for d,u,t,m,*_ in origins if (d,u) in core and m and lo<=m<=hi]
        return dict(n=len(g),returned=sum((plus(d),u) in hh for d,u in g))
    early,late=group(2,8),group(9,12)
    er=early['returned']/early['n'] if early['n'] else None
    lr=late['returned']/late['n'] if late['n'] else None
    return dict(linked=linked,rows=len(rows),complete=complete,early=early,late=late,
                tenure_matches=sum(t is not None and t==m for d,u,t,m,*_ in rows),
                elapsed=dict(Counter(str(m) for d,u,t,m,*_ in rows)),
                all_waves=sorted({r[0] for r in rows}),
                buying_values=[sorted({b[k] for *_,b,p in rows if b[k] is not None}) for k in range(9)],
                buying_missing=[sum(b[k] is None for *_,b,p in rows) for k in range(9)],
                forecast_missing=[sum(p[k] is None for *_,p in rows) for k in range(7)],
                holds=[linked>=.95*len(rows),er>lr if er is not None and lr is not None else None,
                       er>=.7 if er is not None else None,complete>=.9*len(rows)])


if __name__=='__main__':
    os.umask(0o077)
    core=indexed(pair for name in PINS if name!=SCE for pair in records(name))
    hh=indexed(records(SCE))
    rows=assemble(core,hh)
    check=counts(core,hh,rows)
    (OUT/'intake.json').write_text(json.dumps(check,indent=2))
    (OUT/'households.json').write_bytes(canonical(rows))
    print(json.dumps(report(rows,core,hh),indent=2))
