"""Only synthetic in-memory workbooks. No local SCE files required."""
from hashlib import sha256
from io import BytesIO
import json

import numpy as np
import pandas as pd
import pytest

from scripts import six_demog as demog


@pytest.fixture
def archive(monkeypatch):
    xl = pytest.importorskip("openpyxl")
    files = {}
    pins = {}

    class Memory:
        def __truediv__(self, key):
            self.key = key
            return self

        def open(self, mode):
            assert mode == "rb"
            return BytesIO(files[self.key])

    monkeypatch.setattr(demog, "DATA", Memory())
    monkeypatch.setattr(demog, "PINS", pins)

    def add(name, rows, header=None):
        book = xl.Workbook()
        sheet = book.active
        sheet.title = "Data"
        sheet.append(["test"])
        fields = demog.SPEND if name == demog.SCE else demog.CORE
        sheet.append(header or ["date", "userid", *map(str.upper, fields)])
        for row in rows:
            sheet.append(row)
        stream = BytesIO()
        book.save(stream)
        files[name] = stream.getvalue()
        pins[name] = sha256(files[name]).hexdigest()

    return add


def roster(*ids):
    return pd.DataFrame({"wave": [202304] * len(ids), "u": ids}, index=list(reversed(ids)))


def test_clock_alignment_and_encoding(archive):
    archive("later", [[202303, 1, 45, 1, 3, 5], [202304, 2, 20, 5, 1, 11],
                      [202305, 2, 37, 4, 1, 6], [202401, "bad", 30, 4, 2, 8]])
    archive("earlier", [[202212, 1, 18, 9, 2, None], [202301, 3, 100, 8, 1, 11]])
    archive(demog.SCE, [[202304, 1, 2, 1.5], [202304, 2, 1, 0],
                        [202304, 3, 1, 10], [202308, 1, 1, 40]])
    x, audit = demog.features(roster(3, 1, 2), 202312)
    assert x.dtype == np.float64
    np.testing.assert_allclose(x, [
        [10, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 11, 0, np.log1p(10), 0, 1],
        [1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, -np.log1p(1.5), 0, 2],
        [0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0],
    ])
    assert audit["rows"] == 3 and len(audit["columns"]) == 16
    assert audit["valid"]["q47"] == 1 and audit["with_prior"] == 2
    json.dumps(audit, allow_nan=False)


def test_invalid_and_missing(archive):
    archive("core", [[202301, 1, 17, 2.1, True, 12], [202301, 2, 101, 0, 4, "na"]])
    archive(demog.SCE, [[202304, 1, 1, -1], [202304, 2, 0, 4], [202304, 3, ".", "inf"]])
    x, a = demog.features(roster(1, 2, 3), 202304)
    assert np.all(x[:, [1, 6, 10, 12, 14]] == 1)
    assert np.all(x[:, 13] == 0)
    assert a["invalid"]["qsp2"] == 2 and a["valid_growth"] == 0
    for k in a["valid"]:
        assert a["valid"][k] + a["invalid"][k] == a["available"][k] == 3 - a["missing"][k]


def test_stops(archive):
    for df, end in [(roster(1, 1), 202304), (roster(1), 202303)]:
        with pytest.raises(ValueError, match="origin"):
            demog.features(df, end)
    for d, reason in [(202212, "earlier"), (202304, "duplicate"), (202308, "unmatched")]:
        archive(demog.SCE, [[d, 1, 1, 2]] * 2)
        with pytest.raises(ValueError, match=reason):
            demog.features(roster(1), 202304)
    archive(demog.SCE, [], ["date", "userid", "qsp1", "QSP1", "qsp2"])
    with pytest.raises(ValueError, match="ambiguous"):
        demog.features(roster(1), 202304)
    demog.PINS[demog.SCE] = "bad"
    with pytest.raises(ValueError, match="pin mismatch"):
        demog.features(roster(1), 202304)
