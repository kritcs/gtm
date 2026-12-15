"""54. Transfer a category forecast without supervised labels in that category.

T1 expect observed Brier gains for F vs B, exchange, and raw. T2 expect no
identified top-decile gain over Raw. T3 Simple vs B positive worst net.
T4 expect free trust not to establish superiority over all controls.
T5 expect sometimes useful discounting with misassigned inputs, no universal
robustness. T6 expect no decisive advantage of active design vs all controls.
T7 role masking, optimizer and arithmetic checks. See results/six_transfer.md
for exact metrics and stop rules. Development only, through 2023 outcomes.
"""
from hashlib import sha256
from itertools import combinations
import json
import os

import numpy as np
import pandas as pd
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from scripts.six_batch import actions, contrasts
from scripts.six_donor import donor
from scripts.six_exchange import match
from scripts.six_panel import OUT, plus
from scripts.six_purchase import blocks, read_panel, roster
from scripts.six_queries import queries
from scripts.six_tiny import fit

METHODS = ("uniform","uncertainty","gap","high")
BUDGETS = (5,10,20)
MODES = ("free","fixed","off","recal")
ROLES = ("correct","exchange")
SEEDS = 100


def role(u):
    return sha256(str(int(u)).encode()).digest()[-1] % 4


def inputs(p, other):
    """No category codes. The four context probabilities are order statistics."""
    a = np.sort(np.asarray(other,dtype=float),axis=1)
    if a.shape != (len(p),4) or not np.isfinite(a).all():
        raise ValueError("context")
    m = a.mean(1)
    x = np.c_[a,m,a.std(1),(a==0).mean(1),np.isclose(a*10,np.rint(a*10)).mean(1)]
    z = np.c_[p,logit(np.clip(p,.01,.99)),p==0,p==1]
    return dict(B=x,F=np.c_[x,z,p-m],only=z)


def learn(src, w, c):
    mature = src.loc[src.due.lt(w)]
    train = mature.loc[mature.y.notna()]
    cats = set(range(6)) - {c}
    if (set(train.cat) != cats or not set(train.u.map(role)) <= {0,1}
            or train.y.nunique()!=2 or len(train)<100):
        raise ValueError("donors or classes")
    r = float(mature.groupby("cat").y.agg(lambda a:a.notna().mean()).mean())
    wt = (len(train) / (5 * train.groupby("cat").y.transform("size"))).to_numpy()
    x = inputs(train.own.to_numpy(), train[[f"other{i}" for i in range(4)]].to_numpy())
    models = {}
    for k, xx in x.items():
        scale = StandardScaler().fit(xx, sample_weight=wt)
        reg = LogisticRegression(C=1., max_iter=1000, tol=1e-8).fit(
            scale.transform(xx),train.y.to_numpy(),sample_weight=wt)
        if reg.n_iter_.max() == 1000:
            raise ValueError("ridge did not converge")
        models[k] = (scale, reg)
    return models, r, len(train), int(train.u.nunique())


def predict(models, obj, c):
    p = obj[f"p{c}"].to_numpy()
    a = obj[[f"p{i}" for i in range(6) if i!=c]].to_numpy()
    u, y = obj.u.to_numpy(), obj[f"y{c}"].to_numpy()
    if (not len(p) or not np.isfinite(a).all() or not np.isfinite(p).all()
            or obj[f"b{c}"].any() or obj.wave.nunique()!=1):
        raise ValueError("target eligibility")
    # Every context omits one of five non-focal answers. Keep category names out.
    contexts = np.concatenate([a[:,ix] for ix in combinations(range(5),4)])
    def calc(q, keys):
        features = inputs(np.tile(q,5), contexts)
        out = {}
        for key in keys:
            scale, model = models[key]
            v = model.predict_proba(scale.transform(features[key]))[:,1]
            out[key] = v.reshape(5,-1).mean(0).clip(.01,.99)
        return out
    ans = calc(p, models)
    perm = match(pd.DataFrame(dict(u=u,prior=np.zeros(len(p),dtype=int),
                                   base=ans["B"],enthusiasm=a.mean(1))))
    ans["exchange"] = calc(p[perm],["F"])["F"]
    ans["raw"] = p
    return u, y, ans


def compare(y, new, old):
    """Mean Brier gain on the same observed test people. Average over seed first."""
    p, a = new
    q, b = old
    ok = np.isfinite(y)
    if not ok.any():
        raise ValueError("no reported outcomes")
    score = float(np.mean((q[:,ok]-y[ok])**2) - np.mean((p[:,ok]-y[ok])**2))
    return dict(brier=score, **contrasts(y,a,b))


