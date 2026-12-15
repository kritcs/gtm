"""56. One temporal check. Planned once, after development 51 through 55b.

C1 expect richer Individual to clear richer B AND matched-answer updates on
worst-completion gains even deleting any one wave. C2 expect no certification
vs Simple and equal churn jointly. C3 F should improve Brier over rich B but
not establish list value over Raw. C4 expect zero-label Simple to aid B.
C5 free refit loses Brier to Static in both assignments, C6 the mixture learns
assignment but fails against all constant weights, C7 no robust advantage
of the half step, C8 agreement of replays. See results/six_confirm.md.
"""
import json
import os
import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning

from scripts import six_purchase, six_update, six_wide, six_transfer, six_mix, six_half
from scripts.six_bounds import bounds
from scripts.six_panel import OUT
from scripts.six_purchase import read_panel, select
from scripts.six_update import at_churn, change

START, END = 202312, 202412
DATES = (202312,202404,202408)


def decision(f):
    u,p,q,r,g,s,y = [f[key].to_numpy() for key in ("u","full","base","r","avg","swap","y")]
    old = select(u,q)
    individual = change(u,old,p,r)
    if not np.array_equal(old,change(u,old,q,r)):
        raise ValueError("unchanged purchase score cannot improve rankings here")
    m = int(individual[old==0].sum())
    references = dict(base=old, swap=change(u,old,s,r), simple=change(u,old,p,g),
                      churn=at_churn(u,old,p,m), raw=select(u,f.raw.to_numpy()), full=select(u,p))
    out = {}
    for key,ref in references.items():
        d = bounds(y,individual,ref)
        k = d["capacity"]
        out[key] = dict(known=d["known_net"]/k, lower=d["lower"]/k, upper=d["upper"]/k,
                        changed=d["n_changed"]/(2*k), empty=int(d["n_changed"]==0),
                        gained=d["known_gains"], lost=d["known_losses"],
                        unobserved_in=d["n_unknown_plus"],unobserved_out=d["n_unknown_minus"])
    return out


def gate(s):
    if s["base"]["changed"] < .05 or min(s[k]["upper"] for k in ("base","swap")) <= 0:
        return "fail"
    if min(s[k]["loo"] for k in ("base","swap")) > 0:
        return "hold"
    return "unresolved"


def report(path):
    panel = pd.read_csv(path,float_precision="round_trip")
    data={(int(w),int(c)):decision(f) for (w,c),f in panel.groupby(["wave","cat"])}
    if set(data)!={(w,c) for w in DATES for c in range(6)}:
        raise ValueError("missing cells")
    def aggregate(k,dates):
        rows=[d[k] for (w,c),d in data.items() if w in dates]
        return {m:float(np.mean([r[m] for r in rows]) if m in ("known","lower","upper","changed")
                        else sum(r[m] for r in rows)) for m in rows[0]}
    out = {}
    for k in next(iter(data.values())):
        d = aggregate(k,DATES)
        dates = {w:aggregate(k,[w]) for w in DATES}
        d["loo"] = min(aggregate(k,[i for i in DATES if i!=w])["lower"] for w in DATES)
        out[k]=dict(**d,dates=dates)
    return out


def replay(pred,rev):
    from scripts.six_policy_replay import replay as trial
    from scripts.six_update_check import replay as updates
    from scripts.six_compare import verify
    from scripts.six_compare_update import compare
    from scripts.six_confirm_check import check
    for key,fn in [(pred,trial),(rev,updates)]:
        with (OUT/f"{key}.csv").open(newline="") as f:
            a=fn(f)
        (OUT/f"{key}_check.json").write_text(json.dumps(a,indent=1))
    x=verify(pred,pred+"_check")
    z=compare(rev)
    path=OUT/f"{rev}.csv"
    r=report(path)
    independent=check(path)
    diff=max(abs(independent[k][m]-r[k][m]) for k in ("base","swap")
             for m in ("lower","upper","known","changed","loo"))
    if not diff<=1e-10:
        raise ValueError("primary replay")
    return dict(gate=gate(r),results=r,replay=x,update_check=z,max_error=diff)


def run():
    rows = read_panel(END)
    # Score primary first, no return to development or change of rule.
    six_wide.wide(rows,START,END,"reserved")
    obj=replay("wide_reserved","wide_revision_reserved")
    (OUT/"gate_reserved.json").write_text(json.dumps(obj,indent=1,allow_nan=False))
    print("primary and three replays complete",flush=True)
    six_transfer.run(rows,START,END,"transfer_reserved",corrected=True)
    six_mix.run(rows,START,END,"mix_reserved")
    six_half.run(rows,START,END,"mix_reserved","half_reserved")
    print("finished",flush=True)


if __name__=="__main__":
    os.umask(0o077)
    warnings.simplefilter("error",ConvergenceWarning)
    run()
