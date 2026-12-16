"""62. Independent reconstruction of forecasts, without outcome scoring.

Predict identical eligible cases and exact equality of all seven probability
vectors with the main implementation. Any case or probability mismatch fails.
"""
import csv
import io
import json
import tarfile
from collections import defaultdict
from fractions import Fraction
from pathlib import Path


_ROOT = Path("runs/third/court")
_COLS = {
    "breyer": "brydir", "ginsburg": "gindir", "kennedy": "kendir",
    "oconnor": "ocondir", "rehnquist": "rehndir", "scalia": "scaldir",
    "souter": "soutdir", "stevens": "stevdir", "thomas": "thomdir",
}
_SIDES = ("liberal", "conser")


def _read(archive, name):
    with archive.extractfile("final/" + name) as member:
        with io.TextIOWrapper(member, encoding="latin1", newline="") as stream:
            yield from csv.DictReader(stream)


def _reference():
    directions = defaultdict(list)
    with tarfile.open(_ROOT / "final.tar.gz", "r:gz") as archive:
        for row in _read(archive, "final5.csv"):
            if row["term"] == "2002":
                directions[row["docket"].strip()].append(row["lctdir"])
        history = [row for row in _read(archive, "training.csv")
                   if row["term"] in {str(year) for year in range(1994, 2002)}
                   and row["lctdir"] in _SIDES]

    rates = {}
    for group in (*_SIDES, None):
        rates[group] = {}
        for name, col in _COLS.items():
            votes = [(row["lctdir"] == "liberal") == (row[col] == "1")
                     for row in history if row[col] in ("0", "1")
                     and (group is None or row["lctdir"] == group)]
            rates[group][name] = Fraction(1 + sum(votes), 2 + len(votes))
    return directions, rates


def replay():
    """Return exact probability lists in alphabetical justice order, by case ID."""
    directions, rates = _reference()
    output = {}
    for key, case in json.loads((_ROOT / "vectors.json").read_bytes()).items():
        machine, *panel, _ = case["votes"]
        experts = [ballot[0] for ballot in panel if ballot is not None]
        if not case["date"] or machine is None or len(experts) < 2:
            continue
        matches = directions[case["docket"].strip()]
        group = matches[0] if len(matches) == 1 and matches[0] in _SIDES else None
        r = rates[group]
        m = {j: Fraction(j in machine[0]) for j in _COLS}
        e = {j: Fraction(sum(j in rev for rev in experts), len(experts)) for j in _COLS}
        base = {j: (m[j] + r[j]) / 2 for j in _COLS}
        wrong = e.copy()
        for bit in (0, 1):
            peers = sorted((j for j in _COLS if m[j] == bit), key=lambda j: (r[j], j))
            for left, right in zip(peers[::2], peers[1::2]):
                wrong[left], wrong[right] = e[right], e[left]
        mean = sum(e.values()) / len(e)
        output[key] = {
            "M": list(m.values()), "R": list(r.values()), "B": list(base.values()),
            "E": list(e.values()), "C": [(base[j] + e[j]) / 2 for j in _COLS],
            "W": [(base[j] + wrong[j]) / 2 for j in _COLS],
            "flat": [(base[j] + mean) / 2 for j in _COLS],
        }
    return output
