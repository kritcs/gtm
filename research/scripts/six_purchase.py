"""51. SCE development study. See results/six_purchase.md before any run.

Predict that (P1) full beats history, other answers, and a matched exchange
on observed Brier, (P2) also on per-slot yield even under worst completion,
(P3) beats raw probability on Brier but does NOT establish higher yield,
(P4) focal one-bit encoding retains at least 80% of full incremental yield,
(P5) crossed residual alignment is positive under all binary completions.
Hold/fail/unresolved rules, lookback, blocks and audits in the registration.
Only through December 2023 outcomes. No fitting on later reports.
"""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import logit
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from scripts.six_bounds import bounds
from scripts.six_coarse import threshold, retention
from scripts.six_crossed import crossed
from scripts.six_exchange import match
from scripts.six_panel import OUT, plus, month

PIN = "4da8ae8b8d7bf852f3d6c015585226c9eadd4eabee042af40e18ebe8b052a6a0"
CATS = ("appliances", "electronics", "furniture", "home_work", "vehicle", "travel")
POLS = ("hist", "base", "full", "raw", "swap", "bit")
PAIRS = ([(a, b) for a in ["full"] for b in POLS if a != b] +
         [("bit", "base"), ("raw", "base")])


def read_panel(end):
    """Verify the double intake. Exclude later rows at the ingestion boundary."""
    a, b = [json.loads((OUT / name).read_text()) for name in ("intake.json", "other.json")]
    raw = (OUT / "households.json").read_bytes()
    if a != b or a["sha256"] != PIN or sha256(raw).hexdigest() != PIN:
        raise ValueError("intake changed")
    return [r for r in json.loads(raw) if r[0] <= end]


def valid(b):
    return (len(b) == 9 and all(v in (0, 1) for v in b) and
            bool(sum(b)) and (not b[7] or sum(b) == 1))


def pct(v):
    return v is not None and 0 <= v <= 100


def roster(rows, end, needed=tuple(range(7))):
    """First module row in the pinned intake, even when it fails eligibility."""
    seen, stats, records = set(), {}, []
    index = {(d, u): b for d, u, _, _, b, _ in rows if d <= end}
    if len(index) != sum(d <= end for d, *_ in rows):
        raise ValueError("duplicate")
    for d, u, _, m, b, p in sorted(rows):
        if plus(d) > end or u in seen:
            continue
        seen.add(u)
        c = stats.setdefault(d, Counter())
        c["first"] += 1
        if m is None or not 2 <= m <= 8:
            c["age_out"] += 1
            continue
        if not valid(b):
            c["invalid_origin"] += 1
            continue
        if not all(pct(p[k]) for k in needed):
            c["incomplete"] += 1
            continue
        follow = index.get((plus(d), u))
        reason = "absent" if follow is None else ("observed" if valid(follow) else "invalid")
        c[reason] += 1
        y = follow[:6] if reason == "observed" else [np.nan] * 6
        records.append([d, u, m, *b, *[v / 100 if pct(v) else np.nan for v in p], *y])
    names = ["wave", "u", "age"] + [f"{t}{k}" for t, n in [("b", 9), ("p", 7), ("y", 6)]
                                     for k in range(n)]
    df = pd.DataFrame(records, columns=names)
    df["due"] = df.wave.map(plus)
    return df, stats


def tie(u):
    return sha256(str(int(u)).encode()).digest()


