"""45. Post-result support diagnostic on registration 42's frozen development scores.

Known: 1,971 multi-candidate person-months, 53 possible one-slot hits, 15 for
p, a and stars each, 14 for system and 18 for the p+a top-one oracle.
H1 holds iff the union of all four top choices misses >19 of the remaining
38 opportunities. It fails for 19 or fewer misses.
H2 holds iff for at least one L in {1,2,4,8}, union(top L p, top L a)
captures no more hits than p at the union's unique width per decision.
It fails if the union wins strictly at every L. Compare pooled hit counts.

A perfect reranker sees outcomes only to score a frozen shortlist and earns
at most one hit per person-month. These ceilings imply no achievable uplift.
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'runs' / 'field'
MODELS = ('p', 'a', 'stars', 'system')
BUDGETS = (1, 2, 4, 8)


def decisions(rows):
    groups = defaultdict(dict)
    for row in rows:
        key = (int(row['T']), row['u'])
        item = row['i']
        if not key[1] or not item or item in groups[key]:
            raise ValueError('empty ID or duplicate film in person-month')
        scores = {m: float(row[m]) for m in MODELS}
        y = float(row['y'])
        if y not in (0, 1) or not all(map(math.isfinite, scores.values())):
            raise ValueError('invalid outcome or score')
        groups[key][item] = scores, y
    for group in groups.values():
        if len(group) < 2:
            continue
        ranks = {m: sorted(group, key=lambda i: (-group[i][0][m], i)) for m in MODELS}
        yield ranks, {i for i, (_, y) in group.items() if y}


def proposals(ranks, L):
    """Deduplicate within each decision. Slicing clips nominal widths."""
    prefixes = {m: set(ranks[m][:L]) for m in MODELS}
    yield 'p', prefixes['p']
    yield 'a', prefixes['a']
    yield 'p+a', prefixes['p'] | prefixes['a']
    yield 'all', set().union(*prefixes.values())
    yield 'p@2L', set(ranks['p'][:2 * L])
    yield 'p@4L', set(ranks['p'][:4 * L])
    if L == 1:
        for m in ('stars', 'system'):
            yield m, prefixes[m]
            yield 'p+' + m, prefixes['p'] | prefixes[m]


def summary(rows):
    budgets = {L: defaultdict(lambda: defaultdict(int)) for L in BUDGETS}
    count = possible = 0
    for ranks, positive in decisions(rows):
        count += 1
        possible += bool(positive)
        base = ranks['p'][0] in positive
        for L, table in budgets.items():
            for name, items in proposals(ranks, L):
                stats = table[name]
                width = len(items)
                hit = not positive.isdisjoint(items)
                matched = not positive.isdisjoint(ranks['p'][:width])
                stats['slots'] += width
                stats['hits'] += hit
                stats['matched_p_hits'] += matched
                for label, control in [('p1', base), ('matched_p', matched)]:
                    stats['gained_vs_' + label] += hit > control
                    stats['lost_vs_' + label] += hit < control
                    stats['net_vs_' + label] += hit - control
    if not count:
        raise ValueError('no multi-candidate decisions')
    for table in budgets.values():
        for stats in table.values():
            stats['mean_width'] = stats['slots'] / count
            stats['missed'] = possible - stats['hits']
    top = budgets[1]
    remaining = possible - top['p']['hits']
    missed = top['all']['missed']
    return dict(decisions=count, possible=possible, remaining_after_p=remaining,
                outside_four_top_choices=missed, budgets=budgets,
                holds=dict(H1=2 * missed > remaining,
                           H2=any(t['p+a']['net_vs_matched_p'] <= 0 for t in budgets.values())))


def main():
    with (OUT / 'belief_predictions.csv').open(newline='') as f:
        report = summary(csv.DictReader(f))
    known = {'p': 15, 'a': 15, 'stars': 15, 'system': 14, 'p+a': 18}
    if (report['decisions'] != 1971 or report['possible'] != 53 or
            any(report['budgets'][1][m]['hits'] != n for m, n in known.items())):
        raise ValueError('registration 42 cohort or hit counts differ')
    path = OUT / 'belief_support.json'
    path.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print('Wrote', path)


if __name__ == '__main__':
    main()
