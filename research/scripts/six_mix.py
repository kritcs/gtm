"""55. Learning whether to use a frozen predictor in two challenge conditions.

Predict J1 likelihood mixing beats a single hindsight probability weight,
J2 beats matched-weight controls, J3 does not certify higher shortlist yield
vs equal mixture, J4 information-directed labels beat uniform on Brier, J5
removing prevalence improves the mixture, J6 mixing beats refitting and J7
the Brier identities agree. Exact gates in results/six_transfer.md. Reused
development outcomes only. No 2024 scores here.
"""
import json
import os
import warnings
import numpy as np
from scipy.special import expit, logit
from sklearn.exceptions import ConvergenceWarning

from scripts.six_batch import actions, contrasts
from scripts.six_conditional import evidence
from scripts.six_queries import queries
from scripts.six_tiny import fit
from scripts.six_transfer import (OUT, read_panel, roster, role, plus, masked_donor,
                                  learn, predict, BUDGETS, SEEDS, blocks, local_score)

METHODS = ("js","uniform","gap","high")
SIG = ("F","exchange")
ARMS = ("joint","conditional")
MAIN = "js.joint"


def odds(p,q,y,conditional=False):
    """Priors are equal. First model p vs reference q, in probability units."""
    if conditional:
        return expit(evidence(logit(q),logit(p),y))
    delta = y*(np.log(p)-np.log(q)) + (1-y)*(np.log1p(-p)-np.log1p(-q))
    return expit(delta.sum(1))


def loss(p,y):
    ok = np.isfinite(y)
    if not ok.any():
        raise ValueError("missing all outcomes")
    return float(np.mean(np.square(p[...,ok]-y[ok])))


def moments(p,q,y):
    ok = np.isfinite(y)
    d = p[ok] - q[ok]
    return np.array([np.square(q[ok]-y[ok]).mean(), (d*(y[ok]-q[ok])).mean(), (d*d).mean()])


def oracle(m):
    """Minimum mean Brier across common constant weights, including endpoints."""
    r,h,d = np.moveaxis(m,-1,0)
    w = np.divide(h,d,out=np.zeros_like(h),where=d>0).clip(0,1)
    return w, r-2*w*h+w*w*d


def episode(sup, test, n, orders, seeds):
    v,t,a = sup
    u,y,z = test
    baseline, ref = z["B"], a["B"]
    m = np.stack([moments(z[k],baseline,y) for k in SIG])
    details = {}
    for method in METHODS:
        separate = []
        for k in SIG:
            idx = orders[method,k][:,:n]
            p,q,target = a[k][idx],ref[idx],t[idx]
            b = logit(q)
            theta = fit(b,logit(p)-b,target,"free")
            h = logit(baseline)
            free = local_score(theta,h,logit(z[k])-h,z[k],"free")
            separate.append(dict(joint=odds(p,q,target),conditional=odds(p,q,target,True),
                                 refit=loss(free,y), positives=float(target.sum(1).mean()),
                                 none=float((target.sum(1)==0).mean())))
        for arm in ARMS:
            weights = np.array([s[arm] for s in separate])
            data = []
            for i,k in enumerate(SIG):
                w = weights[i]
                def blend(v):
                    return baseline + np.asarray(v)[...,None]*(z[k]-baseline)
                pred = blend(w)
                r,h,d = m[i]
                score = loss(pred,y)
                discrepancy = abs(score-np.mean(r-2*w*h+w*w*d))
                if not discrepancy <= 1e-10:
                    raise ValueError("Brier identity")
                q = blend(.5)
                bound = contrasts(y,actions(u,pred),actions(u,q[None]))
                data.append(dict(loss=score,harm_vs_B=score-r,
                                 half=loss(q,y)-score, static=loss(z[k],y)-score,
                                 swapped=loss(blend(weights[1-i]),y)-score,
                                 shared=loss(blend(weights.mean(0)),y)-score,
                                 refit=separate[i]["refit"]-score,
                                 w=float(w.mean()), extreme=float(((w<.1)|(w>.9)).mean()),
                                 none=separate[i]["none"], positives=separate[i]["positives"],
                                 error=discrepancy,**bound))
            details[method+"."+arm] = dict(zip(SIG,data))
    return m,details


