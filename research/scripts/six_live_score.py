"""49. Offline scoring of the prespecified HN interaction proxy.

Pool hit counts over frozen cohorts at equal within-cohort capacity. H1/H2
hold for strictly positive score minus recent/metadata. H3/H4 hold for
nonpositive score minus feed and strata minus expected matched allocation,
respectively. Fail if every completion contradicts the prediction, unresolved
if completions disagree or there are no decisions. A missing freeze supplies
no population or decisions. A missing outcome file leaves every label unknown.
Cohort and leave-one-cohort-out summaries are descriptive sensitivity checks.
No independence assumption, tuning, refits or network requests.

Run python scripts/six_live_score.py. Rational counts are JSON integers or
exact "numerator/denominator" strings. A linked digest checks byte consistency
with follow-up, not independent proof of when the freeze was written.
"""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
import re

if __package__:
    from .six_live import ROOT, TIMES
else:
    from six_live import ROOT, TIMES


COMPARISONS = {
    "H1": ("score", "recent", ">0"),
    "H2": ("score", "meta", ">0"),
    "H3": ("score", "feed", "<=0"),
    "H4": ("strata", "matched", "<=0"),
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unique_object(pairs):
    result = dict(pairs)
    check(len(result) == len(pairs), "duplicate JSON key")
    return result


def integer(value):
    return type(value) is int


def reconstruct(doc, T):
    """Validate pre-cutoff records and reproduce ordered choices independently."""
    rows, start, sealed = doc["rows"], doc["start"], doc["sealed"]
    check(integer(doc["T"]) and doc["T"] == T and integer(start) and integer(sealed)
          and T - 300 <= start < T - 30 and start <= sealed < T, "freeze timing")
    check(isinstance(rows, list), "invalid rows")
    for name in ("feed_size", "rank_size", "attempted", "missing", "errors", "old_streak"):
        check(integer(doc[name]) and doc[name] >= 0, "invalid capture counts")
    check(doc["rank_size"] and doc["feed_size"] and
          len(rows) + doc["missing"] <= doc["attempted"] <= min(180, doc["feed_size"]),
          "inconsistent capture counts")
    ranks = set()
    ids = set()
    for r in rows:
        check(all(integer(r[k]) for k in ("id", "t", "at", "kind", "score", "rank", "band")),
              "invalid row type")
        check(r["id"] not in ids, "duplicate item")
        ids.add(r["id"])
        check(T - 3900 <= r["t"] < T - 2100 and start <= r["at"] <= sealed, "row timing")
        check(r["kind"] in range(3) and re.fullmatch("[0-9a-f]{64}", r["author"]), "invalid metadata")
        rank = r["rank"]
        if rank != 501:
            check(1 <= rank <= min(500, doc["rank_size"]) and rank not in ranks, "invalid feed rank")
            ranks.add(rank)
        check(r["band"] == next(i for i, cap in enumerate((30, 100, 300, 500, 501))
                                if rank <= cap), "invalid band")

    # Stable sorts carry forward the registered tie breakers.
    recent = sorted(rows, key=lambda r: (-r["t"], r["id"]))
    meta = sorted(recent, key=lambda r: r["kind"])
    orders = dict(recent=recent, meta=meta, score=sorted(meta, key=lambda r: -r["score"]),
                  feed=sorted(meta, key=lambda r: r["rank"]),
                  strata=sorted(recent, key=lambda r: (r["band"], r["kind"], -r["score"], r["rank"])))
    k = (len(rows) + 4) // 5
    check(doc["actions"].keys() == orders.keys(), "incorrect policies")
    chosen = {}
    for name, order in orders.items():
        action = doc["actions"][name]
        check(isinstance(action, list) and all(map(integer, action))
              and action == [r["id"] for r in order[:k]], "ranking or capacity mismatch")
        chosen[name] = set(action)
    return chosen


def labels_for(outcome, T, blob, ids):
    check(outcome["freeze_sha256"] == sha256(blob).hexdigest(), "freeze digest mismatch")
    start, end = outcome["start"], outcome["end"]
    check(integer(outcome["T"]) and outcome["T"] == T and integer(start) and integer(end)
          and T + 7200 <= start < T + 7680 and start <= end, "outcome timing")
    check(integer(outcome["errors"]) and outcome["errors"] >= 0 and isinstance(outcome["labels"], list),
          "invalid outcome metadata")
    labels = {}
    reasons = {0: ("none",), 1: ("visible",), None: ("incomplete", "story", "structure")}
    for label in outcome["labels"]:
        i, y = label["id"], label["y"]
        check(integer(i) and i not in labels and i in ids, "invalid label key")
        check((y is None or integer(y) and y in (0, 1)) and label["reason"] in reasons[y],
              "invalid label")
        check(type(label.get("gap", False)) is bool, "invalid gap")
        labels[i] = y
    check(labels.keys() == ids, "incomplete label keys")
    return labels


@dataclass
class Decision:
    y: int | None
    weights: dict


def decisions(rows, chosen, labels):
    cells = [(r["band"], r["kind"]) for r in rows]
    sizes = Counter(cells)
    quotas = Counter(c for c, r in zip(cells, rows) if r["id"] in chosen["strata"])
    for cell, row in zip(cells, rows):
        i = row["id"]
        weights = {p: int(i in selection) for p, selection in chosen.items()}
        weights["matched"] = Fraction(quotas[cell], sizes[cell])
        yield Decision(labels[i], weights)


def summarize(items):
    """Each unknown binary label contributes once via its signed coefficient."""
    out = dict(n=len(items), known_hits=sum(x.y == 1 for x in items),
               unknown=sum(x.y is None for x in items), hits={}, contrasts={})
    for policy in ("recent", "meta", "score", "feed", "strata", "matched"):
        known = sum(x.weights[policy] for x in items if x.y == 1)
        unknown = sum(x.weights[policy] for x in items if x.y is None)
        out["hits"][policy] = [known, known + unknown]
    out["slots"] = sum(x.weights["score"] for x in items)
    for name, (left, right, rule) in COMPARISONS.items():
        changes = gains = losses = unknown_left = unknown_right = 0
        for x in items:
            d = x.weights[left] - x.weights[right]
            changes += max(d, 0)
            if x.y == 1:
                gains += max(d, 0)
                losses += max(-d, 0)
            elif x.y is None:
                unknown_left += max(d, 0)
                unknown_right += max(-d, 0)
        lo = gains - losses - unknown_right
        hi = gains - losses + unknown_left
        verdict = "unresolved"
        if items and (lo > 0 or hi <= 0):
            verdict = "hold" if (lo > 0) == (rule == ">0") else "fail"
        out["contrasts"][name] = dict(left=left, right=right, rule=rule,
            changes=changes, known_gains=gains, known_losses=losses, bounds=[lo, hi], verdict=verdict)
    return out


def evaluate(root=ROOT, times=TIMES):
    cohorts, groups, seen = {}, {}, set()
    missing_freezes, missing_outcomes = [], []
    for T in times:
        freeze = root / f"{T}.freeze.json"
        outcome = root / f"{T}.outcome.json"
        if not freeze.exists():
            check(not outcome.exists(), "outcome without freeze")
            missing_freezes.append(T)
            continue
        blob = freeze.read_bytes()
        doc = json.loads(blob, object_pairs_hook=unique_object)
        chosen = reconstruct(doc, T)
        ids = {r["id"] for r in doc["rows"]}
        check(seen.isdisjoint(ids), "item repeated across cohorts")
        seen.update(ids)
        audit = {k: doc[k] for k in ("attempted", "missing", "errors", "old_streak", "feed_size", "rank_size")}
        audit.update(capture_start_before_origin=T-doc["start"], sealed_before_origin=T-doc["sealed"])
        if outcome.exists():
            result = json.loads(outcome.read_bytes(), object_pairs_hook=unique_object)
            labels = labels_for(result, T, blob, ids)
            audit.update(digest_checked=True, outcome_errors=result["errors"],
                         start_after_horizon=result["start"] - T - 7200,
                         end_after_horizon=result["end"] - T - 7200,
                         end_overrun_seconds=max(0, result["end"] - T - 7680),
                         gap_flags=sum(x.get("gap", False) for x in result["labels"]),
                         reasons=Counter(x["reason"] for x in result["labels"]))
        else:
            missing_outcomes.append(T)
            labels = dict.fromkeys(ids)
            audit.update(digest_checked=False)
        groups[T] = list(decisions(doc["rows"], chosen, labels))
        cohorts[T] = dict(audit=audit, **summarize(groups[T]))
    pooled = summarize([x for g in groups.values() for x in g])
    omit = {T: summarize([x for t, g in groups.items() if t != T for x in g]) for T in groups}
    complete = set(groups) == set(TIMES) and all(groups.values()) and not missing_outcomes
    positive = all(v["bounds"][0] > 0 for v in pooled["contrasts"].values())
    robust = bool(omit) and all(summary["contrasts"][h]["bounds"][0] > 0
                                for summary in omit.values() for h in ("H1", "H2", "H3"))
    return dict(missing_freezes=missing_freezes, missing_outcomes=missing_outcomes,
                cohorts=cohorts, pooled=pooled, omit_one=omit,
                gate=dict(complete=complete, positive_all=positive, robust_direct=robust,
                          passes=complete and positive and robust))


def rational(x):
    if isinstance(x, Fraction):
        return int(x) if x.denominator == 1 else str(x)
    raise TypeError("unexpected output type")


if __name__ == "__main__":
    print(json.dumps(evaluate(), default=rational, sort_keys=True, indent=2))
