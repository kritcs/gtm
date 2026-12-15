"""Blind validation of calculations for one binary answer per date/product.

Prediction: at 70% independent correctness, expected gain over the best fixed
choice is min(U,D) - 0.3*(U+D), where U and D sum positive and absolute
negative alternative-minus-old gaps. Strict improvement iff min(U,D) >
0.3*(U+D). Perfect gain is min(U,D). Hold iff all identities and synthetic
enumerations pass and primary counts and gains agree with the independent
analysis (absolute tolerance 1e-10). Otherwise flag failure and investigate.
No prediction about measured human accuracy or the observed distribution.
"""

import argparse
import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path


def loss_distribution(weights, correct_tenths):
    """Integer mass by hits lost to incorrect answers, with common denominator."""
    if correct_tenths not in (6, 7, 8):
        raise ValueError("use 6, 7 or 8 tenths")
    mass = {0: 1}
    for gap in weights:
        if gap <= 0:
            raise ValueError("exclude ties and use absolute gaps")
        updated = defaultdict(int)
        for lost, count in mass.items():
            updated[lost] += count * correct_tenths
            updated[lost + gap] += count * (10 - correct_tenths)
        mass = updated
    denominator = 10 ** len(weights)
    if sum(mass.values()) != denominator:
        raise ArithmeticError("probability mass mismatch")
    return dict(mass), denominator


def summarize(choices):
    """Each pair holds matched counts of hits for keeping and replacing."""
    old = sum(a for a, b in choices)
    alternative = sum(b for a, b in choices)
    perfect = sum(max(a, b) for a, b in choices)
    weights = [abs(a - b) for a, b in choices if a != b]
    fixed = max(old, alternative)
    margin = perfect - fixed
    expected = Fraction(sum(7 * max(a, b) + 3 * min(a, b) for a, b in choices), 10)
    result = dict(products=len(choices), unequal=len(weights), old=old,
                  alternative=alternative, signed_switch=alternative - old,
                  perfect_vs_keep=perfect - old, perfect_vs_fixed=margin,
                  expected70_vs_keep=expected - old, expected70_vs_fixed=expected - fixed)
    for p in (6, 7, 8):
        mass, total = loss_distribution(weights, p)
        mean_loss = Fraction(sum(loss * n for loss, n in mass.items()), total)
        if mean_loss != Fraction(10 - p, 10) * sum(weights):
            raise ArithmeticError("mean loss mismatch")
        if p == 7 and perfect - mean_loss != expected:
            raise ArithmeticError("expected gain mismatch")
        result[f"prob_positive_vs_fixed_{p}0"] = Fraction(
            sum(n for loss, n in mass.items() if loss < margin), total)
    return result


def parse_rows(rows):
    groups = defaultdict(dict)
    for i, row in enumerate(rows, 2):
        pairs = "offer" in row
        source = row["source"] if pairs else "audience"
        key = row["date"], row["product"]
        if not all(x and x.strip() for x in (*key, source)) or key in groups[source]:
            raise ValueError(f"missing or duplicate key at line {i}")

        def count(field):
            value = Fraction(row[field])
            if value.denominator != 1 or value < 0:
                raise ValueError(f"invalid {field} at line {i}")
            return int(value)

        old = count("old")
        new = count("offer" if pairs else "alternative")
        entering, lost = (count("W"), count("L")) if pairs else (count("entering"), count("lost"))
        if old - lost != new - entering or lost > old:
            raise ValueError(f"inconsistent hit counts at line {i}")
        if pairs:
            if (count("discordant"), count("gain_possible")) != (entering + lost > 0, entering > 0):
                raise ValueError(f"inconsistent indicators at line {i}")
        groups[source][key] = old, new
    if not groups:
        raise ValueError("no rows")
    return groups


def reports(groups):
    for source, rows in sorted(groups.items()):
        dates = defaultdict(list)
        for (date, _), pair in rows.items():
            dates[date].append(pair)
        overall = summarize(list(rows.values()))
        by_date = {date: summarize(pairs) for date, pairs in sorted(dates.items())}
        for field in ("products", "unequal", "old", "alternative", "perfect_vs_keep",
                      "expected70_vs_keep", "signed_switch"):
            if overall[field] != sum(r[field] for r in by_date.values()):
                raise ArithmeticError(f"date totals disagree for {field}")
        date_fixed = sum(max(r["old"], r["alternative"]) for r in by_date.values())
        adjustment = date_fixed - max(overall["old"], overall["alternative"])
        if adjustment < 0:
            raise ArithmeticError("date comparator below pooled comparator")
        overall["expected70_vs_date_fixed"] = overall["expected70_vs_fixed"] - adjustment
        overall["perfect_vs_date_fixed"] = overall["perfect_vs_fixed"] - adjustment
        yield source, "ALL", overall
        for date, result in by_date.items():
            yield source, date, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, nargs="+")
    for path in parser.parse_args().csv:
        with path.open(newline="") as stream:
            groups = parse_rows(csv.DictReader(stream))
        for source, date, result in reports(groups):
            print(path, source, date, *(f"{k}={float(v):.15g}" for k, v in result.items()))


if __name__ == "__main__":
    main()
