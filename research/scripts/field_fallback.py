"""Registration 37, development, 2026-12-15. See results/field_sprint.md.

For EACH source predict F1 follow with historical ties <= history alone,
F2 follow <= better fixed side, F3 follow <= matched other decisions.
Each holds iff its pooled inequality holds. Advance only if all three fail,
agreement exceeds disagreement, signed transfer is positive and every first-only
and date-deletion check also clears all three hurdles. Empty checks fail.
Freeze before real scoring. No fitting, cross-source pooling or significance test.
"""

import csv
import json
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1] / "runs/field"
HEADER = "source,date,product,K0,R0,K1,R1".split(",")


class Row(NamedTuple):
    day: date
    product: str
    k0: int
    r0: int
    k1: int
    r1: int


def read_panel(path, sources):
    panels = defaultdict(list)
    seen = set()
    with path.open(newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != HEADER:
            raise ValueError(f"{path}: invalid header")
        for source, stamp, product, *counts in reader:
            day = date.fromisoformat(stamp)
            key = source, day, product
            if (source not in sources or day.isoformat() != stamp or key in seen
                    or not product.strip() or product.strip() != product
                    or len(counts) != 4 or not all(c.isascii() and c.isdecimal() for c in counts)):
                raise ValueError(f"{path}: invalid or duplicate row {reader.line_num}")
            seen.add(key)
            row = Row(day, product, *map(int, counts))
            if row.k0 + row.k1 > 20 or row.r0 + row.r1 > 20:
                raise ValueError(f"{path}: exceeds 20 first hits per side")
            panels[source].append(row)
    if set(panels) != set(sources):
        raise ValueError(f"{path}: missing source")
    return panels


def score_date(rows, net):
    """Net is the completed historical late R minus K total, frozen at origin."""
    out = Counter()
    strata = defaultdict(list)
    for row in rows:
        strata[row.k0 + row.r0].append(row)
    for group in strata.values():
        actions = [int(r.r0 > r.k0 or (r.r0 == r.k0 and net > 0)) for r in group]
        switches, n = sum(actions), len(group)
        for r, action in zip(group, actions, strict=True):
            s = (r.r0 > r.k0) - (r.r0 < r.k0)
            d = r.r1 - r.k1
            # Expected action over uniformly chosen distinct donors.
            other = Fraction(switches - action, n - 1) if n > 1 else Fraction(action)
            out.update(dict(
                rows=1, K0=r.k0, R0=r.r0, K=r.k1, R=r.r1,
                ties=int(s == 0), tie_net=d * (s == 0),
                agree=int(s*d > 0), disagree=int(s*d < 0), transfer=s*d,
                late_nonzero=int(d != 0), follow_R=action,
                overridden=int(action != (net > 0)),
                gain_rows=int((action - (net > 0))*d > 0),
                loss_rows=int((action - (net > 0))*d < 0),
                history=r.k1 + (net > 0)*d, follow=r.k1 + action*d,
                tie_K=r.k1 + (s > 0)*d, tie_R=r.k1 + (s >= 0)*d,
                matched=r.k1 + other*d, singleton=int(n == 1),
                mixed=int(0 < switches < n), mixed_nonzero=int(0 < switches < n and d != 0),
            ))
    return out


def summary(totals):
    t = dict(totals)
    t["tie_coin"] = Fraction(t["tie_K"] + t["tie_R"], 2)
    t["sign_net"] = t["agree"] - t["disagree"]
    t["best_fixed"] = max(t["K"], t["R"])
    for name in ("K", "R", "best_fixed", "history", "matched", "tie_K", "tie_R", "tie_coin"):
        t["vs_" + name] = t["follow"] - t[name]
    t["margin"] = min(t["vs_best_fixed"], t["vs_history"], t["vs_matched"])
    return t


def replay(blocks):
    totals = Counter()
    scores = {}
    for day in sorted(blocks):
        net = sum(t["R"] - t["K"] for prev, t in scores.items() if (day - prev).days >= 28)
        current = score_date(blocks[day], net)
        totals.update(current)
        scores[day] = dict(summary(current), prior_net=net, fallback="R" if net > 0 else "K")
    return summary(totals), {d.isoformat(): t for d, t in scores.items()}


def analyze(rows):
    blocks, first = defaultdict(list), defaultdict(list)
    products = Counter()
    for row in sorted(rows):
        blocks[row.day].append(row)
        if not products[row.product]:
            first[row.day].append(row)
        products[row.product] += 1
    pooled, timeline = replay(blocks)
    unique, _ = replay(first)
    deletions = {}
    for day in sorted(blocks):
        rest = {d: block for d, block in blocks.items() if d != day}
        if not rest:
            deletions[day.isoformat()] = None
            continue
        rerun, _ = replay(rest)
        original = timeline[day.isoformat()]
        # Remove that date's scores only, preserving subsequent historical choices.
        fixed = {key: pooled[key] - original[key] for key in ("vs_history", "vs_K", "vs_R", "vs_matched")}
        deletions[day.isoformat()] = dict(frozen=fixed, replay=rerun)
    predictions = dict(F1=pooled["vs_history"] <= 0, F2=pooled["vs_best_fixed"] <= 0,
                       F3=pooled["vs_matched"] <= 0)
    stable = all(check is not None and min(check["frozen"].values()) > 0
                 and check["replay"]["margin"] > 0 for check in deletions.values())
    advance = (not any(predictions.values()) and pooled["sign_net"] > 0
               and pooled["transfer"] > 0 and unique["margin"] > 0 and stable)
    return dict(pooled=pooled, by_date=timeline, products=len(products),
                repeat_products=sum(n > 1 for n in products.values()),
                repeat_rows=len(rows)-len(products), first_only=unique,
                omit_date=deletions, holds=predictions, advance=advance)


def main():
    panels = {}
    for file, sources in [("movies", {"movies"}), ("ml100k", {"ml100k"}),
                          ("retail", {"nearby", "tower"})]:
        panels.update(read_panel(ROOT / f"{file}.csv", sources))
    def incumbent(source):
        return {(r.day, r.product, r.k0, r.k1) for r in panels[source]}
    if incumbent("nearby") != incumbent("tower"):
        raise ValueError("retail incumbent mismatch")
    print(json.dumps({s: analyze(rows) for s, rows in panels.items()},
                     sort_keys=True, indent=2, default=float, allow_nan=False))


if __name__ == "__main__":
    main()
