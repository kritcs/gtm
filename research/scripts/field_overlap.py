"""Proposed registration. Reuse development panels only after lead registration.

For each of nearby, tower, movies, ml100k separately predict
O1 mean shared accounts over unordered same-date decision pairs > 0.
O2 min fair-tie gain against better fixed, including baseline and all
one-account deletions, <= 0. Each holds iff stated, O1 unavailable if
no pairs. Stop on integrity errors. No tuning or new deployment gate.
Earlier retail and movies summaries visible, including movies fair-tie gain.

Leave all rosters fixed, remove one account's successes everywhere within a
source, recompute early signs, late gaps and the better pooled fixed score.
This tests dependence on recorded outcomes only. No policy refit, replacement,
history reconstruction, significance test or independence assumption.
"""
import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "runs/field"
PANEL = "source date product K0 R0 K1 R1".split()
DETAIL = "source date product side account first".split()
FILES = {"retail": ("nearby", "tower"), "movies": ("movies",), "ml100k": ("ml100k",)}


def rows(path, header):
    with path.open(newline="") as f:
        reader = csv.reader(f, strict=True)
        if next(reader, None) != header:
            raise ValueError(f"bad header in {path}")
        for row in reader:
            if len(row) != len(header) or any(not s.strip() or s != s.strip() for s in row):
                raise ValueError(f"bad row in {path} at {reader.line_num}")
            yield row


