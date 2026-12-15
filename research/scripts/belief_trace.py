"""Plan independent checks of disputed trial starts in a frozen shadow pilot.

From research/ run .venv/bin/python -m scripts.belief_trace FREEZE.json DEST.csv
--sha256 DIGEST [--followup PATH.csv] [--budget 20]. Use the independently
retained digest. This tool cannot authenticate timing or tracking quality.

Without a follow-up, plan as if every event were unknown. With a complete
pilot follow-up, plan only for '?' events. Keep stdout private. Give only
the shuffled two-column CSV to the independent records reviewer after the
ordinary windows close. Do not change invitations or contact accounts.
Unsuccessful checks stay unknown. Recalculate from the updated full follow-up
with budget zero for realized widths. Planned widths assume all checks succeed.
Exact coverage refers only to both top-five hit differences, not full follow-up.
Offline planning utility only. No experimental predictions or efficacy test.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from secrets import SystemRandom

from scripts import belief_pilot as pilot


def load_freeze(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("freeze digest mismatch")
    frozen = json.loads(raw)
    if not isinstance(frozen, dict) or frozen.get("version") != 1:
        raise ValueError("unsupported freeze")
    rows = frozen.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError("empty or invalid freeze")
    seen = set()
    forecasts = []
    for row in rows:
        if not isinstance(row, dict) or any(type(row.get(k)) is not str for k in pilot.FORECAST):
            raise ValueError("invalid forecast fields")
        key = startup, account = row["startup"], row["account"]
        if (not re.fullmatch("S[0-9]+", startup) or not re.fullmatch("A[0-9]+", account)
                or key in seen):
            raise ValueError("invalid or duplicate frozen key")
        seen.add(key)
        forecasts.append({k: row[k] for k in pilot.FORECAST})
    # Require the exact v1 writer's representation. Replaying register verifies
    # priorities, 20-card groups, swaps and all three Boolean top-five lists.
    expected = {"version": 1, "rows": pilot.register(forecasts)}
    if json.dumps(expected, sort_keys=True).encode() != raw:
        raise ValueError("inconsistent or noncanonical v1 freeze")
    return rows


def unknown_keys(rows, followup):
    keys = {(r["startup"], r["account"]) for r in rows}
    if followup is None:
        return keys
    labels = pilot.read_csv(followup, pilot.FOLLOWUP)
    if keys != labels.keys():
        raise ValueError("follow-up must match the complete frozen roster")
    for label in labels.values():
        event = label["event"]
        binary = ("0", "1", "?")
        if event not in binary or label["use"] not in (binary if event == "1" else ("NA",)):
            raise ValueError("invalid event or conditional use code")
    return {key for key, label in labels.items() if label["event"] == "?"}


def schedule(base, swapped, priority):
    """Order disputed accounts to minimize (max width, total width) at every prefix.

    Each shared check reduces both widths, weakly dominating any single check.
    Then total width falls by one per check. Reducing the longer queue keeps
    the maximum as small as possible. Break equal lengths by next priority.
    """
    def queue(accounts):
        return sorted(accounts, key=lambda a: (priority[a], a), reverse=True)

    order = queue(base & swapped)[::-1]
    left, right = queue(base - swapped), queue(swapped - base)
    while left or right:
        if len(left) == len(right):
            side = min((left, right), key=lambda q: (priority[q[-1]], q[-1]))
        else:
            side = max((left, right), key=len)
        order.append(side.pop())
    return order


def plan(path, dest, digest, followup=None, budget=20):
    if type(budget) is not int or not 0 <= budget <= 20:
        raise ValueError("budget must be an integer from 0 to 20")
    rows = load_freeze(path, digest)
    missing = unknown_keys(rows, followup)
    groups = defaultdict(list)
    for row in rows:
        groups[row["startup"]].append(row)

    checks = []
    report = {}
    for startup, group in groups.items():
        priority = {r["account"]: int(r["priority"]) for r in group}
        unknown = [r for r in group if (startup, r["account"]) in missing]
        disputed = {
            arm: {r["account"] for r in unknown if r["blend_pick"] != r[arm + "_pick"]}
            for arm in ("base", "swapped")
        }
        order = schedule(disputed["base"], disputed["swapped"], priority)
        chosen = order[:budget]
        checks.extend((startup, account) for account in chosen)
        report[startup] = dict(
            checks=len(chosen), checks_for_exact=len(order),
            width_before={arm: len(ids) for arm, ids in disputed.items()},
            width_if_verified={arm: len(ids.difference(chosen)) for arm, ids in disputed.items()},
            exact_if_verified=len(chosen) == len(order),
        )

    SystemRandom().shuffle(checks)
    with dest.open("x", encoding="utf-8", newline="") as stream:
        dest.chmod(0o600)
        writer = csv.writer(stream)
        writer.writerow(["startup", "account"])
        writer.writerows(checks)
    return dict(budget_per_startup=budget, by_startup=report)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("freeze", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--followup", type=Path)
    parser.add_argument("--budget", type=int, default=20)
    args = parser.parse_args()
    try:
        result = plan(args.freeze, args.dest, args.sha256, args.followup, args.budget)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
