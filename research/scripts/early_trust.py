"""67. Forecasts in results/early_trust.md. Predict that local beats
half and random assignment, but loses to the best fixed weight and does
not clear the joint deployment gate (model, human, half, early pooled,
outcome-blind, reassigned and oracle controls). Predict positive alignment
but a larger variance cost. Fail each directional prediction unless strict.
2022 excluded. Independent audit must agree within 1e-10.
"""
import json
import numpy as np
import pandas as pd
from scripts.early_intake import read, gate

DISCOVERY = (2018, 2019, 2021)
BUDGETS = (0, 1, 5, 10, 20)
CONTROL = ("B", "H", "half", "global", "blind")


def train(early, base, y, n):
    # Rows are accounts. Prior mass .25, centered on half trust.
    x = early[:, :n] - base[:n]
    q = (x*x).sum(1) + .25
    a = x @ (y[:n]-base[:n]) + .125
    return np.clip(a/q, 0., 1.), np.clip(a.mean()/q.mean(), 0., 1.), .125/q


def side(p):
    return np.where(abs(p-.5) <= 1e-12, .5, (p > .5).astype(float))


def evaluate(h, b, y, w, shared, blind, size):
    # At a single kickoff only. Every active reader faces the same label.
    x, e = h-b, y-b
    x2 = x*x
    mx, mw = x.mean(), w.mean()
    hats = {"B": np.full_like(h, b), "H": h, "half": b+.5*x,
            "global": b+shared*x, "blind": b+blind*x, "local": b+w*x}
    stats = {"Ex2": x2.mean(), "ExYminusB": mx*e, "qw": (w*x2).mean(),
             "qw2": ((w*x)**2).mean(), "aw": (w*x).mean()*e,
             "w": mw, "shared": shared, "coverage": h.size/size,
             "random_assignment": e*e - 2*e*mx*mw + x2.mean()*(w**2).mean(),
             "uniform_mean": (e-mx*mw)**2 + mw**2*x.var(),
             "crowd": (mx-e)**2, "crowd_half": (.5*mx-e)**2,
             "crowd_shared_mass": (mw*mx-e)**2,
             "crowd_local": ((w*x).mean()-e)**2}
    for key, pred in hats.items():
        choice = side(pred)
        hit = 1-y + (2*y-1)*choice
        stats[key] = ((pred-y)**2).mean()
        stats["accuracy_"+key] = hit.mean()
        stats["full_"+key] = e**2 + stats["coverage"]*(stats[key]-e**2)
        stats["switch_"+key] = abs(side(hats["local"])-choice).mean()
    return stats


def decompose(r):
    # E is over seasons, then fixtures, then active readers.
    q, a = r["Ex2"], r["ExYminusB"]
    m = r["qw"]/q if q else 0.
    v = float(np.clip(a/q, 0., 1.)) if q else 0.
    alignment = 2*(r["aw"]-m*a)
    cost = r["qw2"]-m*m*q
    centered = r["B"]-2*m*a+m*m*q
    oracle = r["B"]-2*v*a+v*v*q
    if abs(centered-r["local"]-alignment+cost) > 1e-11:
        raise ArithmeticError("decomposition")
    return dict(m=m, v=v, alignment=alignment, cost=cost, centered=centered,
                oracle=oracle, calibration_gap=centered-oracle,
                local_gain_over_oracle=oracle-r["local"])


def fixtures(year, model):
    info, s, p = gate(*read(year))
    if not all(info["gates"]):
        raise ValueError("intake failed")
    answers = p.pivot(index="user_id", columns="fixture", values="user_prob").reindex(
        columns=s.fixture).to_numpy(dtype=float)
    first = answers[:, :20]
    assert np.isfinite(first).all() and len(first) == info["eligible"]
    base, outcomes = s[model].to_numpy(), s.y.to_numpy()
    records = []
    for n in BUDGETS:
        local, common, blind = train(first, base[:20], outcomes[:20], n)
        for j in s.loc[s.week >= 6, "fixture"]:
            on = np.isfinite(answers[:, j])
            values = evaluate(answers[on, j], base[j], outcomes[j], local[on],
                              common, blind[on], len(local))
            records.append(dict(year=year, week=int(s.week[j]), budget=n, **values))
    return pd.DataFrame(records)


def summary(df):
    def measure(d):
        v = d.drop(columns=["year", "week", "budget"]).mean().to_dict()
        return {**v, **decompose(v)}
    individual = {int(y): {int(n): measure(g) for n, g in f.groupby("budget")}
                  for y, f in df.groupby("year")}
    def combine(d):
        # Aggregate moments of the loss, before fitting the single oracle.
        by_year = d.groupby("year", as_index=False).mean()
        return measure(by_year)
    pooled = {int(n): combine(g) for n, g in df.groupby("budget")}
    twenty = df[df.budget == 20]
    def margins(row):
        names = (*CONTROL, "random_assignment", "uniform_mean", "oracle")
        return {k: row[k]-row["local"] for k in names} | {
            "hit_"+k: row["accuracy_local"]-row["accuracy_"+k] for k in CONTROL}
    drop = {}
    for key in ["year", ["year", "week"]]:
        variants = []
        for _, rows in twenty.groupby(key):
            if len(rows) < len(twenty):
                variants.append(margins(combine(twenty.drop(rows.index))))
        if variants:
            arr = pd.DataFrame(variants)
            drop[str(key)] = {k: [arr[k].min(), arr[k].max()] for k in arr}
    return dict(seasons=individual, pooled=pooled, removed=drop)


def verify(primary, check):
    errors = []
    for y, data in check["seasons"].items():
        for n, row in data["metrics"].items():
            own = primary["seasons"][int(y)][int(n)]
            errors.append(abs(own["shared"]-data["global_weight"][n]))
            errors.extend(abs(own[k]-v) for k, v in row.items())
    for n, row in check["pooled"].items():
        errors.extend(abs(primary["pooled"][int(n)][k]-v) for k, v in row.items())
    if len(errors) != 235 or not np.isfinite(errors).all() or max(errors) > 1e-10:
        raise ArithmeticError((len(errors), max(errors, default=None)))
    return dict(checks=len(errors), largest=max(errors))


def run(years):
    return {name: summary(pd.concat([fixtures(y, name) for y in years], ignore_index=True))
            for name in ["elo_prob1", "qbelo_prob1"]}


if __name__ == "__main__":
    from scripts.early_intake import ROOT
    result = run(DISCOVERY)
    audit = json.loads((ROOT / "check.json").read_text())
    result["audit"] = verify(result["elo_prob1"], audit)
    print(json.dumps(result, allow_nan=False, indent=2))
