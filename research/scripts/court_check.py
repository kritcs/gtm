"""61a. Same rules as 61. Predict agreement on all complete vote vectors with the main reader.

Any mismatch fails. Independent HTML table audit only, with no network access
and no comparison of forecast accuracy. Unresolved columns stay missing.
"""
from html.parser import HTMLParser
import re


_NAMES = frozenset("rehnquist stevens oconnor scalia kennedy souter thomas ginsburg breyer".split())
_HEADER = ["forecasting model", "expert one", "expert two", "expert three"]


class _Tables(HTMLParser):
    """Track tables separately even if there is a surrounding layout table."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.stack.append([])
        elif self.stack:
            table = self.stack[-1]
            if tag == "tr":
                table.append([])
            elif table and tag in ("td", "th"):
                table[-1].append([])
            elif tag == "br":
                self.handle_data(" ")

    def handle_endtag(self, tag):
        if tag == "table" and self.stack:
            self.tables.append(self.stack.pop())

    def handle_data(self, data):
        if self.stack and self.stack[-1] and self.stack[-1][-1]:
            self.stack[-1][-1][-1].append(data)


def _column(reverse, affirm):
    sides = []
    for cell in (reverse, affirm):
        words = re.findall("[a-z]+", cell.replace("o'connor", "oconnor"))
        words = ["ginsburg" if w=="ginsbug" else w for w in words]
        if words == ["none"]:
            words = []
        sides.append(tuple(sorted(words)))
    names = sides[0] + sides[1]
    if len(names) != len(_NAMES) or set(names) != _NAMES:
        return None
    return tuple(sides)


def parse(raw: bytes):
    """Return reverse/affirm tuples or None per model, experts 1–3 and actual."""
    reader = _Tables()
    try:
        html = raw.decode("utf-8")
    except UnicodeDecodeError:
        html = raw.decode("cp1252", errors="replace")
    reader.feed(html)
    reader.close()
    candidates = []
    for table in reader.tables:
        rows = [[" ".join("".join(cell).lower().replace("’", "'").split())
                 for cell in row] for row in table]
        for pos, row in enumerate(rows):
            if row[:4] == _HEADER and any("actual outcome" in r for r in rows[:pos+1]):
                candidates.append(rows[pos+1:])
    if len(candidates) != 1:
        raise ValueError("missing or ambiguous forecast table header")
    rows = candidates[0]
    sides = []
    for choice in ("reverse", "affirm"):
        positions = [i for i, row in enumerate(rows) if row == ["voting to " + choice]]
        if len(positions) != 1 or positions[0] + 1 >= len(rows):
            raise ValueError("missing or ambiguous vote row")
        cells = rows[positions[0]+1]
        if len(cells) not in (4, 5):
            raise ValueError("unexpected number of vote cells")
        # A nonstandard outcome may occupy the last column across both rows.
        sides.append(cells if len(cells) == 5 else cells + ["unresolved"])
    return [_column(r, a) for r, a in zip(*sides, strict=True)]