def select(u, score):
    """All scores finite. Do not let a response flag participate in this sort."""
    if len(u) < 10 or len(set(u)) != len(u) or not np.isfinite(score).all():
        raise ValueError("invalid decision set")
    out = np.zeros(len(u))
    order = sorted(range(len(u)), key=lambda i: (-score[i], tie(u[i])))
    out[order[:len(u)//10]] = 1.
    return out


def history(f):
    w = f.wave.to_numpy()
    b = f[[f"b{k}" for k in range(9)]].to_numpy()
    x = np.c_[b, b[:, :6].sum(axis=1), f.age.to_numpy(),
                 w % 100 == 4, w % 100 == 8, (w // 100 - 2016) * 12 + w % 100]
    # 53 only. Keep the original 51 design unchanged in the absence of additions.
    if "extra0" in f:
        return np.c_[x, f[[f"extra{i}" for i in range(16)]].to_numpy()]
    return x


def context(f, c):
    p = f[[f"p{k}" for k in range(7) if k != c]].to_numpy()
    return np.c_[history(f), p, p.mean(1), p.std(1), p.max(1), (p == 0).sum(1),
                 (p == 1).sum(1), np.isclose(p * 10, np.rint(p * 10)).sum(1)]


def focal(p):
    return np.c_[p, p == 0, p == 1, logit(p.clip(.01, .99))]


def fit_predict(x, y, z, continuous=False):
    """Fixed construction, no model shopping, no early stopping."""
    if not np.isfinite(y).all() or len(y) < 100 or (not continuous and len(np.unique(y)) < 2):
        raise ValueError("insufficient observed training support")
    linear = Ridge(alpha=10) if continuous else LogisticRegression(C=.1, max_iter=500, tol=1e-8)
    tree = (HistGradientBoostingRegressor if continuous else HistGradientBoostingClassifier)(
        max_iter=50, max_leaf_nodes=7, min_samples_leaf=35, l2_regularization=5.,
        learning_rate=.08, early_stopping=False, random_state=50)
    def predict(model):
        model.fit(x, y)
        return model.predict(z) if continuous else model.predict_proba(z)[:, 1]
    return (predict(make_pipeline(StandardScaler(), linear)) + predict(tree)) / 2


def policy(train, cur, c, cutoff):
    """train contains only observed, strictly matured recent nonbuyers."""
    r, s, y = f"p{c}", f"b{c}", f"y{c}"
    if (not cur.wave.nunique() == 1 or train.due.max() >= cur.wave.min()
            or not (train[s].eq(0).all() and cur[s].eq(0).all())
            or set(train.u) & set(cur.u)):
        raise ValueError("chronology or eligibility")
    a, b = context(train, c), context(cur, c)
    p, q = train[r].to_numpy(), cur[r].to_numpy()
    t = train[y].to_numpy()
    scores = {"hist": fit_predict(history(train), t, history(cur)),
              "base": fit_predict(a, t, b), "raw": q}
    perm = match(pd.DataFrame(dict(u=cur.u.to_numpy(), prior=cur[s].to_numpy(),
                                  base=scores["base"],
                                  enthusiasm=cur[[f"p{k}" for k in range(7) if k != c]].mean(axis=1).to_numpy())))
    z = np.vstack((np.c_[b, focal(q)], np.c_[b, focal(q[perm])]))
    scores["full"], scores["swap"] = np.split(fit_predict(np.c_[a, focal(p)], t, z), 2)
    scores["bit"] = fit_predict(np.c_[a, p >= cutoff], t, np.c_[b, q >= cutoff])
    return scores, dict(cutoff=cutoff, yes=float((q >= cutoff).mean()),
                        at_cut=float((q == cutoff).mean()), swapped=float((perm != np.arange(len(q))).mean()),
                        value_changed=float((q != q[perm]).mean()), train=len(train))


def evaluate(y, u, scores):
    actions = {key: select(u, scores[key]) for key in POLS}
    k = len(u) // 10
    ok = np.isfinite(y)
    if not ok.any():
        raise ValueError("no responders")
    info = dict(n=len(u), observed=int(ok.sum()), events=int(np.nansum(y)), slots=k)
    for key, a in actions.items():
        info[key] = dict(brier=float(np.mean((scores[key][ok] - y[ok]) ** 2)),
                         known_hits=int(a[y == 1].sum()), unknown=int(a[~ok].sum()))
    for key, ref in PAIRS:
        v = bounds(y, actions[key], actions[ref])
        info[key+"-"+ref] = dict(
            brier_gain=info[ref]["brier"]-info[key]["brier"],
            known=v["known_net"]/k, lower=v["lower"]/k, upper=v["upper"]/k,
            changed=v["n_changed"]/(2*k),
            unseen_in=v["n_unknown_plus"]/k, unseen_out=v["n_unknown_minus"]/k)
    ret = retention(y, actions["full"], actions["bit"], actions["base"])
    info["retention"] = dict(known=ret["known_net"]/k, lower=ret["lower"]/k, upper=ret["upper"]/k)
    return info


def blocks(x):
    """Descriptive stability checks. Every category is averaged within wave first."""
    a = np.asarray(x, dtype=float)
    W = len(a)
    if W < 3 or not np.isfinite(a).all():
        raise ValueError("invalid panel")
    draws = np.random.default_rng(5101).integers(W, size=(5000, (W+2)//3))
    take = ((draws[:, :, None] + np.arange(3)) % W).reshape(5000, -1)[:, :W]
    return dict(mean=float(a.mean()), q05=float(np.quantile(a[take].mean(1), .05)),
                loo=float(((a.sum()-a)/(W-1)).min()))


def summarize(cells, diag):
    waves = sorted(set(d["wave"] for d in cells))
    if any(sorted(r["cat"] for r in cells if r["wave"] == w) != list(range(6)) for w in waves):
        raise ValueError("unbalanced")
    out = {k: sum(r[k] for r in cells) for k in ["n", "observed", "events", "slots"]}
    out["waves"] = waves
    for k in [*POLS, *(a+"-"+b for a,b in PAIRS), "retention"]:
        out[k] = {m: blocks([np.mean([r[k][m] for r in cells if r["wave"] == w])
                              for w in waves]) for m in cells[0][k]}
    out["cross"] = {k: blocks([r[k] for r in diag]) for k in ["lower", "upper", "observed_only"]}
    return out


def run(rows, start, end, prefix, augment=None):
    df, flow = roster(rows, end)
    if augment is not None:
        df = augment(df)
    test = sorted(w for w in flow if w >= start)
    if test != [plus(start, 4*i) for i in range((month(end)-month(start))//4)]:
        raise ValueError("calendar")
    cells, diag, exports = [], [], []
    for w in test:
        all_train = df.loc[df.due.lt(w) & df.y0.notna()]
        now = df.loc[df.wave.eq(w)]
        x, b, z = [], [], []
        for c in range(6):
            r, t, s = f"p{c}", f"y{c}", f"b{c}"
            train, cur = all_train.loc[all_train[s].eq(0)], now.loc[now[s].eq(0)]
            cutoff = threshold(df.loc[df.wave.lt(w) & df[s].eq(0), r].to_numpy())
            scores, params = policy(train, cur, c, cutoff)
            y, u = cur[t].to_numpy(), cur.u.to_numpy()
            cells.append(dict(wave=w, cat=c, **params, **evaluate(y, u, scores)))
            exports.append(pd.DataFrame(dict(wave=w, cat=c, u=u, y=y, **scores)))
            # Distinct rectangular diagnostic includes recent purchasers.
            a, h = context(all_train,c), context(now,c)
            b.append(fit_predict(a, all_train[t].to_numpy(), h))
            p_hat = fit_predict(a, all_train[r].to_numpy(), h, continuous=True)
            x.append(now[r].to_numpy() - p_hat)
            z.append(now[t].to_numpy())
        x, b, z = [np.column_stack(v) for v in (x, b, z)]
        ok = np.isfinite(z).all(axis=1)
        d = crossed(x, z, b)
        responding = crossed(x[ok], z[ok], b[ok])
        diag.append(dict(wave=w, n=len(x), missing=int((~ok).sum()),
                         lower=d.lower, upper=d.upper, observed_only=responding.score))
        print(w, len(x), int(ok.sum()), flush=True)
    pd.concat(exports).to_csv(OUT / f"{prefix}.csv", index=False)
    result = dict(flow=flow, diagnostics=diag, cells=cells, summary=summarize(cells,diag))
    (OUT / f"{prefix}.json").write_text(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    os.umask(0o077)
    run(read_panel(202312), 201904, 202312, "purchase_dev")
