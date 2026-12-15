"""Independent field audit. Prediction: exact split and temporal identities
hold in every row and direct scores agree with the primary implementation
to 1e-10 hits per launch on identical cohorts. Any discrepancy fails the audit.
No directional empirical prediction. Run only after registration.
"""
import csv
import json
from io import StringIO
import sys
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb
from pathlib import Path


@dataclass(frozen=True)
class Launch:
    date: str
    product: str
    k0: int
    r0: int
    k1: int
    r1: int

    def __post_init__(self):
        if not self.date.strip() or not self.product.strip():
            raise ValueError("missing date or product")
        if min(self.k0, self.k1, self.r0, self.r1) < 0 or max(
            self.k0 + self.k1, self.r0 + self.r1
        ) > 20:
            raise ValueError("impossible first-hit counts")


def require(condition):
    if not condition:
        raise ArithmeticError("independent identity failed")


@cache
def draws(hits):
    # Count ways of choosing ten distinct people from the twenty.
    return [(i, comb(hits, i) * comb(20 - hits, 10 - i))
            for i in range(11) if i <= hits and 10 - i <= 20 - hits]


@cache
def split(k, r):
    size = comb(20, 10) ** 2
    mass = win = ties = best = tie_left = 0
    score_k = score_r = 0
    for (x, a), (y, b) in product(draws(k), draws(r)):
        ways = a * b
        left, right = k - x, r - y
        mass += ways
        win += ways * (x > y)
        ties += ways * (x == y)
        best += ways * max(x, y)
        tie_left += ways * (left - right) * (x == y)
        score_k += ways * (left if x >= y else right)
        score_r += ways * (left if x > y else right)
    require(mass == size and tie_left == ties * (k - r))
    # Complementing both halves interchanges probe and remainder.
    # Correct selections earn the remainder maximum less any regret.
    return F(k, 2), F(r, 2), F(win, size), F(ties, size), F(score_k, size), F(score_r, size), F(best, size)


def temporal(row):
    x, y, k, r = row.k0, row.r0, row.k1, row.r1
    return (F(k), F(r), F(x > y), F(x == y),
            F(k if x >= y else r), F(k if x > y else r), F(max(k, r)))


def audit(rows, mode):
    groups = defaultdict(list)
    sums = defaultdict(F)
    for row in rows:
        if mode == "split":
            values = split(row.k0 + row.k1, row.r0 + row.r1)
        elif mode == "temporal":
            values = temporal(row)
        else:
            raise ValueError(mode)
        k, r, win, tie, choose_k, choose_r, oracle = values
        coin = (k + r) / 2
        fair = (choose_k + choose_r) / 2
        signed = (2 * win + tie - 1) * (k - r)
        # Conditional on a tied probe the entire pooled gap remains.
        factor = 1 if mode == "split" else F(1, 2)
        shift = factor * tie * (k - r)
        require(choose_k == fair + shift and choose_r == fair - shift)
        require(oracle >= max(k, r, choose_k, choose_r))
        # Split selection sees hits that are then unavailable. With a
        # 10/10 split, expected absolute probe gap equals that in the remainder.
        penalty = (oracle - coin) if mode == "split" else F(0)
        require(fair - coin == factor * signed - penalty)
        for name, number in dict(K=k, R=r, coin=coin, tie_fraction=tie,
                                 signed_persistence=signed, tie_shift=shift,
                                 hindsight=oracle, fair=fair, tie_K=choose_k,
                                 tie_R=choose_r).items():
            sums[name] += number
        groups[row.date].append((k, r, win, tie, fair, choose_k, choose_r))

    n = len(rows)
    if not n:
        raise ValueError("empty cohort")
    result = {key: value / n for key, value in sums.items()}
    result["fixed"] = max(result["K"], result["R"])
    result["hindsight_vs_coin"] = result["hindsight"] - result["coin"]
    for policy, t, index in (("fair", F(1, 2), 4), ("tie_K", F(1), 5), ("tie_R", F(0), 6)):
        matched = swapped = own = mk = mr = singleton_coin = F(0)
        for launches in groups.values():
            if len(launches) == 1:
                singleton_coin += sum(launches[0][:2]) / 2
                continue
            # Under uniform derangements each other launch has equal marginal
            # probability. Its probe is independently randomized in split mode.
            total = sum(v[2] + t * v[3] for v in launches)
            for v in launches:
                k, r, win, tie = v[:4]
                p = (total - win - t * tie) / (len(launches) - 1)
                require(0 <= p <= 1)
                swapped += p * k + (1 - p) * r
                own += v[index]
                mk += k
                mr += r
                matched += 1
        result[policy + "_vs_coin"] = result[policy] - result["coin"]
        result[policy + "_vs_fixed"] = result[policy] - result["fixed"]
        result[policy + "_vs_matched"] = (own - swapped) / matched if matched else None
        result[policy + "_matched_score"] = swapped / matched if matched else None
        result[policy + "_vs_fixed_matched"] = (own - max(mk, mr)) / matched if matched else None
        result[policy + "_vs_swap_singleton_coin"] = result[policy] - (swapped + singleton_coin) / n
        result[policy + "_vs_swap_singleton_self"] = (own - swapped) / n
    return result


def evaluate(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != "source,date,product,K0,R0,K1,R1".split(","):
        raise ValueError("unexpected ledger columns")
    seen = set()
    rows = []
    sources = set()
    for record in reader:
        if None in record or None in record.values() or not record["source"].strip():
            raise ValueError("malformed ledger row")
        sources.add(record["source"])
        row = Launch(record["date"], record["product"],
                     *(int(record[field]) for field in ("K0", "R0", "K1", "R1")))
        key = row.date, row.product
        if key in seen:
            raise ValueError("duplicate launch")
        seen.add(key)
        rows.append(row)
    if len(sources) != 1:
        raise ValueError("expected one nonempty source per file")
    dates = defaultdict(int)
    for row in rows:
        dates[row.date] += 1
    singles = sum(count == 1 for count in dates.values())
    return dict(source=sources.pop(), n=len(rows), dates=len(dates), matched=len(rows)-singles,
                singleton_fraction=F(singles, len(rows)), singleton_date_fraction=F(singles, len(dates)),
                split=audit(rows, "split"), temporal=audit(rows, "temporal"))


def by_source(stream):
    """Fan out a multi-source CSV without altering the per-source evaluator."""
    reader = csv.reader(stream, strict=True)
    header = next(reader, None)
    if header != "source,date,product,K0,R0,K1,R1".split(","):
        raise ValueError("unexpected ledger columns")
    buffers = {}
    for row in reader:
        if len(row) != len(header):
            raise ValueError("malformed ledger row")
        if row[0] not in buffers:
            buffers[row[0]] = StringIO()
            csv.writer(buffers[row[0]]).writerow(header)
        csv.writer(buffers[row[0]]).writerow(row)
    if not buffers:
        raise ValueError("empty file")
    for buffer in buffers.values():
        buffer.seek(0)
        yield evaluate(buffer)


if __name__ == "__main__":
    paths = sys.argv[1:] or ["runs/field/" + name + ".csv" for name in ("retail", "movies", "ml100k")]
    for path in paths:
        with Path(path).open(newline="", encoding="utf-8-sig") as f:
            for result in by_source(f):
                print(json.dumps(result, default=float, sort_keys=True))
