"""55b. Why can evidence discriminate yet lose? One fixed half step and stop.

H1 mean directional term positive and smaller than total quadratic cost.
H2 resampling cost explains the deficit. H3 taking half the step improves
Brier vs static half. H4 no certified per-slot advantage. H5 reproduce
primary weights and risks to 1e-10. Frozen gates in results/six_transfer.md.
Development only, no new parameter search.
"""
import json
import os
import warnings
import numpy as np
from scipy.special import expit, logit
from sklearn.exceptions import ConvergenceWarning

from scripts.six_batch import actions, contrasts
from scripts.six_mix import (BUDGETS, SIG, METHODS, SEEDS, OUT, read_panel, role, roster, plus,
                             masked_donor, learn, predict, queries, moments, loss, oracle, blocks)


def components(y,p,q,w):
    """Scores are on the same respondent rows. Seed variability is descriptive."""
    b,h,d = moments(p,q,y)
    u = w-.5
    directional = float(u.mean()*(2*h-d))
    stable = float(d*u.mean()**2)
    variable = float(d*u.var())
    pred = q + (.5 + .5*u[:,None])*(p-q)
    r = loss(pred,y)
    risk = loss(q+w[:,None]*(p-q),y)
    equal = loss((q+p)/2,y)
    if (abs(equal-risk-(directional-stable-variable))>1e-10
            or abs(equal-r-(directional/2-(stable+variable)/4))>1e-10):
        raise ValueError("quadratic check")
    return dict(w=float(w.mean()),risk=r, original=risk, directional=directional, stable=stable,
                variable=variable, gain=equal-r, full_gain=equal-risk, above_F=loss(p,y)-r,
                above_B=loss(q,y)-r, mean_weight_gain=directional-stable), pred


def analyze(sup,test,prev):
    v,t,a=sup
    u,y,z=test
    b, q = a["B"], z["B"]
    if not np.isfinite(t).all() or len(t)<20 or set(v)&set(u):
        raise ValueError("support")
    result=[]
    all_new, all_old = [], []
    for k in SIG:
        p=a[k]
        order=queries(v,logit(b),logit(p)-logit(b),"js",seeds=SEEDS,k=20,probability=p)[0]
        # Independent replay via the probability ratio of the labels actually seen.
        log_ratio = np.log(np.where(t==1,p,1-p) / np.where(t==1,b,1-b))
        values = np.cumsum(log_ratio[order],axis=1)
        for n in BUDGETS:
            w=expit(values[:,n-1])
            info, score=components(y,z[k],q,w)
            corr=prev["budget"][str(n)]["js.joint"][k]
            error=max(abs(corr["loss"]-info["original"]),abs(corr["w"]-info["w"]))
            if not error<=1e-10:
                raise ValueError("55 replay")
            new=actions(u,np.round(score,12))
            old=actions(u,np.round(((q+z[k])/2)[None],12))
            bound=contrasts(y,new,old)
            all_new.append(new)
            all_old.append(np.broadcast_to(old,new.shape))
            result.append(dict(n=n,signal=k,error=error,**info,**bound))
    return result, contrasts(y,np.vstack(all_new),np.vstack(all_old))


def summary(cells):
    waves=sorted({r["wave"] for r in cells})
    groups=[[r for r in cells if r["wave"]==w] for w in waves]
    if len(waves)<3 or any(sorted(r["cat"] for r in g)!=list(range(6)) for g in groups):
        raise ValueError("dates")
    mm = np.array([np.mean([r["m"] for r in g],axis=0) for g in groups])
    wt, best = oracle(mm.mean(0))
    out=dict(best=float(best),weight=float(wt),error=max(x["error"] for r in cells for x in r["results"]))
    out["sharp"]={k:blocks([np.mean([r["sharp"][k] for r in g]) for g in groups])
                  for k in cells[0]["sharp"]}
    for k in (*SIG,"pooled",*BUDGETS):
        grouped=[[x for r in g for x in r["results"] if k in (x["n"],x["signal"],"pooled")] for g in groups]
        def vector(name):
            return np.array([np.mean([x[name] for x in h]) for h in grouped])
        out[k]={name:blocks(vector(name)) for name in grouped[0][0] if name not in ("n","signal","error")}
        if k=="pooled":
            risk = vector("risk")
            length=len(waves)
            starts=np.random.default_rng(5101).integers(length,size=(5000,(length+2)//3))
            take=((starts[:,:,None]+np.arange(3))%length).reshape(5000,-1)[:,:length]
            _, opt = oracle(mm[take].mean(1))
            out[k]["vs_oracle"]=dict(mean=float(best-risk.mean()),q05=float(np.quantile(opt-risk[take].mean(1),.05)))
            deletions=[float(oracle(np.delete(mm,i,axis=0).mean(0))[1]-np.delete(risk,i).mean())
                       for i in range(length)]
            out[k]["vs_oracle"]["loo"]=min(deletions)
    return out


def run(rows,start,end,prior,name):
    old=json.loads((OUT/f"{prior}.json").read_text())
    ref={(d["wave"],d["cat"]):d for d in old["cells"]}
    df,_=roster([r for r in rows if role(r[1])>=2],end,range(6))
    df["role"]=df.u.map(role)
    cells=[]
    for c in range(6):
        donors=masked_donor(rows,c,end)
        part=df.loc[df[f"b{c}"].eq(0)]
        w=start
        while w<end:
            model=learn(donors,w,c)[0]
            support=part.loc[part.due.eq(plus(w,-4))&part.role.eq(2)&part.y0.notna()]
            test=part.loc[part.wave.eq(w)&part.role.eq(3)]
            prev=ref[w,c]
            result,sharp=analyze(predict(model,support,c),predict(model,test,c),prev)
            cells.append(dict(wave=w,cat=c,m=prev["m"],results=result,sharp=sharp))
            w=plus(w)
    if len(ref)!=len(cells):
        raise ValueError("different counts")
    out=dict(cells=cells,summary=summary(cells))
    (OUT/f"{name}.json").write_text(json.dumps(out,indent=1,allow_nan=False))


if __name__=="__main__":
    os.umask(0o077)
    warnings.simplefilter("error",ConvergenceWarning)
    run(read_panel(202312),201904,202312,"mix_dev","half_dev")
