"""Independent registered arithmetic check, 2018, 2019 and 2021 only.

Predict all aggregate held-out Brier scores, active-weight reassignment
expectations, first and second moments, and three side-choice accuracies
match the primary scorer within absolute 1e-10. Any mismatch fails.
Cohort requires the first twenty common games, even at smaller budgets.
No predictions or identifiers leave the process. No use of 2022 ballots.
Run from research/ with .venv/bin/python -m scripts.early_audit.
"""
from array import array
import csv
import datetime
from hashlib import file_digest
import json
from math import fsum
from pathlib import Path

import numpy as np


HERE = Path("runs/early")
SEASONS = {
    2018: "f4a6e2add22bf90316ce7a4b6c3e82e962aba5bddf852c18120f318a57a2903c",
    2019: "a5d78ab7015c24c6214c117a4bc6c810920768c95ecc20fd7e881f5f0de69b8c",
    2021: "62b38b9cd7c31a76e28bef0a94f2b00bfa393d4b633ccfea69a7cbf07cf94140",
}
ELO_SHA = "8f6831ac223de245b612044601bc369a6b222a808cb55e737939504118525733"
BUDGETS = (0, 1, 5, 10, 20)


def verified(name, sha):
    path = HERE / (name + ".csv")
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError("wrong input release")
    return path.open("r", encoding="utf-8-sig", newline="")


def games():
    # Seasonal clocks derived from dates rather than panel order.
    keep = {str(y): [] for y in SEASONS}
    with verified("elo", ELO_SHA) as f:
        for r in csv.DictReader(f):
            if r["season"] not in keep or r["playoff"].strip():
                continue
            home, away = float(r["score1"]), float(r["score2"])
            result = 1.0 if home > away else (0.0 if home < away else 0.5)
            when = datetime.date.fromisoformat(r["date"])
            keep[r["season"]].append((when, r["team1"], r["team2"],
                                      float(r["elo_prob1"]), result))
    return {int(y): sorted(g) for y, g in keep.items()}


def collect(year, calendar):
    day0 = calendar[0][0]
    schedule = {}
    for day, home, away, b, y in calendar:
        block = (day - day0).days // 7 + 1
        if block <= 16:
            key = block, home, away
            if key in schedule or not 0 <= b <= 1:
                raise ValueError("fixture or probability")
            schedule[key] = b, y
    early = list(schedule)[:20]
    later = [k for k in schedule if 6 <= k[0] <= 16]
    if early[-1][0] > 4 or {k[0] for k in later} != set(range(6, 17)):
        raise ValueError("eligibility clock")
    supports = {k: {} for k in early}
    future = {k: (array("I"), array("d")) for k in later}
    index = {}
    with verified("panel"+str(year), SEASONS[year]) as f:
        stream = csv.reader(f)
        header = next(stream)
        wi, ai, bi, ui, pi = map(header.index,
                                 ("week", "team1", "team2", "user_id", "user_prob"))
        for r in stream:
            wk = int(r[wi])
            if not 1 <= wk <= 16:
                continue
            key = wk, r[ai], r[bi]
            if key not in schedule:
                raise ValueError("unjoined fixture")
            if key not in supports and key not in future:
                continue
            h = float(r[pi])
            if not r[ui].strip() or not 0 <= h <= 1:
                raise ValueError("ballot")
            person = index.setdefault(r[ui], len(index))
            if key in supports:
                if person in supports[key]:
                    raise ValueError("duplicate support ballot")
                supports[key][person] = h
            else:
                future[key][0].append(person)
                future[key][1].append(h)
    ids = sorted(set.intersection(*(set(g) for g in supports.values())))
    if len(ids) < 500:
        raise ValueError("cohort too small")
    lookup = np.full(len(index), -1, dtype=np.int64)
    lookup[ids] = np.arange(len(ids))
    b0, y0 = np.asarray([schedule[k] for k in early]).T
    panel = np.asarray([[supports[k][i] for i in ids] for k in early])
    active = []
    for game, (u, h) in future.items():
        positions = lookup[np.frombuffer(u, dtype=np.uint32)]
        take = positions >= 0
        current = positions[take]
        if len(current) < 100 or np.unique(current).size != len(current):
            raise ValueError("test roster")
        active.append((*schedule[game], current, np.frombuffer(h, dtype=np.float64)[take]))
    return b0, y0, panel, active


def pick_accuracy(forecast, result):
    # A side draw earns one half regardless of the recorded outcome.
    if result == .5:
        return .5
    margin = (np.asarray(forecast) - .5) * (2*result - 1)
    return float(np.mean((margin > 1.e-12) + .5*(np.abs(margin) <= 1.e-12)))


def one_game(b, y, ids, h, weights, common):
    person_weight = weights[ids]
    x = h - b
    pooled = b + common*x
    fitted = b + person_weight*x
    # Under a uniform permutation every receiving row draws the same
    # empirical weight distribution. This computes E[loss] rather than
    # loss(E[prediction]), retaining the variance term at each receiver.
    reassigned = ((b + np.mean(person_weight)*x - y)**2
                  + np.var(person_weight, ddof=0)*x**2)
    return {
        "B": (y-b)**2, "H": np.mean((y-h)**2),
        "half": np.mean((y-(b+h)*.5)**2),
        "global": np.mean((y-pooled)**2), "local": np.mean((y-fitted)**2),
        "random_assignment": np.mean(reassigned),
        "Ex2": np.mean(x*x), "ExYminusB": np.mean(x*(y-b)),
        "accuracy_local": pick_accuracy(fitted, y),
        "accuracy_B": pick_accuracy(b, y),
        "accuracy_global": pick_accuracy(pooled, y),
    }


def average(rows):
    return {k: fsum(r[k] for r in rows)/len(rows) for k in rows[0]}


def season(year, calendar):
    b, y, answers, active = collect(year, calendar)
    metrics, common = {}, {}
    for n in BUDGETS:
        diff = answers[:n] - b[:n, None]
        numerator = .125 + np.sum(diff * (y[:n]-b[:n])[:, None], axis=0)
        denominator = .25 + np.sum(diff**2, axis=0)
        w = np.minimum(1., np.maximum(0., numerator/denominator))
        pooled = max(0., min(1., fsum(numerator)/fsum(denominator)))
        common[n] = pooled
        metrics[n] = average([one_game(*g, w, pooled) for g in active])
    return dict(fixtures=len(active), eligible=answers.shape[1],
                global_weight=common, metrics=metrics)


def main():
    seasons = {y: season(y, cal) for y, cal in games().items()}
    pooled = {n: average([report["metrics"][n] for report in seasons.values()])
              for n in BUDGETS}
    print(json.dumps(dict(seasons=seasons, pooled=pooled),
                     sort_keys=True, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
