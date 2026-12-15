"""Read-only feature helper for the pinned SCE intake. No outcomes or fitting."""
from collections import defaultdict
from hashlib import file_digest
import math

import numpy as np

from scripts.six_panel import DATA, PINS, SCE, month, num

CORE = ("q32", "q36", "q43", "q47")
SPEND = ("qsp1", "qsp2")
COLUMNS = (
    "age_decade", "age_missing", "education_hs_or_below", "education_some_college",
    "education_bachelors_plus", "education_other", "education_missing",
    "owned", "rented", "housing_other", "housing_missing", "income_band",
    "income_missing", "growth_signed_log1p", "growth_missing", "prior_core_count",
)


def _rows(name, origins, end):
    from openpyxl import load_workbook

    pin = PINS[name]
    fields = ("date", "userid") + (SPEND if name == SCE else CORE)
    with (DATA / name).open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != pin:
            raise ValueError("pin mismatch")
        f.seek(0)
        book = load_workbook(f, read_only=True, data_only=False)
        try:
            rows = book["Data"].iter_rows(min_row=2, values_only=True)
            head = [str(v).strip().lower() for v in next(rows)]
            if any(head.count(k) != 1 for k in fields):
                raise ValueError(f"missing or ambiguous fields in {name}")
            date, user, *cols = [head.index(k) for k in fields]
            for row in rows:
                if all(v is None for v in row):
                    continue
                d = num(row[date], mandatory=True)
                if d > end:
                    continue
                month(d)
                u = num(row[user], mandatory=True)
                if u not in origins or d > origins[u]:
                    continue
                if name == SCE:
                    if d < 201608:
                        continue
                    if d != origins[u]:
                        raise ValueError("earlier spending row")
                elif d == origins[u]:
                    continue
                yield u, d, tuple(row[i] for i in cols)
        finally:
            book.close()


def _field(value, key, audit, low, high=None):
    """Partition all rows into missing, invalid, valid. Only magnitude is continuous."""
    if value is None or str(value).strip().lower() in ("", "na", "null", "."):
        audit["missing"][key] += 1
        return None
    audit["available"][key] += 1
    try:
        x = num(value, integer=high is not None)
    except (TypeError, ValueError, OverflowError):
        x = None
    if isinstance(value, bool) or x is None or x < low or (high is not None and x > high):
        audit["invalid"][key] += 1
        return None
    audit["valid"][key] += 1
    return x


def features(df, end):
    """Return float64 rows in input order and aggregate intake counts.

    Require first spending origins as in six_purchase.roster. Only the earliest
    strictly earlier core row supplies demographics, even when blank.
    """
    end = num(end, mandatory=True)
    month(end)
    origins = {}
    for uid, wave in df[["u", "wave"]].itertuples(index=False, name=None):
        u, d = num(uid, mandatory=True), num(wave, mandatory=True)
        month(d)
        if u in origins or not 201608 <= d <= end or d % 100 not in (4, 8, 12):
            raise ValueError("invalid or repeated origin")
        origins[u] = d

    prior = defaultdict(dict)
    spending = {}
    for name in PINS:
        for u, d, values in _rows(name, origins, end):
            target, key = (spending, u) if name == SCE else (prior[u], d)
            if key in target:
                raise ValueError("duplicate panel key")
            target[key] = values
    if spending.keys() != origins.keys():
        raise ValueError("unmatched spending origin")

    audit = {s: dict.fromkeys(CORE + SPEND, 0)
             for s in ("available", "valid", "missing", "invalid")}
    audit.update(rows=len(df), columns=list(COLUMNS), with_prior=0, valid_growth=0)
    x = np.zeros((len(df), len(COLUMNS)), dtype=np.float64)
    for i, u in enumerate(origins):
        history = prior[u]
        audit["with_prior"] += int(bool(history))
        entry = history[min(history)] if history else (None,) * 4
        age, edu, home, income, sign, magnitude = [
            _field(v, k, audit, lo, hi)
            for v, k, (lo, hi) in zip(entry + spending[u], CORE + SPEND,
                                      ((18, 100), (1, 9), (1, 3), (1, 11), (1, 2), (0, None)),
                                      strict=True)
        ]
        growth = sign is not None and magnitude is not None
        audit["valid_growth"] += int(growth)
        x[i] = [
            (age or 0) // 10, age is None,
            edu in (1, 2), edu in (3, 4), edu in (5, 6, 7, 8), edu == 9, edu is None,
            home == 1, home == 2, home == 3, home is None,
            income or 0, income is None,
            (1 if sign == 1 else -1) * math.log1p(magnitude) if growth else 0,
            not growth, len(history),
        ]
    return x, audit
