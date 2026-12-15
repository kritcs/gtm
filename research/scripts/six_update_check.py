"""Independent arithmetic audit for the six-category update experiment.

Prediction: the paired exchange replay agrees with joint ranking on swap
counts exactly and on mean per-slot changes and turnover to 1e-10.
Any mismatch fails the audit. See the lead registration for policy hypotheses.

Usage: python scripts/six_update_check.py PATH_TO_CSV
"""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from statistics import fmean

INCUMBENTS = ("hist", "base", "raw")
POLICIES = {"safe": "r", "simple": "avg"}
SCORES = (*INCUMBENTS, "full", "bit", "swap", "r", "avg")


def read_cells(stream):
    reader = csv.DictReader(stream)
    required = {"wave", "cat", "u", "y", *SCORES}
    fields = reader.fieldnames or []
    if len(fields) != len(set(fields)) or not required.issubset(fields):
        raise ValueError("missing or duplicate CSV columns")
    cells = defaultdict(dict)
    for row in reader:
        key = row["wave"], row["cat"]
        if not all(key) or None in row or None in row.values():
            raise ValueError(f"malformed row at line {reader.line_num}")
        u = int(row["u"])
        if u in cells[key]:
            raise ValueError(f"duplicate respondent at line {reader.line_num}")
        y = float(row["y"]) if row["y"] else None
        if y not in (None, 0, 1):
            raise ValueError(f"invalid outcome at line {reader.line_num}")
        scores = {name: float(row[name]) for name in SCORES}
        if any(not 0 <= p <= 1 for p in scores.values()):
            raise ValueError(f"invalid probability at line {reader.line_num}")
        digest = hashlib.sha256(str(u).encode("ascii")).digest()
        cells[key][u] = dict(scores, y=y, digest=digest)
    if not cells:
        raise ValueError("empty roster")
    for key, people in cells.items():
        if len(people) < 10:
            raise ValueError(f"zero quota for {key}")
        if len({person["avg"] for person in people.values()}) != 1:
            raise ValueError(f"nonconstant avg for {key}")
    return cells


def exchanges(ranked, k, response):
    """Return (promoted, displaced) pairs, in decreasing order of gain."""
    def upper(person):
        return 1 - person[response] * (1 - person["full"])

    def lower(person):
        return person[response] * person["full"]

    # Reverse a best-first ordering so that the largest tied digest goes first.
    weak = reversed(sorted(ranked[:k], key=lambda p: (-upper(p), p["digest"])))
    strong = sorted(ranked[k:], key=lambda p: (-lower(p), p["digest"]))
    for add, drop in zip(strong, weak):
        if lower(add) <= upper(drop):
            break  # All later gains are at most this one. Keep incumbents on ties.
        yield add, drop


def measure(pairs, k):
    delta = missing_add = missing_drop = swaps = 0
    for add, drop in pairs:
        delta += (add["y"] or 0) - (drop["y"] or 0)
        missing_add += add["y"] is None
        missing_drop += drop["y"] is None
        swaps += 1
    return ((delta - missing_drop) / k, delta / k, (delta + missing_add) / k,
            swaps / k, swaps)


def replay(stream):
    cells = read_cells(stream)
    result = {"cells": len(cells)}
    for arm in INCUMBENTS:
        totals = defaultdict(list)
        for people in cells.values():
            k = len(people) // 10
            ranked = sorted(people.values(), key=lambda p: (-p[arm], p["digest"]))
            for name, response in POLICIES.items():
                totals[name].append(measure(exchanges(ranked, k, response), k))
        result[arm] = {}
        for name, values in totals.items():
            lower, known, upper, turnover, swaps = zip(*values)
            result[arm][name] = dict(
                lower=fmean(lower), known=fmean(known), upper=fmean(upper),
                turnover=fmean(turnover), mean_swapped=fmean(swaps),
                no_swaps=swaps.count(0),
            )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    with open(parser.parse_args().csv_path, newline="", encoding="utf-8") as source:
        print(json.dumps(replay(source), sort_keys=True, allow_nan=False))
