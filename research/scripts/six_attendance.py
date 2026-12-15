"""58. Spring attendance, trained only on completed fall cohorts.

A1 expect matched answer to improve on history (MSE). A2 expect no clean
advantage over all other answers. A3 expect no robust increase in shortlisted
visits. A4 expect threshold forecast to order some tied histories, A5 expect
it to lose Brier to a persistence forecast. A6 algebra and data audit.
See results/six_attendance.md for hold rules. No causal inference on effects.
"""
import json
import os

import numpy as np
from scipy.stats import betabinom
from sklearn.ensemble import ExtraTreesRegressor

from scripts.six_attendance_ties import allocation, exactpair
from scripts.six_gym import (read, eligible, check, group, valid, histories,
                              WEEKS, DAYS, PCT, PREF, OUT)

LABELS = ("H","one","other","all","raw","past","opposite")
PAIRS = (("one","H"),("one","past"),("one","opposite"),("all","other"),
         ("all","H"),("all","one"),("all","raw"),("raw","past"))


def matrix(d, arm):
    past=d.past4.to_numpy(float)
    prior=d[WEEKS].to_numpy(float)
    hist=np.c_[prior, past, d.visits_100days, d.avevisits_20wks, np.sqrt(past),
               past==0, np.std(prior,axis=1), prior[:,:4].sum(1)-prior[:,4:].sum(1),
               d.type_of_info.to_numpy()!="0-none"]
    own=d["days_"+arm].to_numpy(float)
    alt=d["days_"+("0" if arm=="7" else "7")].to_numpy(float)
    others=d[[j for j in DAYS if j!="days_"+arm]].to_numpy(float)
    interpolate = ((5*d.days_5.to_numpy()+2*d.days_12.to_numpy())/7
                   if arm=="7" else d.days_1.to_numpy(float))
    return dict(H=hist, one=np.c_[hist,own-past], opposite=np.c_[hist,alt-past],
                other=np.c_[hist,others-past[:,None],interpolate-past],
                all=np.c_[hist,others-past[:,None],interpolate-past,own-interpolate],
                raw=own,past=past)


def ridge(x,y,z):
    """Predict a change from previous four weeks. Verify primal by dual solve."""
    mean=x.mean(axis=0)
    scale=x.std(axis=0)
    scale[scale<1e-12]=1.
    a=(x-mean)/scale
    b=(z-mean)/scale
    residual=y-y.mean()
    w=np.linalg.solve(a.T@a+20*np.eye(a.shape[1]),a.T@residual)
    u=np.linalg.solve(a@a.T+20*np.eye(a.shape[0]),residual)
    p=b@w+y.mean()
    err=float(np.max(np.abs(p-(b@a.T@u+y.mean()))))
    if not err<=1e-9:
        raise ValueError("ridge replay")
    return p,err


def estimate(train,test,arm):
    if (set(train.wave)!={"fall"} or set(test.wave)!={"spring"}
            or len(train)<75 or len(test)<30):
        raise ValueError("clock or coverage")
    for d in [train,test]:
        if (not histories(d).all() or not valid(d[DAYS],28,False).all().all()
                or not valid(d.visits,28).all()):
            raise ValueError("inputs")
    x,z=matrix(train,arm),matrix(test,arm)
    target=train.visits.to_numpy(float)-x["past"]
    scores={k:z[k] for k in ("raw","past")}
    maxerr=0.
    for key in ["H","one","opposite","other","all"]:
        change,err=ridge(x[key],target,z[key])
        forest=ExtraTreesRegressor(n_estimators=250,min_samples_leaf=8,n_jobs=1,
                                   max_features=1.,random_state=58)
        alt=forest.fit(x[key],train.visits.to_numpy(float)).predict(z[key])
        scores[key]=(.5*(z["past"]+change).clip(0.,28.)+.5*alt)
        maxerr=max(maxerr,err)
    return scores,maxerr


