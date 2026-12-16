"""68. Held-out 2022. Expect both references to repeat the positive gain
over random reassignment, negative gain over the active mean and blind
control, and positive initial slope but excessive update. Predict quarter
beats full but fails to beat blind in both loss and decisions robustly.
All paired directions and exact falsifiers in results/early_trust.md.
Independent audit of 28 numbers required to 1e-10. No use of this season
to choose an update amount. No independent outcome assumption per ballot.
"""
import json
import numpy as np
import pandas as pd
from scripts.early_intake import gate, read, ROOT
from scripts.early_trust import train, side, evaluate, decompose


def path(base, h, y, w, blind):
    anchor = base + blind*(h-base)
    move = (w-blind)*(h-base)
    return {"T": 2*np.mean(move*(y-anchor)), "C": np.mean(move**2),
            "quarter": np.mean((y-anchor-.25*move)**2),
            "accuracy_quarter": 1-y + (2*y-1)*side(anchor+.25*move).mean(),
            "switch_quarter_blind": abs(side(anchor+.25*move)-side(anchor)).mean(),
            "switch_local_blind": abs(side(anchor+move)-side(anchor)).mean(),
            "variance_tax": np.var(w)*np.mean((h-base)**2)}


def contrasts(row):
    t, c = row["T"], row["C"]
    optimum = float(np.clip(t/(2*c), 0., 1.)) if c else 0.
    if (abs(row["blind"]-row["local"]-t+c) > 1e-11 or
        abs(row["blind"]-row["quarter"]-.25*t+.0625*c) > 1e-11 or
        abs(row["random_assignment"]-row["uniform_mean"]-row["variance_tax"]) > 1e-11):
        raise ArithmeticError("loss path")
    return {"random_gain": row["random_assignment"]-row["local"],
            "mean_gain": row["uniform_mean"]-row["local"],
            "blind_gain": row["blind"]-row["local"],
            "quarter_over_full": row["local"]-row["quarter"],
            "quarter_over_blind": row["blind"]-row["quarter"],
            "quarter_hits_over_blind": row["accuracy_quarter"]-row["accuracy_blind"],
            "slope": t, "path_cost": c, "oracle_fraction": optimum,
            "max_gain_vs_blind": optimum*(t-optimum*c)}


def stats(frame):
    avg = frame.drop(columns="week").mean().to_dict()
    omitted = pd.DataFrame([contrasts(frame[frame.week != week].drop(columns="week").mean())
                            for week in sorted(frame.week.unique())])
    return {**avg, **decompose(avg), **contrasts(avg),
            "omit": {k:[v.min(), v.max()] for k, v in omitted.items()}}


def replay():
    meta, s, p = gate(*read(2022))
    if not all(meta["gates"]):
        raise ValueError("2022 admission")
    out = {}
    answers = p.pivot(index="user_id", columns="fixture", values="user_prob").reindex(
        columns=s.fixture).to_numpy(dtype=float)
    for model in ("elo_prob1", "qbelo_prob1"):
        b, y = s[model].to_numpy(), s.y.to_numpy()
        w, g, z = train(answers[:, :20], b[:20], y[:20], 20)
        games = []
        for j in s.loc[s.week >= 6, "fixture"]:
            active = np.isfinite(answers[:, j])
            h = answers[active, j]
            row = evaluate(h, b[j], y[j], w[active], g, z[active], len(w))
            row.update(path(b[j], h, y[j], w[active], z[active]))
            contrasts(row)
            games.append(dict(week=int(s.week[j]), **row))
        out[model] = stats(pd.DataFrame(games))
    return out


def decisions(rows):
    eps = 1e-12
    both = list(rows.values())
    robust = ("quarter_over_blind", "quarter_hits_over_blind")
    return dict(R1=all(r["random_gain"] > eps for r in both),
                R2=all(r["mean_gain"] < -eps for r in both),
                R3=all(r["blind_gain"] < -eps for r in both),
                R4=all(r["T"] > eps and r["C"]-r["T"] > eps for r in both),
                R5=all(r["quarter_over_full"] > eps for r in both),
                R6=not all(min(r[k], r["omit"][k][0]) > eps for r in both for k in robust))


if __name__ == "__main__":
    out = replay()
    check = json.loads((ROOT/"recheck.json").read_text())
    errors = [abs(out[model][k]-v) for model, metrics in check.items() for k, v in metrics.items()]
    if len(errors) != 28 or not np.isfinite(errors).all() or max(errors) > 1e-10:
        raise ArithmeticError((len(errors), max(errors, default=None)))
    print(json.dumps(dict(scores=out, gates=decisions(out), audit_max=max(errors)),
                     allow_nan=False, indent=2))