def policy(u, p):
    p = np.atleast_2d(p)
    return p, actions(u,p)


def zero(test, rate):
    u,y,s = test
    lists = {k:policy(u,p) for k,p in s.items()}
    stats = {"n":len(u), "observed":int(np.isfinite(y).sum()), "slots":len(u)//10,
             "events":int(np.nansum(y)), "rate":rate}
    results = {"F-"+key:compare(y,lists["F"],lists[key]) for key in ("B","exchange","raw","only")}
    results["raw-B"] = compare(y,lists["raw"],lists["B"])
    def cautious(key):
        # A no-change tie must beat a challenger. Use the separately tested rule.
        from scripts.six_update import change
        return change(u,lists["B"][1][0].astype(float),s[key],rate)[None,:]
    simple = cautious("F")
    for name, ref in [("B",lists["B"][1]),("exchange",cautious("exchange"))]:
        results["simple-"+name] = contrasts(y,simple,ref)
    return dict(**stats,results=results)


def local_score(theta,h,g,source,mode):
    """54a. Avoid constructing tied recalibration inputs by cancellation."""
    a, s, w = theta.T
    eta = a[:,None] + w[:,None]*logit(source) + (s-w)[:,None]*h
    if mode == "recal" and not np.array_equal(w,s):
        raise ValueError("recalibration needs equal slopes")
    return expit(eta).clip(.01,.99)


def batch(support, test, signal, method, seeds=SEEDS, corrected=False):
    v,t,a = support
    u,y,z = test
    if not np.isfinite(t).all() or len(t)<20 or set(u)&set(v):
        raise ValueError("support")
    b, h = logit(a["B"]), logit(z["B"])
    key = "F" if signal=="correct" else "exchange"
    d, g = logit(a[key])-b, logit(z[key])-h
    idx, chance = queries(v,b,d,method,seeds=seeds,k=20,probability=a[key] if corrected else None)
    if not np.all((chance>0)&(chance<=1)):
        raise ValueError("logging")
    static = policy(u,z[key])
    out = {}
    for n in BUDGETS:
        sub = idx[:,:n]
        y0 = t[sub]
        lists, params = {}, {}
        for name in MODES:
            theta = fit(b[sub],d[sub],y0,name)
            intercept, beta, weight = theta.T
            p = expit(intercept[:,None]+beta[:,None]*h+weight[:,None]*g)
            if corrected:
                p = local_score(theta,h,g,z[key],name)
            lists[name] = policy(u,p)
            params[name] = dict(w=float(weight.mean()), neg_w=float((weight<0).mean()),
                                s=float(beta.mean()), nonpositive_s=float((beta<=0).mean()))
            if corrected:
                positives = y0.sum(1)
                params[name]["negative_s"] = float((beta < 0).mean())
                for label, group in (("all_zero",positives==0),("all_one",positives==n),
                                     ("mixed",(positives>0)&(positives<n))):
                    params[name][label] = dict(count=int(group.sum()), sum_w=float(weight[group].sum()))
        lists["static"] = static
        lists["raw"] = policy(u,z["raw"])
        comparisons = {k:compare(y,lists["free"],ref) for k,ref in lists.items() if k!="free"}
        out[n] = (dict(n_support=len(v), no_event=float(np.mean(y0.sum(1)==0)),
                       positives=float(y0.sum(1).mean()), min_probability=float(chance[:,:n].min()),
                       params=params, results=comparisons), lists["free"])
    return out


def aggregate(cells, field, keys):
    waves = sorted({cell["wave"] for cell in cells})
    if len(waves)<3 or any(sorted(d["cat"] for d in cells if d["wave"]==w)!=list(range(6))
                          for w in waves):
        raise ValueError("panel support")
    # Entries can be separate budgets, averaged equally within a cell.
    values = []
    for c in cells:
        panel = c[field]
        vals = [panel[k] for k in keys]
        values.append({m:np.mean([v[m] for v in vals]) for m in vals[0]})
    return {m:blocks([np.mean([v[m] for v,row in zip(values,cells) if row["wave"]==w])
                       for w in waves]) for m in values[0]}


