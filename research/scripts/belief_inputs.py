"""Validate local pilot CSVs and aggregate contacts at each account's cutoff.

All clocks are integer UTC seconds. History completeness, eligibility, consent
and authenticity of timestamps must be checked independently. An empty contact
table represents a verified absence of activity.
"""
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

ACCOUNTS = "startup account role priority cutoff invited employees employee_at event use resolved".split()
CONTACTS = "startup account contact person kind occurred available".split()
DAY = 86400


def _rows(path, fields):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        try:
            if next(reader, None) != fields:
                raise ValueError("expected header " + ",".join(fields))
            for cells in reader:
                if len(cells) != len(fields):
                    raise ValueError(f"wrong width at line {reader.line_num}")
                row = dict(zip(fields, cells))
                for name, prefix in (("startup", "S"), ("account", "A"),
                                     ("contact", "C"), ("person", "P")):
                    if name in row and not re.fullmatch(prefix + "[0-9]+", row[name]):
                        raise ValueError(f"invalid {name} code at line {reader.line_num}")
                yield (row["startup"], row["account"]), row
        except csv.Error:
            raise ValueError(f"malformed CSV at line {reader.line_num}") from None


def _integer(row, field):
    value = row[field]
    if not re.fullmatch("[0-9]+", value):
        raise ValueError(f"invalid integer for {field}")
    number = int(value)
    if number == 0 and field != "employees":
        raise ValueError(f"{field} must be positive")
    return number


def _account(row):
    row["cutoff"] = _integer(row, "cutoff")
    row["invited"] = _integer(row, "invited")
    if row["cutoff"] >= row["invited"]:
        raise ValueError("cutoff must precede invitation")
    if row["employees"] or row["employee_at"]:
        row["employees"] = _integer(row, "employees")
        row["employee_at"] = _integer(row, "employee_at")
        if row["employee_at"] >= row["cutoff"]:
            raise ValueError("employee count unavailable at snapshot")
    else:
        row["employees"] = row["employee_at"] = None

    if row["role"] == "target":
        row["priority"] = _integer(row, "priority")
        if row["event"] or row["use"] or row["resolved"]:
            raise ValueError("target outcomes and resolution must be blank")
        row["event"] = row["use"] = row["resolved"] = None
    elif row["role"] in ("donor", "local"):
        if row["priority"] or row["event"] not in ("0", "1"):
            raise ValueError("history requires blank priority and observed event")
        row["priority"] = None
        row["event"] = int(row["event"])
        if row["use"] not in (("0", "1") if row["event"] else ("NA",)):
            raise ValueError("invalid conditional use")
        row["use"] = int(row["use"]) if row["event"] else None
        row["resolved"] = _integer(row, "resolved")
        if row["resolved"] < row["invited"] + 37 * DAY:
            raise ValueError("incomplete 37-day follow-up")
    else:
        raise ValueError("invalid role")
    row.update(inbound=0, outbound=0, pricing=0, distinct=0)


def _validate_groups(rows):
    pilots = defaultdict(list)
    local = Counter()
    donors = set()
    for row in rows:
        startup = row["startup"]
        if row["role"] == "target":
            pilots[startup].append(row)
        elif row["role"] == "local":
            local[startup] += 1
        else:
            donors.add(startup)
    if not pilots or not donors or donors.intersection(pilots):
        raise ValueError("require disjoint donor and pilot companies")
    if any(s not in pilots or n > 20 for s, n in local.items()):
        raise ValueError("local history must belong to a pilot with at most 20 local rows")
    cutoffs = {}
    for startup, targets in pilots.items():
        if len(targets) != 20 or len({r["priority"] for r in targets}) != 20:
            raise ValueError("require 20 targets with unique priorities per pilot")
        if len({r["cutoff"] for r in targets}) != 1:
            raise ValueError("require one target cutoff per pilot")
        cutoffs[startup] = targets[0]["cutoff"]
    earliest = min(cutoffs.values())
    for row in rows:
        if row["resolved"] is not None and row["resolved"] >= cutoffs.get(row["startup"], earliest):
            raise ValueError("history must resolve strictly before training cutoff")


def load(accounts_path, contacts_path):
    """Return typed account dicts sorted by (startup, account), without contact IDs."""
    accounts = {}
    for key, row in _rows(accounts_path, ACCOUNTS):
        if key in accounts:
            raise ValueError("duplicate startup and account")
        _account(row)
        accounts[key] = row
    _validate_groups(accounts.values())

    seen = set()
    people = defaultdict(set)
    for key, contact in _rows(contacts_path, CONTACTS):
        code = contact["startup"], contact["contact"]
        if key not in accounts or code in seen:
            raise ValueError("unknown account or repeated contact code within startup")
        seen.add(code)
        kind = contact["kind"]
        occurred = _integer(contact, "occurred")
        available = _integer(contact, "available")
        if kind not in ("reply", "pricing", "outbound") or available < occurred:
            raise ValueError("invalid contact kind or chronology")
        row = accounts[key]
        cutoff = row["cutoff"]
        if cutoff - 30 * DAY <= occurred <= available < cutoff:
            if kind == "outbound":
                row["outbound"] += 1
            else:
                row["inbound"] += 1
                row["pricing"] += int(kind == "pricing")
                people[key].add(contact["person"])
                row["distinct"] = len(people[key])
    return [accounts[key] for key in sorted(accounts)]
