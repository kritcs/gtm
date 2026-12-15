"""Independent replay of Individual vs rich B and the matched-answer revision.

Predict agreement with the primary scorer within 1e-10 for every metric.
Any discrepancy fails the audit. See results/six_purchase.md for the gate.
"""
import argparse
import json
from statistics import fmean

if __package__:
    from .six_update_check import exchanges, measure, read_cells
else:
    from six_update_check import exchanges, measure, read_cells

DATES = ("202312", "202404", "202408")
CELLS = {(date, str(cat)) for date in DATES for cat in range(6)}


def _contrasts(people):
    order = sorted(people, key=lambda u: (-people[u]["base"], people[u]["digest"]))
    k = len(order) // 10
    incumbent = set(order[:k])

    def revise(score):
        # Keep the B ranking and each person's r fixed in both exchange prefixes.
        ranked = [dict(people[u], u=u, full=people[u][score]) for u in order]
        selected = incumbent.copy()
        for add, drop in exchanges(ranked, k, "r"):
            selected.remove(drop["u"])
            selected.add(add["u"])
        return selected

    individual = revise("full")
    for name, reference in (("base", incumbent), ("swap", revise("swap"))):
        # Shared names cancel even if their reports are missing. Pair order
        # within the two differences cannot affect any of the four totals.
        pairs = ((people[a], people[b]) for a, b in
                 zip(individual - reference, reference - individual, strict=True))
        lower, known, upper, changed, _ = measure(pairs, k)
        yield name, dict(lower=lower, upper=upper, known=known, changed=changed)


def check(path):
    """Return equal-cell per-slot means and the worst date-deletion lower mean."""
    with open(path, newline="", encoding="utf-8") as source:
        cells = read_cells(source)
    if cells.keys() != CELLS:
        raise ValueError("expected exactly the 18 confirmation cells")
    scores = {key: dict(_contrasts(people)) for key, people in cells.items()}
    result = {}
    for name in ("base", "swap"):
        # Six categories per date, including unchanged decisions.
        means = {metric: fmean(cell[name][metric] for cell in scores.values())
                 for metric in ("lower", "upper", "known", "changed")}
        means["loo"] = min(
            fmean(cell[name]["lower"] for (date, _), cell in scores.items() if date != omit)
            for omit in DATES
        )
        result[name] = means
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    print(json.dumps(check(parser.parse_args().csv_path), sort_keys=True, allow_nan=False))
