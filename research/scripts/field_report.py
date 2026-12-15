"""Report two frozen-list benchmarks from one UTF-8 CSV. No fitting or simulation.

From research/:
    .venv/bin/python scripts/field_report.py --example > /tmp/example.csv
    .venv/bin/python scripts/field_report.py /tmp/example.csv > /tmp/report.md

Use header source,date,product,K0,R0,K1,R1. Include every decision, even
all-zero rows. Use a consistent date label (exact string matching). Freeze
two disjoint lists of 20 before either window. Count distinct first hits in
consecutive windows 0 and 1 without replenishment or repeat hits. Products
may recur on other dates or in other sources. Do not supply account IDs.
"""
import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from .field_independent import Launch, audit
else:
    from field_independent import Launch, audit

HEADER = "source,date,product,K0,R0,K1,R1"
EXAMPLE = HEADER + """
synthetic,2025-01-01,A,2,0,1,0
synthetic,2025-01-01,B,0,1,0,1
synthetic,2025-01-01,C,0,0,0,0
synthetic,2025-02-01,A,1,1,0,2
"""


def read_panel(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != HEADER.split(","):
        raise ValueError(f"expected header {HEADER}")
    groups = defaultdict(list)
    seen = set()
    for fields in reader:
        if not fields:
            continue
        try:
            if len(fields) != 7:
                raise ValueError("expected seven fields")
            source, date, product, *counts = fields
            key = source, date, product
            if any(not s or not s.isprintable() or s.strip() != s for s in key):
                raise ValueError("use nonempty, unpadded single-line identifiers")
            if key in seen:
                raise ValueError("duplicate source/date/product")
            if any(not re.fullmatch("[0-9]+", s) for s in counts):
                raise ValueError("expected nonnegative integer counts")
            groups[source].append(Launch(date, product, *map(int, counts)))
            seen.add(key)
        except ValueError as err:
            raise ValueError(f"line {reader.line_num} — {err}") from err
    if not seen:
        raise ValueError("no decisions")
    return groups


def total(mean, n):
    if mean is None:
        return "N/A"
    value = mean * n
    if value.denominator == 1:
        return str(value)
    return f"{float(value):.6g}"


def section(source, rows):
    n = len(rows)
    dates = Counter(row.date for row in rows)
    singles = sum(size == 1 for size in dates.values())
    m = n - singles
    both = sum(r.k0 != r.r0 and r.k1 != r.r1 for r in rows)
    zero = sum(r.k0 + r.r0 + r.k1 + r.r1 == 0 for r in rows)
    label = re.sub(r"([^\w ])", r"\\\1", source)
    lines = [
        f"## {label}",
        "",
        f"Decisions {n} · Dates {len(dates)} · No hits {zero} · "
        f"Unequal sides in both windows {both}",
        f"Swap coverage **{m}/{n}** ({m/n:.1%}).",
        "",
        "| K0 | R0 | K1 | R1 |",
        "|---:|---:|---:|---:|",
        "| " + " | ".join(str(sum(getattr(r, col) for r in rows))
                          for col in ("k0", "r0", "k1", "r1")) + " |",
        "",
    ]
    if singles:
        lines.extend([f"**Warning** — Dates without another donor account for {singles} of {n} decisions. "
                      "Only matched columns exclude these rows.", ""])
    if not both:
        lines.extend(["**Warning** — No decision has unequal hit counts in both windows.", ""])

    results = [(mode.title(), audit(rows, mode)) for mode in ("temporal", "split")]
    lines.extend([
        "| Test | Decision ties | K | R | Best fixed | Hindsight | Hindsight gain vs fixed |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for mode, scores in results:
        cells = [mode, f"{float(scores['tie_fraction']):.2%}"]
        cells.extend(total(scores[key], n) for key in ("K", "R", "fixed", "hindsight"))
        cells.append(total(scores["hindsight"] - scores["fixed"], n))
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend([
        "",
        f"| Test | Tie rule | Hits ({n}) | Gain vs fixed ({n}) | "
        f"Matched gain vs fixed ({m}) | Matched gain vs swap ({m}) |",
        "|---|---|---:|---:|---:|---:|",
    ])
    for mode, scores in results:
        for policy, name in (("tie_K", "K (primary)"), ("fair", "Fair coin"), ("tie_R", "R")):
            cells = [mode, name, total(scores[policy], n), total(scores[policy + "_vs_fixed"], n),
                     total(scores[policy + "_vs_fixed_matched"], m),
                     total(scores[policy + "_vs_matched"], m)]
            lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def report(stream):
    groups = read_panel(stream)
    intro = """# Frozen-list benchmark

Each decision compares 20 K accounts with 20 disjoint R accounts. Choose the side
with more observed hits. Resolve ties as specified. Decision ties are shares of all
decisions, averaged over draws for the split.

- **Temporal** observes first hits in window 0 across all 40 accounts and counts only window 1 first hits on the chosen frozen list. No refills.
- **Split** pools both windows, samples 10 per side without replacement independently and scores only the other 10 on the chosen side. This hypothetical test assumes observing labels leaves outcomes unchanged.

Scores and gains are **total hits** over the indicated number of decisions. Split
and fair coin results are exact expectations rounded for display. Compare gains
within a test. Best fixed uses whichever single side totals more hits on the
scored rows, recomputed for matched rows. Hindsight picks the better scored side
per decision. Both use outcomes. Swap borrows the same rule's choice from a
uniformly selected different product on the same date within source. N/A means
no donor coverage.

Counts alone cannot verify list membership, timing or complete follow-up.
Repeated accounts or products can link decisions. These are descriptive
comparisons and cannot establish causal effects or statistical significance."""
    return "\n\n".join([intro] + [section(name, rows) for name, rows in sorted(groups.items())])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("csv", nargs="?", type=Path, help="input CSV path")
    options.add_argument("--example", action="store_true", help="print a synthetic CSV and exit")
    args = parser.parse_args()
    if args.example:
        print(EXAMPLE, end="")
        return
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as stream:
            print(report(stream))
    except (OSError, ValueError, csv.Error) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