def decision(sup,test,seeds=SEEDS):
    v,t,a=sup
    if len(t)<20 or not np.isfinite(t).all() or set(v)&set(test[0]):
        raise ValueError("support")
    b = logit(a["B"])
    orders = {(method,k):queries(v,b,logit(a[k])-b,method,seeds=seeds,k=20,
                                probability=a[k])[0] for method in METHODS for k in SIG}
    out = {}
    for n in BUDGETS:
        m,out[n] = episode(sup,test,n,orders,seeds)
    return dict(m=m.mean(0).tolist(),budget=out)


def summary(cells):
    waves = sorted({d["wave"] for d in cells})
    if len(waves)<3 or any(sorted(d["cat"] for d in cells if d["wave"]==w)!=list(range(6)) for w in waves):
        raise ValueError("need complete waves")
    groups = [[c for c in cells if c["wave"]==w] for w in waves]
    totals = np.array([np.mean([c["m"] for c in group],axis=0) for group in groups])
    optimum, cost = oracle(totals.mean(0))
    W = len(waves)
    starts = np.random.default_rng(5101).integers(W,size=(5000,(W+2)//3))
    ix = ((starts[:,:,None]+np.arange(3))%W).reshape(5000,-1)[:,:W]
    _,boot = oracle(totals[ix].mean(1))
    out = dict(waves=waves,best_w=float(optimum),best=float(cost),methods={})
    for method in METHODS:
        for arm in ARMS:
            key = method+"."+arm
            def means(group,ns,signals,current):
                rows = [c["budget"][n][current][s] for c in group for n in ns for s in signals]
                return {f:float(np.mean([d[f] for d in rows])) for f in rows[0]}
            dates = [means(group,BUDGETS,SIG,key) for group in groups]
            risks = np.array([a["loss"] for a in dates])
            ref = np.array([means(group,BUDGETS,SIG,MAIN)["loss"] for group in groups])
            stats = {f:blocks([d[f] for d in dates]) for f in dates[0]}
            stats["oracle_gain"] = dict(mean=float(cost-risks.mean()),
                q05=float(np.quantile(boot-risks[ix].mean(1),.05)))
            stats["main_gain_over_this"] = blocks(risks-ref)
            separate = {k:means(cells,BUDGETS,[k],key) for k in SIG}
            per_n = {n:means(cells,[n],SIG,key) for n in BUDGETS}
            out["methods"][key] = dict(metrics=stats,signals=separate,by_n=per_n)
    return out


def run(rows,start,end,stem):
    df,_ = roster([r for r in rows if role(r[1])>=2],end,range(6))
    df["role"] = df.u.map(role)
    sources = [masked_donor(rows,c,end) for c in range(6)]
    cells=[]
    w=start
    while w<end:
        for c in range(6):
            part = df.loc[df[f"b{c}"].eq(0)]
            held = part.loc[part.wave.eq(w) & part.role.eq(3)]
            support = part.loc[part.due.eq(plus(w,-4)) & part.role.eq(2) & part.y0.notna()]
            models = learn(sources[c],w,c)[0]
            a = decision(predict(models,support,c),predict(models,held,c))
            cells.append(dict(wave=w,cat=c,**a))
        print(w,flush=True)
        w = plus(w)
    result = dict(summary=summary(cells),cells=cells)
    (OUT/f"{stem}.json").write_text(json.dumps(result,indent=1,allow_nan=False))


if __name__=="__main__":
    os.umask(0o077)
    warnings.simplefilter("error",ConvergenceWarning)
    run(read_panel(202312),201904,202312,"mix_dev")
