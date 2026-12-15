"""Local two-list calculator. Synthetic validation only, no empirical prediction.

Proposed historical screen: predict perfect gains can exceed the agreed cost
against deployment and zero against the best fixed choice. Require both lower
endpoints strictly above their hurdles, stop if either upper cannot clear its
hurdle, otherwise defer. See docs/field-feasibility.md before registering.
python scripts/field_feasibility.py --example --cost 6 --value 60
"""
import argparse
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


EXAMPLE = [
    dict(id="a", eligible=120, slots=20, k_hits=0, k_unknown=1,
         r_hits=2, r_unknown=0, default="K", answer="R"),
    dict(id="b", eligible=130, slots=20, k_hits=1, k_unknown=0,
         r_hits=0, r_unknown=0, default="R", answer="pass"),
    dict(id="c", eligible=120, slots=20, k_hits=0, k_unknown=1,
         r_hits=0, r_unknown=1, default="R", answer="K"),
]
COUNTS = {"eligible", "slots", "k_hits", "r_hits", "k_unknown", "r_unknown"}
REQUIRED = COUNTS | {"default", "id"}
SIDES = ("K", "R")


def validate(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty JSON array")
    seen = set()
    for i, row in enumerate(rows, 1):
        error = f"row {i}: "
        if (not isinstance(row, dict) or not REQUIRED <= row.keys()
                or row.keys() - REQUIRED - {"answer"}):
            raise ValueError(error + "check aggregate fields")
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key.strip() != key or key in seen:
            raise ValueError(error + "expected a unique opaque id")
        seen.add(key)
        if any(type(row[c]) is not int or row[c] < 0 for c in COUNTS):
            raise ValueError(error + "counts must be nonnegative integers")
        if 2 * row["slots"] > row["eligible"]:
            raise ValueError(error + "exclusive groups exceed eligible pool")
        for side in ("k", "r"):
            if row[side + "_hits"] + row[side + "_unknown"] > row["slots"]:
                raise ValueError(error + "hits plus unknown exceed slots")
        if row["default"] not in SIDES:
            raise ValueError(error + "expected default K or R")
        if ("answer" in row) != ("answer" in rows[0]):
            raise ValueError(error + "supply answers for every decision or none")
        if "answer" in row and row["answer"] not in (*SIDES, "pass", "timeout"):
            raise ValueError(error + "expected K, R, pass or timeout")


def pooled_upper(gaps):
    """Maximize min(sum positive gaps, sum negative magnitudes) jointly."""
    pos = neg = 0
    ambiguous = []
    for lo, hi in gaps:
        if lo >= 0:
            pos += hi
        elif hi <= 0:
            neg -= lo
        else:
            ambiguous.append((hi, -lo))
    # For each attainable positive total retain the largest negative magnitude.
    # Interior choices are dominated by the endpoint of the same sign.
    states = {pos: neg}
    for plus, minus in ambiguous:
        new = {}
        for p, n in states.items():
            new[p] = max(new.get(p, 0), n + minus)
            new[p + plus] = max(new.get(p + plus, 0), n)
        states = new
    return max(min(p, n) for p, n in states.items())


def bounds(gaps, deployment, actions=None):
    """gaps are inclusive intervals for R minus K. None means perfect foresight."""
    out = {}
    for label, baseline in (("deployment", deployment), ("K", "K" * len(gaps)),
                            ("R", "R" * len(gaps))):
        low = high = 0
        for i, ((lo, hi), base) in enumerate(zip(gaps, baseline, strict=True)):
            if base == "R":
                lo, hi = -hi, -lo
            if actions is None:
                lo, hi = max(0, lo), max(0, hi)
            elif actions[i] == base:
                continue
            low += lo
            high += hi
        out[label] = [low, high]
    # For fixed actions the two gains involve disjoint sets of decisions.
    out["best_fixed"] = [min(out["K"][j], out["R"][j]) for j in (0, 1)]
    if actions is None:
        out["best_fixed"][1] = pooled_upper(gaps)
    return out


def amount(x):
    try:
        return Fraction(Decimal(str(x)))
    except (ArithmeticError, ValueError) as exc:
        raise ValueError("expected a finite decimal amount") from exc


def evaluate(rows, *, fallback="deployment", cost=None, value=None):
    validate(rows)
    if fallback not in (*SIDES, "deployment"):
        raise ValueError("invalid fallback")
    if (cost is None) != (value is None):
        raise ValueError("supply both cost per question and value per hit")
    n = len(rows)
    report = dict(questions=n, exclusive_slots_per_side=sum(r["slots"] for r in rows),
                  unknown_K=sum(r["k_unknown"] for r in rows),
                  unknown_R=sum(r["r_unknown"] for r in rows))
    gaps = [(r["r_hits"] - r["k_hits"] - r["k_unknown"],
             r["r_hits"] - r["k_hits"] + r["r_unknown"]) for r in rows]
    deployment = [r["default"] for r in rows]
    policies = {"perfect": bounds(gaps, deployment)}
    if "answer" in rows[0]:
        answers = [r["answer"] for r in rows]
        actions = [a if a in SIDES else d if fallback == "deployment" else fallback
                   for a, d in zip(answers, deployment)]
        changes = [r["slots"] for r, a in zip(rows, actions) if r["default"] != a]
        report.update(fallback=fallback, passes=answers.count("pass"),
                      timeouts=answers.count("timeout"), switches=len(changes),
                      displaced_slots=sum(changes))
        policies["actual"] = bounds(gaps, deployment, actions)
    if cost is not None:
        cost, value = amount(cost), amount(value)
        if cost < 0 or value <= 0:
            raise ValueError("cost must be nonnegative and value positive")
        report.update(cost_per_question=str(cost), value_per_hit=str(value),
                      total_cost=str(cost * n), break_even_hits_per_question=str(cost / value),
                      minimum_total_hits_for_profit=(cost * n) // value + 1)
    for policy, gains in policies.items():
        result = dict(incremental_hits=gains,
                      hits_per_question={k: [x / n for x in v] for k, v in gains.items()})
        if cost is not None:
            net = [x * value - cost * n for x in gains["deployment"]]
            result["net_vs_deployment"] = [str(x) for x in net]
            result["strict_profit_vs_deployment"] = (
                "all" if net[0] > 0 else "none" if net[1] <= 0 else "some")
        report[policy] = result
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="local JSON array of aggregate rows")
    source.add_argument("--example", action="store_true", help="synthetic demonstration only")
    parser.add_argument("--fallback", choices=(*SIDES, "deployment"), default="deployment")
    parser.add_argument("--cost", help="incremental cost per scheduled question")
    parser.add_argument("--value", help="value of one net extra correctly listed buyer")
    args = parser.parse_args()
    try:
        rows = EXAMPLE if args.example else json.loads(args.input.read_text(encoding="utf-8"))
        report = evaluate(rows, fallback=args.fallback, cost=args.cost, value=args.value)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(dict(synthetic_example=args.example, **report), indent=2))


if __name__ == "__main__":
    main()
