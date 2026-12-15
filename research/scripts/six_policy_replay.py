"""Independent offline arithmetic check for the six-category policy export.

Prediction: the frozen analysis and this replay agree on every shared count
and metric. Hold only on exact counts and absolute differences <= 1e-10 for
all defined metrics, with identical missingness. No directional claim.

Run with a positional CSV path. Only the aggregate JSON goes to stdout.
All contrasts are first minus second in hits per allocated slot, and second
minus first in observed mean squared error. Each wave/category weighs equally.
"""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import defaultdict
from fractions import Fraction

POLICIES = ("hist", "base", "full", "raw", "swap", "bit")
PAIRS = [("full", other) for other in POLICIES if other != "full"] + [
    ("bit", "base"), ("raw", "base")
]


def read_panel(source):
    reader = csv.DictReader(source, strict=True)
    fields = ["wave", "cat", "u", "y", *POLICIES]
    if sorted(reader.fieldnames or []) != sorted(fields):
        raise ValueError("Expected CSV columns " + ",".join(fields))
    waves = defaultdict(lambda: [dict() for _ in range(6)])
    origins = {}
    for row in reader:
        try:
            if None in row or None in row.values():
                raise ValueError
            wave = row["wave"]
            if not re.fullmatch(r"[0-9]{4}(0[1-9]|1[0-2])", wave) or wave.startswith("0000"):
                raise ValueError
            cat, person = int(row["cat"]), int(row["u"])
            if not 0 <= cat < 6 or not re.fullmatch(r"[+-]?[0-9]+", row["u"]):
                raise ValueError
            y = None if not row["y"] else float(row["y"])
            scores = {p: float(row[p]) for p in POLICIES}
            if y not in (None, 0, 1) or not all(0 <= v <= 1 for v in scores.values()):
                raise ValueError
        except ValueError:
            raise ValueError(f"Invalid panel record at line {reader.line_num}") from None
        if origins.setdefault(person, wave) != wave:
            raise ValueError("Person occurs in multiple waves")
        cell = waves[wave][cat]
        if person in cell:
            raise ValueError("Duplicate person within cell")
        cell[person] = (y, scores)
    if not waves:
        raise ValueError("Empty panel")
    for cells in waves.values():
        # Each category has its own recent-nonbuyer risk set.
        if min(map(len, cells)) < 10:
            raise ValueError("Zero slots in cell")
    return waves


def bounds(weights, cell, slots):
    known = low = high = 0
    for person, weight in weights.items():
        y = cell[person][0]
        if y is None:
            low += min(0, weight)
            high += max(0, weight)
        elif y == 1:
            known += weight
    return dict(known=Fraction(known, slots), lower=Fraction(known + low, slots),
                upper=Fraction(known + high, slots))


def evaluate(cell):
    slots = len(cell) // 10
    ties = {u: hashlib.sha256(str(u).encode()).digest() for u in cell}
    selected = {}
    errors = {}
    observed = [u for u in cell if cell[u][0] is not None]
    for p in POLICIES:
        order = sorted(cell, key=lambda u: (-cell[u][1][p], ties[u]))
        selected[p] = set(order[:slots])
        errors[p] = math.fsum((cell[u][1][p] - cell[u][0]) ** 2 for u in observed)

    contrasts = {}
    for a, b in PAIRS:
        added = selected[a] - selected[b]
        removed = selected[b] - selected[a]
        weights = {**dict.fromkeys(added, 1), **dict.fromkeys(removed, -1)}
        contrasts[f"{a}-{b}"] = dict(
            **bounds(weights, cell, slots),
            changed=Fraction(len(added), slots),
            brier_gain=(errors[b] - errors[a]) / len(observed) if observed else None,
        )
    # Multiply by five to keep the common-completion weights integral.
    bit, full, base = (selected[p] for p in ("bit", "full", "base"))
    weights = {u: 5 * (u in bit) - 4 * (u in full) - (u in base)
               for u in bit | full | base}
    return len(observed), contrasts, bounds(weights, cell, 5 * slots)


def average(records):
    result = {}
    for key in records[0]:
        values = [record[key] for record in records]
        if None in values:
            result[key] = None
        else:
            total = math.fsum(values) if key == "brier_gain" else sum(values)
            result[key] = float(total / len(values))
    return result


def replay(source):
    waves = read_panel(source)
    rows = observed = slots = 0
    contrasts = defaultdict(list)
    retention = []
    for cells in waves.values():
        for cell in cells:
            count, metrics, margin = evaluate(cell)
            rows += len(cell)
            slots += len(cell) // 10
            observed += count
            retention.append(margin)
            for name, record in metrics.items():
                contrasts[name].append(record)
    return dict(waves=len(waves), cells=len(retention), rows=rows, observed=observed,
                slots=slots, contrasts={k: average(v) for k, v in contrasts.items()},
                retention=average(retention))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    with open(parser.parse_args().csv_path, encoding="utf-8-sig", newline="") as source:
        print(json.dumps(replay(source), sort_keys=True, allow_nan=False))
