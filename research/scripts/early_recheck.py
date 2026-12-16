"""Independent registered 2022 check at 20 prior outcomes.

Predict agreement within absolute 1e-10 with the primary implementation for
all requested game-averaged Brier scores, side accuracies, T and C for both
pregame references. Any discrepancy above 1e-10 fails the check. Print only
aggregates. From research/ use .venv/bin/python -m scripts.early_recheck
after registration is published.
"""
import csv
from datetime import date
import json
from math import fsum
from unittest.mock import patch

import numpy as np

from scripts import early_audit as audit


PANEL_SHA = "9e2ab23b4a157e8849614d972dd41d4af3761a72611068eb08beff1f57ebc573"
REFERENCES = ("elo_prob1", "qbelo_prob1")


def calendars():
    by_ref = {name: [] for name in REFERENCES}
    with audit.verified("elo", audit.ELO_SHA) as src:
        for row in csv.DictReader(src):
            if row["season"] != "2022" or row["playoff"].strip():
                continue
            margin = float(row["score1"]) - float(row["score2"])
            y = .5 if margin == 0 else float(margin > 0)
            key = (date.fromisoformat(row["date"]), row["team1"], row["team2"])
            for name in REFERENCES:
                by_ref[name].append((*key, float(row[name]), y))
    return {key: sorted(rows) for key, rows in by_ref.items()}


def game(b, y, people, h, global_weight, learned, blind):
    x = h-b
    w = learned[people]
    v = blind[people]
    forecasts = {
        "B": b,
        "H": h,
        "half": .5*(b+h),
        "global": b + global_weight*x,
        "local": b + w*x,
        "blind": b + v*x,
        "quarter": b + (.75*v + .25*w)*x,
        "uniform_mean": b + w.mean()*x,
    }
    values = {name: float(np.mean(np.square(p-y))) for name, p in forecasts.items()}
    # For a random assignment the receiver's first two weight moments
    # are the empirical moments over all active respondents, including self.
    values["random_assignment"] = float(
        (b-y)**2 + 2*(b-y)*x.mean()*w.mean() + np.mean(x*x)*np.mean(w*w)
    )
    for name in ("local", "blind", "quarter"):
        values["accuracy_"+name] = audit.pick_accuracy(forecasts[name], y)
    move = forecasts["local"] - forecasts["blind"]
    values["T"] = float(2*np.mean(move*(y-forecasts["blind"])))
    values["C"] = float(np.mean(move**2))
    return values


def evaluate(calendar):
    with patch.dict(audit.SEASONS, {2022: PANEL_SHA}, clear=True):
        b, y, answers, later = audit.collect(2022, calendar)
    if answers.shape[0] != 20:
        raise ValueError("expected twenty early games")
    residuals = answers - b[:, None]
    q = .25 + np.einsum("ij,ij->j", residuals, residuals)
    numerator = .125 + np.einsum("ij,i->j", residuals, y-b)
    learned = np.clip(numerator/q, 0., 1.)
    blind = .125/q
    shared = min(1., max(0., fsum(numerator)/fsum(q)))
    report = audit.average([game(*g, shared, learned, blind) for g in later])
    for name, step in (("local", 1.), ("quarter", .25)):
        expected = report["blind"] - step*report["T"] + step**2*report["C"]
        if abs(report[name]-expected) > 1e-10:
            raise ArithmeticError("step decomposition failed")
    return report


if __name__ == "__main__":
    print(json.dumps({k: evaluate(v) for k, v in calendars().items()},
                     indent=2, allow_nan=False))
