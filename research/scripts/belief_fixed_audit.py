"""Registration 47 independent replication of the fixed-prefix development screen.

Prediction: every pooled count agrees exactly with the primary implementation
and both uniform expectations agree within 1e-9 at every budget. Any discrepancy
fails the replication and must be reconciled before interpreting the screen.
"""

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

SOURCES = ("p", "a", "stars", "system")


def audit(rows):
    groups = defaultdict(dict)
    for row in rows:
        group = groups[float(row["T"]), row["u"]]
        movie = row["i"]
        if movie in group:
            raise ValueError("Duplicate movie within a user and time")
        scores = {name: float(row[name]) for name in SOURCES}
        outcome = float(row["y"])
        if not all(map(math.isfinite, scores.values())) or outcome not in (0, 1):
            raise ValueError("Expected finite scores and a binary outcome")
        group[movie] = dict(scores, y=int(outcome))

    result = {}
    for budget in (1, 2, 4, 8):
        stats = result[str(budget)] = {"slots": 0, "decisions": 0}
        for source in SOURCES:
            stats[source] = dict(hits=0, covered=0, changed=0, gained=0, lost=0)
        expected_hits, expected_covered = [], []
        for group in groups.values():
            if len(group) < 2:
                continue
            order = sorted(group, key=lambda i: (-group[i]["p"], i))
            size = min(budget, len(order))
            stats["slots"] += size
            stats["decisions"] += 1
            fixed = sum(group[i]["y"] for i in order[:size - 1])
            pool = order[size - 1:]
            baseline = group[pool[0]]["y"]
            for source in SOURCES:
                # max keeps the first graph-ranked movie on a score tie.
                choice = max(pool, key=lambda i: group[i][source])
                last = group[choice]["y"]
                counts = stats[source]
                counts["hits"] += fixed + last
                counts["covered"] += int(fixed + last > 0)
                counts["changed"] += choice != pool[0]
                counts["gained"] += last > baseline
                counts["lost"] += last < baseline
            chance = sum(group[i]["y"] for i in pool) / len(pool)
            expected_hits.append(fixed + chance)
            expected_covered.append(1 if fixed else chance)
        stats["random"] = dict(hits=math.fsum(expected_hits), covered=math.fsum(expected_covered))
    return result


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "runs/field/belief_predictions.csv"
    with path.open(newline="", encoding="utf-8") as stream:
        print(json.dumps(audit(csv.DictReader(stream)), indent=2))
