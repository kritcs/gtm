"""Independent SCE panel ingestion check, before scoring.

Prediction: the two readers agree exactly on the canonical SHA-256, unique
respondent-month and respondent counts, and calendar spans. Hold only on
exact agreement. Stop on any mismatch, ambiguous keys or parsing failure.
No future survey responses are linked. Only aggregate checks leave the reader.
"""

import hashlib
import json
import math
import re
from collections.abc import Iterator
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
CORE = ("date", "userid", "tenure")
SPENDING = ("date", "userid", *(f"qsp3_{i}" for i in range(1, 10)),
            *(f"qsp4_{i}" for i in range(1, 8)))
MISSING = {"", ".", "na", "null"}


def _strings(book: ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in book.namelist():
        return []
    result = []
    with book.open("xl/sharedStrings.xml") as stream:
        for _, node in ET.iterparse(stream):
            if node.tag == NS + "si":
                result.append("".join(t.text or "" for t in node.iter(NS + "t")))
                node.clear()
    return result


def _value(cell: ET.Element, strings: list[str]) -> str:
    kind = cell.get("t", "n")
    if cell.find(NS + "f") is not None:
        raise ValueError("formula in selected field")
    if kind == "inlineStr":
        return "".join(t.text or "" for t in cell.iter(NS + "t")).strip()
    raw = cell.findtext(NS + "v", "").strip()
    if kind == "s" and raw:
        if not raw.isdecimal() or int(raw) >= len(strings):
            raise ValueError("invalid shared string index")
        return strings[int(raw)].strip()
    if kind not in {"n", "str", "s"}:
        raise ValueError("unexpected cell type")
    return raw


def _records(path: Path, fields: tuple[str, ...]) -> Iterator[list[str]]:
    with ZipFile(path) as book, book.open("xl/worksheets/sheet1.xml") as stream:
        strings = _strings(book)
        columns = {}
        parent = None
        for event, row in ET.iterparse(stream, events=("start", "end")):
            if event == "start":
                if row.tag == NS + "sheetData":
                    parent = row
                continue
            if row.tag != NS + "row":
                continue
            index = int(row.attrib["r"])
            if index >= 2:
                values = [""] * len(fields)
                seen = set()
                for cell in row.iterfind(NS + "c"):
                    col = cell.attrib["r"].rstrip("0123456789")
                    if index == 2:
                        name = _value(cell, strings).casefold()
                        if name in fields:
                            if col in columns or fields.index(name) in columns.values():
                                raise ValueError("duplicate selected header")
                            columns[col] = fields.index(name)
                    elif col in columns:
                        if col in seen:
                            raise ValueError("duplicate selected cell")
                        seen.add(col)
                        values[columns[col]] = _value(cell, strings)
                if len(columns) != len(fields):
                    raise ValueError("missing selected headers")
                if index > 2 and any(v.casefold() not in MISSING for v in values):
                    yield values
            if parent is None:
                raise ValueError("row outside sheetData")
            parent.clear()
        if not columns:
            raise ValueError("missing row 2 headers")


def _integer(value: str) -> int | None:
    if value.casefold() in MISSING:
        return None
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise ValueError("invalid numeric field") from None
    if not number.is_finite() or number != number.to_integral_value():
        raise ValueError("expected integral field")
    return int(number)


def _forecast(value: str) -> float | None:
    if value.casefold() in MISSING:
        return None
    try:
        number = float(value)
    except ValueError:
        raise ValueError("invalid forecast") from None
    if not math.isfinite(number):
        raise ValueError("nonfinite forecast")
    return number


def _key(values: list[str]) -> tuple[int, int]:
    date = _integer(values[0])
    if date is None or not 100001 <= date <= 999912 or not 1 <= date % 100 <= 12:
        raise ValueError("expected YYYYMM")
    if not re.fullmatch("[0-9]+", values[1]):
        raise ValueError("expected digit userid")
    return date, int(values[1])


def _month(date: int) -> int:
    return date // 100 * 12 + date % 100


def _counts(name: str, table: dict) -> dict[str, int]:
    if not table:
        raise ValueError("empty panel")
    return {name + "_rows": len(table), name + "_users": len({u for _, u in table}),
            name + "_min": min(table)[0], name + "_max": max(table)[0]}


def check(directory: Path) -> dict:
    paths = sorted(directory.glob("frbny-sce-public-microdata*.xlsx"))
    if len(paths) != 4:
        raise ValueError("expected four core archives")
    core, first = {}, {}
    for path in paths:
        for values in _records(path, CORE):
            date, user = key = _key(values)
            if key in core:
                raise ValueError("duplicate core key")
            core[key] = _integer(values[2])
            first[user] = min(date, first.get(user, date))

    households = {}
    for values in _records(directory / "households.xlsx", SPENDING):
        date, user = key = _key(values)
        if not 201608 <= date <= 202608:
            continue
        if key in households:
            raise ValueError("duplicate household key")
        entry = first.get(user)
        elapsed = _month(date) - _month(entry) + 1 if entry and entry <= date else None
        households[key] = [date, user, core.get(key), elapsed,
                           list(map(_integer, values[2:11])), list(map(_forecast, values[11:]))]
    ordered = [households[key] for key in sorted(households)]
    payload = json.dumps(ordered, separators=(",", ":"), allow_nan=False).encode("ascii")
    return {**_counts("core", core), **_counts("household", households),
            "sha256": hashlib.sha256(payload).hexdigest()}


if __name__ == "__main__":
    print(json.dumps(check(Path(__file__).resolve().parents[1] / "data/six"), sort_keys=True))