def stats(cells):
    adapted = [d for d in cells if "a" in d]
    report = {"waves":sorted({d["wave"] for d in cells}),
              "support_waves":sorted({d["wave"] for d in adapted}),
              "zero":{k:aggregate(cells,"z",[k]) for k in cells[0]["z"]}}
    if not adapted:
        raise ValueError("no common support")
    for field in ("a", "design"):
        keys = sorted({k.rsplit(".",1)[0] for k in adapted[0][field]})
        report[field] = {k:aggregate(adapted,field,[f"{k}.{n}" for n in BUDGETS]) for k in keys}
        report[field+"_budget"] = {k:aggregate(adapted,field,[k]) for k in adapted[0][field]}
    return report


def masked_donor(rows,c,end):
    """Explicit target-field poison test, including both time ends of each pair."""
    original = donor(rows,c,end)
    poison = [[w,u,t,m,[None if j==c else z for j,z in enumerate(b)],
               [None if j in (c,6) else z for j,z in enumerate(p)]]
              for w,u,t,m,b,p in rows if role(u) in (0,1)]
    if not donor(poison,c,end).equals(original):
        raise ValueError("target poison changed donor inputs")
    return original


def check_optimizer(sup):
    """First uniform seed, 20 labels. Separate scipy root solve."""
    from scipy.optimize import root
    v,t,a = sup
    b = logit(a["B"])
    differences = []
    for key in ("F", "exchange"):
        d = logit(a[key])-b
        i = queries(v,b,d,"uniform",seeds=1,k=20)[0][0]
        y, z, g = t[i], b[i], d[i]
        coeff = fit(z[None],g[None],y[None],"free")[0]
        X = np.c_[np.ones(len(y)),z,g]
        center = np.array([0.,1.,1.])
        def grad(theta):
            return X.T @ (expit(X @ theta) - y) + theta - center
        alt = root(grad,center,method="lm",options={"ftol":1e-12,"xtol":1e-12})
        err = np.max(np.abs(alt.x-coeff))
        if not alt.success or not err < 1e-6 or not np.max(np.abs(grad(alt.x))) < 1e-6:
            raise ValueError("optimizer disagreement")
        differences.append(err)
    return float(max(differences))


def run(rows, start, end, name, corrected=False):
    target_rows = [r for r in rows if role(r[1]) >= 2] if corrected else rows
    df,_ = roster(target_rows,end,needed=tuple(range(6)))
    df["role"] = df.u.map(role)
    target = df.loc[df.role.eq(3)]
    available = df.loc[df.role.eq(2)]
    waves = sorted(w for w in df.wave.unique().tolist() if w>=start)
    if not waves or plus(waves[-1])!=end or waves[0]!=start or any(plus(w)!=q for w,q in zip(waves,waves[1:])):
        raise ValueError("missing origins")
    def support_set(w,c):
        return available.loc[available.due.eq(plus(w,-4)) & available[f"b{c}"].eq(0)
                             & available[f"y{c}"].notna()]
    sources = [masked_donor(rows,c,end) for c in range(6)]
    cells = []
    for w in waves:
        sizes = [len(support_set(w,c)) for c in range(6)]
        print(w,sizes,flush=True)
        for c in range(6):
            cur = target.loc[target.wave.eq(w) & target[f"b{c}"].eq(0)]
            models,r,m,people = learn(sources[c],w,c)
            test = predict(models,cur,c)
            out = zero(test,r)
            d = dict(wave=w,cat=c,mature=m,donors=people,support=sizes[c],z=out.pop("results"),**out)
            if min(sizes)>=20:
                sup = predict(models,support_set(w,c),c)
                d.update(a={},design={},queries={},max_error=check_optimizer(sup))
                for signal in ROLES:
                    runs = {k:batch(sup,test,signal,k,corrected=corrected) for k in METHODS}
                    for n in BUDGETS:
                        active = runs["uncertainty"][n][1]
                        for method in METHODS:
                            info, pair = runs[method][n]
                            kk = f"{signal}.{method}"
                            d["queries"][f"{kk}.{n}"] = {k:v for k,v in info.items() if k!="results"}
                            for ref,val in info["results"].items():
                                d["a"][f"{kk}.{ref}.{n}"] = val
                            if method!="uncertainty":
                                d["design"][f"{kk}.{n}"] = compare(test[1],active,pair)
            cells.append(d)
    result = dict(cells=cells,summary=stats(cells))
    (OUT / f"{name}.json").write_text(json.dumps(result,indent=1, allow_nan=False))


if __name__=="__main__":
    os.umask(0o077)
    run(read_panel(202312),201904,202312,"transfer_dev")