def value(p,y):
    k=len(y)//5
    return float(allocation(np.round(p,10),k)@y/k)


def count_scores(sc,y):
    return {k:dict(mse=float(np.mean((p-y)**2)),mae=float(np.mean(np.abs(p-y))),
                   visits=value(p,y)) for k,p in sc.items()}


def evaluate(train,test,arm):
    s,err=estimate(train,test,arm)
    y=test.visits.to_numpy(float)
    single=count_scores(s,y)
    paired={}
    for a,b in PAIRS:
        scores=(s[b]-y)**2-(s[a]-y)**2
        g=single[a]["visits"]-single[b]["visits"]
        deletion=[]
        for i in range(len(y)):
            others=np.arange(len(y))!=i
            deletion.append(value(s[a][others],y[others])-value(s[b][others],y[others]))
        paired[a+"-"+b]=dict(gain=float(scores.mean()), visits=g,
                              min_single_mse=float((scores.sum()-scores.max())/(len(y)-1)),
                              min_single_visits=min(deletion))
    return (dict(n=len(y),training=len(train),slots=len(y)//5,maxerr=err,
                 scores=single,pairs=paired,exact=exactpair(s["raw"],y,s["past"])), s,y)


def pooled(panels):
    # Resample participants within the two spring arms, keeping the scores paired.
    dist={a+"-"+b:np.zeros(5000) for a,b in PAIRS}
    v={k:[] for k in dist}
    rng=np.random.default_rng(5801)
    for (info,s,y) in panels:
        ids=rng.integers(len(y),size=(5000,len(y)))
        for a,b in PAIRS:
            loss_gain=(s[b]-y)**2-(s[a]-y)**2
            dist[a+"-"+b]+=loss_gain[ids].mean(1)/len(panels)
            v[a+"-"+b].append(info["pairs"][a+"-"+b]["visits"])
    return {k:dict(gain=float(np.mean([item[0]["pairs"][k]["gain"] for item in panels])),
                   q05=float(np.quantile(d,.05)),visits=float(np.mean(v[k]))) for k,d in dist.items()}


def binary(df):
    d=group(df,"spring","threshold")
    d=d.loc[d[PREF]==1]
    if (len(d)!=121 or not valid(d[PCT],100,False).all() or not valid(d.visits,28).all()
            or not valid(d.past4,28).all()):
        raise ValueError("contract eligibility")
    output={}
    for name,part in d.groupby("type_of_info"):
        p=part[PCT].to_numpy(float)/100
        y=(part.visits.to_numpy()>=12).astype(float)
        hist=part.past4.to_numpy(float)
        q=betabinom.sf(11,28,1+hist,1+28-hist)
        output[name]=dict(n=len(y),positive=int(y.sum()),exact=exactpair(p,y,hist),
                          raw_brier=float(np.mean((p-y)**2)),past_brier=float(np.mean((q-y)**2)),
                          raw_value=value(p,y),past_value=value(q,y))
    return output


def run(df):
    counts=check(df)
    if counts!=json.loads((OUT/"gym_structure.json").read_text()):
        raise ValueError("changed intake")
    x=eligible(df)
    out={"threshold":binary(x)}
    for assisted in (False,True):
        panels=[]
        for arm in ("0","7"):
            train,cur=group(x,"fall",arm),group(x,"spring",arm)
            test=cur.loc[(cur.type_of_info!="0-none")==assisted]
            panels.append(evaluate(train,test,arm))
        out["aided" if assisted else "primary"]=dict(
            panels=[item[0] for item in panels],joint=pooled(panels))
    return out


def as_json(result):
    """58a. Preserve NumPy scalar counts in the aggregate report."""
    return json.dumps(result,indent=2,allow_nan=False,default=np.generic.item)


if __name__=="__main__":
    os.umask(0o077)
    result=run(read())
    (OUT/"attendance.json").write_text(as_json(result))