def reconcile(panel, details, sources, size=20):
    """Return verified date-product -> account -> (side, day) per source."""
    books = {s: {} for s in sources}
    expected = {}
    for s, d, p, *cells in panel:
        if s not in books or date.fromisoformat(d).isoformat() != d or (d, p) in books[s]:
            raise ValueError("bad or duplicate panel key")
        books[s][d, p] = {}
        expected[s, d, p] = list(map(int, cells))
    if not all(books.values()):
        raise ValueError("empty source")
    for s, d, p, side, u, first in details:
        if (s, d, p) not in expected:
            raise ValueError("unmatched account key")
        roster = books[s][d, p]
        day = int(first)
        if side not in ("K", "R") or u in roster or not -1 <= day <= 27:
            raise ValueError("bad or duplicate slot")
        roster[u] = (side, day)

    for s, book in books.items():
        hit_pairs = set()
        for (d, p), roster in sorted(book.items()):
            if Counter(side for side, _ in roster.values()) != {"K": size, "R": size}:
                raise ValueError("wrong side size")
            actual = [0] * 4
            for u, (side, day) in roster.items():
                if (u, p) in hit_pairs:
                    raise ValueError("pair reappears after success")
                if day >= 0:
                    hit_pairs.add((u, p))
                    actual[2 * (day // 14) + (side == "R")] += 1
            if actual != expected[s, d, p]:
                raise ValueError(f"count mismatch for {s} {d} {p}")
    if set(sources) == {"nearby", "tower"}:
        def kept(book):
            return {key: {u: day for u, (side, day) in roster.items() if side == "K"}
                    for key, roster in book.items()}
        if kept(books["nearby"]) != kept(books["tower"]):
            raise ValueError("retail K rosters differ")
    return books


def sign(x):
    return (x > 0) - (x < 0)


def pairs(n):
    return n * (n - 1) // 2


def concentration(counts):
    n = sum(counts.values())
    peak = max(counts.values(), default=0)
    return dict(total=n, distinct=len(counts), peak=peak, share=peak/n if n else None,
                effective=n*n/sum(x*x for x in counts.values()) if n else None)


def audit(book):
    exposure, dates, by_date = Counter(), Counter(), Counter()
    late, support, against = Counter(), Counter(), Counter()
    delta_t, delta_gap = Counter(), Counter()
    transfer = gap = 0
    for (d, _), roster in book.items():
        dates[d] += 1
        exposure.update(roster.keys())
        by_date.update((d, u) for u in roster)
        events = [(u, 1 if side == "R" else -1, day)
                  for u, (side, day) in roster.items() if day >= 0]
        early = sum(x for _, x, day in events if day < 14)
        diff = sum(x for _, x, day in events if day >= 14)
        q = sign(early)
        transfer += q * diff
        gap += diff
        # An account occurs at most once per decision. Its removal changes
        # either the early sign or the later gap, never both in the same row.
        for u, x, day in events:
            if day < 14:
                delta_t[u] += (sign(early - x) - q) * diff
            else:
                late[u] += 1
                if q:
                    (support if q == x else against)[u] += 1
                delta_t[u] -= q * x
                delta_gap[u] -= x

    if transfer != sum(support.values()) - sum(against.values()):
        raise ValueError("transfer decomposition failed")
    # Expected follow hits = (K1 + R1 + T)/2, using pooled late totals.
    gain = (transfer - abs(gap)) / 2
    deleted = {}
    for u in exposure:
        t = transfer + delta_t[u]
        deleted[u] = (t, (t - abs(gap + delta_gap[u])) / 2)
    n_pairs = sum(map(pairs, dates.values()))
    shared = sum(map(pairs, by_date.values()))
    return dict(decisions=len(book), pairs=n_pairs, shared=shared,
                reused=sum(x > 1 for x in exposure.values()),
                exposure=concentration(exposure), late=concentration(late),
                support=concentration(support), against=concentration(against),
                net_positive=sum(support[u] > against[u] for u in support),
                transfer=transfer, gap=gap, gain=gain, deleted=deleted)


def report(source, a):
    n, shared = a["pairs"], a["shared"]
    mean = f"{shared/n:.5f}" if n else "undefined"
    o1 = ("holds" if shared else "fails") if n else "unavailable"
    o2 = "holds" if min(a["gain"], min(g for _, g in a["deleted"].values())) <= 0 else "fails"
    lines = [f"## {source}", "",
             f"{a['decisions']} decisions. {a['reused']} accounts appear more than once. "
             f"{shared} shared memberships over {n} same-date pairs, mean {mean}. "
             f"O1 {o1}. O2 {o2}.", "",
             "| Group | Slots | Accounts | Peak slots | Peak share | Effective accounts |",
             "|---|---:|---:|---:|---:|---:|"]
    for key in ("exposure", "late", "support", "against"):
        c = a[key]
        tail = f"{c['share']:.4%} | {c['effective']:.2f}" if c["total"] else "— | —"
        lines.append(f"| {key} | {c['total']} | {c['distinct']} | {c['peak']} | {tail} |")
    lines.extend(["", f"{a['net_positive']} accounts contribute net positive T via late hits. "
                  f"Pooled late R minus K is {a['gap']}.", "",
                  "| Metric | Full | Min | Max | Min shift | Max shift | Sign changes incl. ties | Positive lost |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for i, key in enumerate(("transfer", "gain")):
        base = a[key]
        vals = [x[i] for x in a["deleted"].values()]
        lo, hi = min(vals), max(vals)
        changed = sum(sign(x) != sign(base) for x in vals)
        loss = sum(x <= 0 for x in vals) if base > 0 else "n/a"
        lines.append(f"| {key} | {base} | {lo} | {hi} | {lo-base} | {hi-base} | {changed} | {loss} |")
    return "\n".join(lines)


def main():
    sections = ["""# Account overlap and outcome sensitivity

All counts reconciled. Each decision has 20 distinct accounts per side and disjoint sides.
O1 predicts positive average intersection over all same-date pairs.
O2 predicts nonpositive gain either in full or after at least one deletion.

Exposure covers all slots. Late covers all late hits. Support and against split late hits
on early non-ties by whether the hit was on the early winning or losing side.
An account can appear in both groups. Peak share uses group slots as denominator.
Effective accounts is inverse sum of squared account shares, a concentration measure only.

Transfer is T. Gain is expected late hits from following early wins with fair ties,
minus the better pooled fixed action. Extrema and sign changes compare all single-account
outcome deletions with the full panel. Positive lost counts deletions reducing a positive
value to zero or below. Lists stay frozen and both metrics are recomputed. This cannot
establish independence or measure changes from rebuilding histories and lists."""]
    for name, sources in FILES.items():
        books = reconcile(rows(ROOT / f"{name}.csv", PANEL),
                          rows(ROOT / f"{name}_accounts.csv", DETAIL), sources)
        for source, book in books.items():
            sections.append(report(source, audit(book)))
    (ROOT / "overlap.md").write_text("\n\n".join(sections) + "\n")


if __name__ == "__main__":
    main()
