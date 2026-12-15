"""59. How many guaranteed follow-up verifications could close two comparisons?

Predict V1 twenty follow-ups after routine collection would resolve both on
at least half of development dates. V2 prioritization beats random missing
at ten by half the width. V3 dispute-only random closes most of this gap.
V4 twenty before routine response rarely suffice. V5 solver optimality and
independent choice checks. See results/six_verification.md. No outcome values
are used. Not a test of new prediction policies or of retrieval feasibility.
"""
import json
import os
import numpy as np
import pandas as pd

from scripts.six_audit_budget import choose
from scripts.six_purchase import select, tie
from scripts.six_panel import OUT, plus
from scripts.six_update import change
from scripts.six_update_check import exchanges

BUDGETS = (0,5,10,20)


def membership(frame):
    u, q, p, r, z = [frame[k].to_numpy() for k in ("u","base","full","r","swap")]
    base = select(u,q)
    action = change(u,base,p,r)
    swapped = change(u,base,z,r)
    ranking = sorted([dict(u=i,base=q[i],full=p[i],swap=z[i],r=r[i],digest=tie(user))
                      for i,user in enumerate(u)],key=lambda row:(-row["base"],row["digest"]))
    k=len(u)//10
    for name,answer in [("full",action),("swap",swapped)]:
        a=base.copy()
        for add,drop in exchanges([dict(row,full=row[name]) for row in ranking],k,"r"):
            a[add["u"]],a[drop["u"]]=1,0
        if not np.array_equal(a,answer):
            raise ValueError("selection mismatch")
    return np.column_stack((action-base,action-swapped))/(6*k)


def matrix(df):
    # A discrete outcome is specific to respondent and category.
    if (df.wave.nunique()!=1 or sorted(df.cat.unique())!=list(range(6))
            or df.duplicated(["u","cat"]).any() or df.groupby("u").missing.nunique().max()!=1):
        raise ValueError("inconsistent reporter set")
    idx=df.groupby("u",sort=True).missing.first()
    masses=pd.DataFrame(0.,index=idx.index,columns=[0,1])
    n=0
    for c,g in df.groupby("cat"):
        coef=membership(g)
        masses.loc[g.u,:]+=np.abs(coef)
        n+=int((np.any(coef!=0,axis=1)&g.missing.to_numpy()).sum())
    return masses.to_numpy(),idx.to_numpy(bool),n


def schedule(a,seed):
    relevant=np.flatnonzero(a.any(1))
    total=a.sum(0)
    rng=np.random.default_rng(seed)
    # Fix the draw orders before evaluating nested prefixes.
    orders=[np.stack([rng.permutation(ids) for _ in range(1000)])
            for ids in (np.arange(len(a)),relevant)]
    sums=np.argsort(-a.sum(1),kind="stable")
    out={}
    for k in BUDGETS:
        chosen, residual, optimum=choose(a,k)
        if not np.allclose(total-a[chosen].sum(0),residual,atol=1e-10,rtol=0):
            raise ValueError("residual mismatch")
        def mean_width(order):
            return float(np.maximum(total-a[order[:,:k]].sum(1),0).max(1).mean())
        same=float(np.maximum(total-a[sums[:k]].sum(0),0).max())
        if same+1e-8<optimum:
            raise ValueError("suboptimal")
        out[k]=dict(opt=optimum,random=mean_width(orders[0]),dispute=mean_width(orders[1]),
                    largest=same,complete=int(len(relevant)<=k))
    return dict(n=len(a),needed=len(relevant),widths=out)


def run(path):
    frame=pd.read_csv(path,usecols=["wave","cat","u","base","full","r","swap","y"],
                      converters={"y":lambda s:s.strip()==""},float_precision="round_trip")
    frame=frame.rename(columns={"y":"missing"})
    if sorted(frame.wave.unique())!=[plus(201904,4*i) for i in range(14)]:
        raise ValueError("development clock")
    results=[]
    for w,d in frame.groupby("wave"):
        mat,missing,n=matrix(d)
        post=schedule(mat[missing],5900+int(w))
        # Only the exact coverage requirement at the earlier clock.
        pre=int(mat.any(1).sum())
        results.append(dict(wave=int(w),all=len(mat),pre=pre,unknown_cells=n,**post))
    means={k:{m:float(np.mean([r["widths"][k][m] for r in results]))
              for m in results[0]["widths"][k]} for k in BUDGETS}
    return dict(dates=results,means=means)


if __name__=="__main__":
    os.umask(0o077)
    result=run(OUT/"wide_revision_dev.csv")
    (OUT/"verification.json").write_text(json.dumps(result,indent=1,allow_nan=False))
