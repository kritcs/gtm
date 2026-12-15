"""47. Exploratory follow-up to 45–46, no fresh rows.
At fixed K=4 predict the reserved self-forecast slot adds recorded ratings
vs p (F1), vs platform (F2), and vs uniform last slot (F3), but fewer
than 10 decisions distinguish its hit from p (F4). Strict inequalities.
F5 expect independent scores to agree exactly, 1e-9 for expected totals.
See results/belief_sprint.md. No rescue of registration 42.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]/'runs/field'
METHODS = ('p','a','stars','system')
KEYS = ['T','u']


def evaluate(df,k):
    if df.duplicated(KEYS+['i']).any() or df[KEYS+['i']].isna().any().any():
        raise ValueError('bad keys')
    if not df.y.isin([0,1]).all() or not np.isfinite(df[list(METHODS)]).all().all():
        raise ValueError('bad outcome or score')
    sizes = df.groupby(KEYS).i.transform('size')
    x = df.loc[sizes>=2].copy()
    x['width'] = sizes.clip(upper=k)
    x = x.sort_values(KEYS+['p','i'],ascending=[True,True,False,True])
    x['rank'] = x.groupby(KEYS).cumcount()+1
    x['common_hit'] = (x['rank']<x.width)*x.y
    g = x.groupby(KEYS)
    common = g.common_hit.sum()
    n = g.size()
    slots = int(g.width.first().sum())
    pool = x.loc[x['rank']>=x.width]
    baseline = pool.drop_duplicates(KEYS).set_index(KEYS).sort_index()
    random = pool.groupby(KEYS).y.mean()
    out = dict(decisions=len(n),slots=slots,discretionary=int((n>k).sum()),
               random=dict(hits=float((common+random).sum()),
                           covered=float(np.where(common>0,1,random).sum())))
    last = {}
    for c in METHODS:
        chosen = pool.sort_values([c,'rank'],ascending=[False,True]).drop_duplicates(
            KEYS).set_index(KEYS).sort_index()
        last[c] = chosen.y
        d = chosen.y-baseline.y
        if not chosen.index.equals(common.index):
            raise ValueError("roster mismatch")
        out[c] = dict(hits=int((common+chosen.y).sum()),covered=int((common+chosen.y>0).sum()),
                    changed=int((chosen.i!=baseline.i).sum()),gained=int((d>0).sum()),
                    lost=int((d<0).sum()))
    delta = pd.DataFrame({c:last['stars']-v for c,v in {**last,'random':random}.items()})
    out['by_date'] = {str(pd.to_datetime(t,unit='s').date()):int(d)
                      for t,d in delta.p.groupby(level='T').sum().items()}
    out['worst_deletion'] = {key:{c:float(delta[c].sum()-delta[c].groupby(level=key).sum().max())
                                  for c in delta if c!='stars'} for key in ['u','T']}
    return out


def reconcile(result,audit):
    for k,v in result.items():
        b = audit[str(k)]
        for m in ('decisions','slots'):
            if v[m]!=b[m]:
                raise ValueError((k,m))
        for name in (*METHODS,'random'):
            for key,score in v[name].items():
                if not abs(score-b[name][key])<=(1e-9 if name=='random' else 0):
                    raise ValueError((k,name,key))


if __name__=='__main__':
    df = pd.read_csv(ROOT/'belief_predictions.csv',dtype={'u':'str','i':'str'},keep_default_na=False,
                     float_precision='round_trip')
    out = {k:evaluate(df,k) for k in (1,2,4,8)}
    reconcile(out,json.loads((ROOT/'belief_fixed_audit.json').read_text()))
    if len(df)!=16301 or int(df.y.sum())!=74 or out[1]['decisions']!=1971 or out[1]['p']['hits']!=15:
        raise ValueError('wrong cohort')
    z = out[4]
    wins = [z['stars']['hits']>z[c]['hits'] for c in ('p','system','random')]
    discordance = z['stars']['gained']+z['stars']['lost']
    worth = (all(wins) and discordance>=10 and z['stars']['hits']>z['a']['hits']
             and all(min(v.values())>0 for v in z['worst_deletion'].values()))
    print(json.dumps(dict(widths=out,holds=wins+[discordance<10,True],advance=worth),
                     allow_nan=False,indent=2))
