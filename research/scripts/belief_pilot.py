"""Offline feasibility replay. No experimental predictions or efficacy decision.

From research/, prefix each command with .venv/bin/python scripts/belief_pilot.py

    --example local_demo
    freeze local_demo/forecasts.csv local_demo/freeze.json
    score local_demo/freeze.json local_demo/followup.csv --sha256 DIGEST

Example creates a NEW private directory with five fictional startups. Keep all
files local. Freeze before invitations, independently sign and retain the printed
digest with timing evidence, then supply that original digest at score time.
Read-only files and hashes alone cannot prove chronology. Investigators must
verify timing, roster eligibility, frozen histories, tracking and follow-up.

Use the exact CSV headers below. Use fictional S + digits and A + digits only.
Each startup has 20 distinct accounts, one n_prior (0..20) and unique integer
priorities (lower wins ties, assigned randomly beforehand). Probabilities are
decimal fractions in [0,1]. Leave either founder answer blank for baseline
fallback. Otherwise average that answer and baseline equally. Rank by trial
start within 30 days. Use is two distinct members within seven days of start.
Follow up every row with event 0/1/? and use 0/1/? for starters, NA otherwise.
Zero requires complete tracking. Score only after follow-up closes.

JSON reports startup summaries in sorted code order and pooled account-weighted
scores. Brier gain = baseline minus blend on identical observed cases. Null
means no denominator. Extra hits count added starters minus displaced starters.
Bounds allow each unknown changed account to be either outcome. A matched
wrong-account control exchanges answer vectors before ranking. No causal
effect, inferential test or signed timestamp verification.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

FORECAST = "startup account n_prior priority base_event base_use founder_event founder_use".split()
FOLLOWUP = "startup account event use".split()


def read_csv(path, fields):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != fields:
            raise ValueError("expected header " + ",".join(fields))
        for cells in reader:
            if len(cells) != len(fields):
                raise ValueError(f"wrong width at line {reader.line_num}")
            key = startup, account = tuple(cells[:2])
            if (not re.fullmatch("S[0-9]+", startup) or not re.fullmatch("A[0-9]+", account)
                    or key in rows):
                raise ValueError(f"invalid or duplicate codes at line {reader.line_num}")
            rows[key] = dict(zip(fields, cells))
    if not rows:
        raise ValueError("empty roster")
    return rows


def probability(row, endpoint, blend):
    base = Fraction(row["base_" + endpoint])
    answer = row[('swapped_' if blend == 'swapped' else 'founder_') + endpoint]
    return (base + Fraction(answer)) / 2 if blend and answer else base


def assign_swaps(group):
    """Pair pre-ranked cards with identical response masks within a startup.

    Do not use outcomes, response values or changes in rank to pick partners.
    Cap absolute distance at ten percentage points on each baseline risk.
    Group order is fixed by the preassigned tie priorities. Unmatched rows
    keep their original answers to preserve exactly the original coverage.
    """
    fields = ('event','use')
    edges = []
    for j,b in enumerate(group):
        for k in fields:
            b['swapped_'+k] = b['founder_'+k]
        b['paired'] = False
        mask = tuple(bool(b['founder_'+k]) for k in fields)
        if not any(mask):
            continue
        for i,a in enumerate(group[:j]):
            if mask != tuple(bool(a['founder_'+k]) for k in fields):
                continue
            d = max(abs(Fraction(a['base_'+k])-Fraction(b['base_'+k])) for k in fields)
            if d <= Fraction(1,10):
                edges.append((d,i,j))
    for _,i,j in sorted(edges):
        a,b = group[i],group[j]
        if a['paired'] or b['paired']:
            continue
        a['paired'] = b['paired'] = True
        for k in fields:
            a['swapped_'+k],b['swapped_'+k] = b['founder_'+k],a['founder_'+k]


def register(rows):
    groups = defaultdict(list)
    for row in rows:
        for field in ("n_prior", "priority"):
            if not re.fullmatch("[0-9]+", row[field]):
                raise ValueError(f"expected unsigned integer for {field}")
        if int(row["n_prior"]) > 20:
            raise ValueError("n_prior exceeds 20")
        for field in FORECAST[4:]:
            if field.startswith("founder_") and not row[field]:
                continue
            if not re.fullmatch(r"(?:0|1|0?\.[0-9]+|1\.0+)", row[field]):
                raise ValueError(f"invalid probability for {field}")
        groups[row["startup"]].append(row)

    frozen = []
    for startup in sorted(groups):
        group = sorted(groups[startup], key=lambda r: int(r["priority"]))
        if len(group) != 20 or len({int(r["priority"]) for r in group}) != 20:
            raise ValueError("need 20 accounts with unique priorities per startup")
        if len({int(r["n_prior"]) for r in group}) != 1:
            raise ValueError("inconsistent n_prior")
        assign_swaps(group)
        for blend, field in [(False,"base_pick"),(True,"blend_pick"),("swapped","swapped_pick")]:
            ranked = sorted(group, key=lambda r: -probability(r, "event", blend))
            for index, row in enumerate(ranked):
                row[field] = index < 5
        frozen.extend(group)
    return frozen


def freeze(path, target):
    rows = register(read_csv(path, FORECAST).values())
    raw = json.dumps({"version": 1, "rows": rows}, sort_keys=True).encode()
    with target.open("xb") as stream:
        target.chmod(0o400)
        stream.write(raw)
    return hashlib.sha256(raw).hexdigest()


def brier(rows, endpoint):
    eligible = rows if endpoint == "event" else [r for r in rows if r["event"] == "1"]
    observed = [r for r in eligible if r[endpoint] != "?"]
    answered = sum(bool(r["founder_" + endpoint]) for r in rows)
    losses = [sum((probability(r, endpoint, blend) - int(r[endpoint])) ** 2
                  for r in observed) for blend in (False, True, 'swapped')]
    n = len(observed)
    return dict(answers=answered, coverage=answered / len(rows), eligible=len(eligible),
                observed=n, unknown=len(eligible) - n,
                ascertainment=n / len(eligible) if eligible else None,
                positives=sum(r[endpoint] == "1" for r in observed),
                base_brier=float(losses[0] / n) if n else None,
                blend_brier=float(losses[1] / n) if n else None,
                swapped_brier=float(losses[2] / n) if n else None,
                own_over_swap=float((losses[2]-losses[1]) / n) if n else None,
                brier_gain=float((losses[0] - losses[1]) / n) if n else None)


def summarize(rows):
    added = [r for r in rows if r["blend_pick"] and not r["base_pick"]]
    removed = [r for r in rows if r["base_pick"] and not r["blend_pick"]]
    gained = sum(r["event"] == "1" for r in added)
    lost = sum(r["event"] == "1" for r in removed)
    lower = gained - lost - sum(r["event"] == "?" for r in removed)
    upper = gained - lost + sum(r["event"] == "?" for r in added)
    report = dict(offers=len(rows), event=brier(rows, "event"), use=brier(rows, "use"),
                  replacements=len(added), observed_gains=gained, observed_losses=lost,
                  extra_hits_bounds=[lower, upper],
                  extra_hits_per_offer_bounds=[lower / len(rows), upper / len(rows)])
    vs_swap = [r for r in rows if r['blend_pick'] != r['swapped_pick']]
    net = sum((1 if r['blend_pick'] else -1) for r in vs_swap if r['event']=='1')
    low = net-sum(r['swapped_pick'] and r['event']=='?' for r in vs_swap)
    high = net+sum(r['blend_pick'] and r['event']=='?' for r in vs_swap)
    paired = sum(r['paired'] for r in rows)
    def different(r,k):
        return bool(r['founder_'+k]) and Fraction(r['founder_'+k]) != Fraction(r['swapped_'+k])
    report['wrong_account'] = dict(pairs=paired//2,unmatched=len(rows)-paired,
        changed_event_answers=sum(different(r,'event') for r in rows),
        changed_use_answers=sum(different(r,'use') for r in rows),
        replacements=len(vs_swap)//2,extra_hits_bounds=[low,high])
    for arm in ("base", "blend", "swapped"):
        picks = [r for r in rows if r[arm + "_pick"]]
        report[arm + "_top5"] = dict(slots=len(picks),
                                     observed_hits=sum(r["event"] == "1" for r in picks),
                                     unknown=sum(r["event"] == "?" for r in picks))
    return report


def score(path, followup, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("freeze digest mismatch")
    frozen = json.loads(raw)
    if frozen["version"] != 1:
        raise ValueError("unsupported freeze")
    rows = frozen["rows"]
    labels = read_csv(followup, FOLLOWUP)
    if set(labels) != {(r["startup"], r["account"]) for r in rows}:
        raise ValueError("follow-up must match the complete frozen roster")

    groups = defaultdict(list)
    for row in rows:
        label = labels[row["startup"], row["account"]]
        event, use = label["event"], label["use"]
        binary = ("0", "1", "?")
        if event not in binary or use not in (binary if event == "1" else ("NA",)):
            raise ValueError("invalid event or conditional use code")
        row.update(label)
        groups[row["startup"]].append(row)

    details = [dict(n_prior=int(group[0]["n_prior"]), **summarize(group))
               for group in groups.values()]
    pooled = summarize(rows)
    pooled.update(startups=len(details),
                  changed_startups=sum(d["replacements"] > 0 for d in details),
                  changed_with_starter=sum(d["replacements"] > 0 and d["event"]["positives"] > 0
                                           for d in details),
                  definite_gains=sum(d["extra_hits_bounds"][0] > 0 for d in details),
                  definite_losses=sum(d["extra_hits_bounds"][1] < 0 for d in details))
    return dict(by_startup=details, pooled=pooled)


def example(directory):
    directory.mkdir(mode=0o700)
    with (directory / "forecasts.csv").open("x", newline="") as f, (
            directory / "followup.csv").open("x", newline="") as g:
        forecasts, labels = csv.writer(f), csv.writer(g)
        forecasts.writerow(FORECAST)
        labels.writerow(FOLLOWUP)
        # Events on displaced and added accounts, respectively.
        scenarios = [("0", "1"), ("1", "0"), ("?", "0"), ("0", "?"), ("0", "0")]
        for s, (displaced, added) in enumerate(scenarios):
            events = {2: "1", 5: displaced, 6: added}
            for i in range(1, 21):
                key = [f"S{s+1:02}", f"A{i:02}"]
                answer = ".2" if i <= 17 else ""
                forecasts.writerow(key + [5*s, i, ".2", ".4", "1" if i == 6 else answer,
                                          "" if i == 2 else ".6"])
                event = events.get(i, "0")
                use = "?" if s == 4 else "1"
                labels.writerow(key + [event, use if event == "1" else "NA"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--example", type=Path)
    commands = parser.add_subparsers(dest="command")
    pre = commands.add_parser("freeze")
    pre.add_argument("forecasts", type=Path)
    pre.add_argument("target", type=Path)
    post = commands.add_parser("score")
    post.add_argument("freeze", type=Path)
    post.add_argument("followup", type=Path)
    post.add_argument("--sha256", required=True)
    args = parser.parse_args()
    if bool(args.example) == bool(args.command):
        parser.error("choose --example, freeze or score")
    try:
        if args.example:
            example(args.example)
        elif args.command == "freeze":
            print(freeze(args.forecasts, args.target))
        else:
            print(json.dumps(score(args.freeze, args.followup, args.sha256), indent=2))
    except (OSError, ValueError, csv.Error, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
