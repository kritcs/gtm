"""52. Selective list revision with incomplete outcomes, on reused development data.

Predict safe and simple beat B in realized worst case, no resolved superiority
of individual return estimates over flat-rate caution and no robust gain over
Raw. Require exact independent arithmetic as registered in results/six_purchase.md.
No 2024 predictive outcomes. Estimated conditional gains are not guarantees.
"""
import json
import os

import numpy as np
import pandas as pd

from scripts.six_bounds import bounds
from scripts.six_purchase import (OUT, blocks, context, fit_predict, focal, read_panel,
                                  roster, select, tie)

INC = ("base", "hist", "raw")
RULES = ("safe", "simple", "churn", "full", "absolute", "swap", "bit")


def ordered(u, s, keep):
    u, s, keep = map(np.asarray, (u, s, keep))
    if not (u.ndim == 1 and len(set(u)) == len(u) and u.shape == s.shape == keep.shape
            and np.isfinite(s).all() and np.isin(keep, [0, 1]).all()):
        raise ValueError("bad roster")
    return np.array(sorted(range(len(s)), key=lambda i: (-s[i], -int(keep[i]), tie(u[i]))))


def top(u, s, old):
    out = np.zeros_like(old, dtype=float)
    out[ordered(u, s, old)[:int(sum(old))]] = 1
    return out


def change(u, old, prob, response):
    """Top k by upper endpoint for incumbents, lower for challengers."""
    p, r = map(np.asarray, (prob, response))
    if (p.shape != old.shape or r.shape not in [(), p.shape]
            or not (((p >= 0) & (p <= 1)).all() and ((r >= 0) & (r <= 1)).all())):
        raise ValueError("invalid probability")
    lo, hi = r * p, 1 - r * (1 - p)
    s = np.where(old == 1, hi, lo)
    return top(u, s, old)


def at_churn(u, old, prob, m):
    """Force m exchanges with best outsider and worst insider by full forecast."""
    order = ordered(u, prob, old)
    out = old.copy()
    if not 0 <= m <= min(sum(old), len(old) - sum(old)):
        raise ValueError("churn")
    if m:
        out[order[old[order] == 0][:m]] = 1
        out[order[old[order] == 1][-m:]] = 0
    return out


def diff(y, new, old):
    a = bounds(y, new, old)
    k = a["capacity"]
    return dict(lower=a["lower"]/k, known=a["known_net"]/k, upper=a["upper"]/k,
                changed=a["n_changed"]/(2*k), swaps=a["n_changed"]//2,
                empty=int(a["n_changed"] == 0))


def score(frame):
    u, f, r, avg, y = [frame[name].to_numpy() for name in ["u","full","r","avg","y"]]
    info = {"wave": int(frame.wave.iloc[0]), "cat": int(frame.cat.iloc[0]),
            "slots": len(u)//10, "n":len(u), "r_brier":float(((np.isfinite(y)-r)**2).mean()),
            "avg_brier":float(((np.isfinite(y)-avg)**2).mean())}
    for key in INC:
        old = select(u, frame[key].to_numpy())
        safe = change(u, old, f, r)
        m = int(np.sum((safe == 1) & (old == 0)))
        a = dict(safe=safe, simple=change(u, old, f, avg), churn=at_churn(u, old, f, m),
                 full=select(u, f), absolute=top(u, f*r, old),
                 swap=change(u, old, frame["swap"].to_numpy(), avg),
                 bit=change(u, old, frame["bit"].to_numpy(), avg))
        info[key] = {name: diff(y, act, old) for name,act in a.items()}
        for x, z in [("safe",k) for k in ("simple","churn","full","absolute")] + [("simple","swap"),("simple","bit")]:
            info[key][x+"-"+z] = diff(y, a[x], a[z])
    return info


def summarize(cells):
    waves = sorted({d["wave"] for d in cells})
    if any(sorted(d["cat"] for d in cells if d["wave"] == w) != list(range(6)) for w in waves):
        raise ValueError("need all categories")
    summary = {}
    for key in INC:
        summary[key] = {}
        for name in cells[0][key]:
            v = {}
            for m in ("known","lower","upper","changed","swaps"):
                a = [np.mean([d[key][name][m] for d in cells if d["wave"] == w]) for w in waves]
                v[m] = blocks(a)
            v["empty"] = sum(d[key][name]["empty"] for d in cells)
            summary[key][name] = v
    for k in ["avg_brier","r_brier"]:
        summary[k] = np.mean([d[k] for d in cells])
    return summary


def run(rows, end, prefix, dest, augment=None):
    """Align saved forecasts, including every non-returner. Use earlier outcomes only."""
    panel, _ = roster(rows, end)
    if augment is not None:
        panel = augment(panel)
    prev = pd.read_csv(OUT / f"{prefix}.csv", float_precision="round_trip")
    cells, audit = [], []
    for (w, c), part in prev.groupby(["wave","cat"]):
        p, b, y = f"p{c}", f"b{c}", f"y{c}"
        elig = panel.loc[panel[b].eq(0)]
        train, cur = elig.loc[elig.due.lt(w)], elig.loc[elig.wave.eq(w)]
        x1 = np.c_[context(train,c), focal(train[p].to_numpy())]
        x2 = np.c_[context(cur,c), focal(cur[p].to_numpy())]
        if (not np.array_equal(cur.u, part.u)
                or not np.array_equal(cur[y], part.y, equal_nan=True)
                or not np.array_equal(cur[p], part.raw)):
            raise ValueError("different rosters")
        response = train[y].notna().astype(float).to_numpy()
        frame = part.assign(r=fit_predict(x1, response, x2), avg=response.mean())
        cells.append(score(frame))
        audit.append(frame)
    pd.concat(audit).to_csv(OUT / f"{dest}.csv", index=False)
    (OUT / f"{dest}.json").write_text(json.dumps(dict(cells=cells, summary=summarize(cells)),
                                                   indent=2, allow_nan=False))


if __name__ == "__main__":
    os.umask(0o077)
    run(read_panel(202312), 202312, "purchase_dev", "revision_dev")
