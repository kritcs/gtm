"""Synthetic XLSX fragments only."""

import hashlib
import json
from zipfile import ZipFile

import pytest

from scripts import six_panel_check as panel


def workbook(path, fields, rows):
    fields = ["irrelevant", *reversed(fields)]
    xml = [f'<worksheet xmlns="{panel.NS[1:-1]}"><sheetData><row r="1"/><row r="2">']
    shared = []
    for i, field in enumerate(fields):
        xml.append(f'<c r="{chr(65+i)}2" t="s"><v>{i}</v></c>')
        shared.append(f'<si><t>{field.upper()}</t></si>')
    xml.append('</row>')
    for n, row in enumerate(rows, 3):
        xml.append(f'<row r="{n}"><c r="A{n}" t="e"><v>#DIV/0!</v></c>')
        for i, field in enumerate(fields):
            value = row.get(field)
            ref = f'{chr(65+i)}{n}'
            if isinstance(value, str):
                xml.append(f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>')
            elif value is not None:
                xml.append(f'<c r="{ref}"><v>{value}</v></c>')
        xml.append('</row>')
    xml.append('</sheetData></worksheet>')
    with ZipFile(path, 'w') as book:
        book.writestr('xl/worksheets/sheet1.xml', ''.join(xml))
        book.writestr('xl/sharedStrings.xml',
                      f'<sst xmlns="{panel.NS[1:-1]}">' + ''.join(shared) + '</sst>')


def fixture(root, households):
    cores = [(201612, 11, 6), (201607, "011", 1), (201701, 2, 1), (202608, 5, 4)]
    for i, (date, user, tenure) in enumerate(cores):
        workbook(root / f'frbny-sce-public-microdata{i}.xlsx', panel.CORE,
                 [dict(date=date, userid=user, tenure=tenure)])
    workbook(root / 'households.xlsx', panel.SPENDING, households)


def test_digest(tmp_path):
    fixture(tmp_path, [
        dict(date=202608, userid=5),
        dict(date=201612, userid=11, qsp3_1="1.0", qsp3_2=0, qsp3_8="NA", qsp3_9=-9,
             qsp4_1=100, qsp4_2=".", qsp4_3=0, qsp4_5="null", qsp4_7="12.50"),
        dict(date=201612, userid="002"),
        dict(date=201608, userid=11),
        dict(date=201604, userid=11),
        dict(date=202612, userid=5), {},
    ])
    expected = [
        [201608, 11, None, 2, [None]*9, [None]*7],
        [201612, 2, None, None, [None]*9, [None]*7],
        [201612, 11, 6, 6, [1, 0, None, None, None, None, None, None, -9],
         [100.0, None, 0.0, None, None, None, 12.5]],
        [202608, 5, 4, 1, [None]*9, [None]*7],
    ]
    digest = hashlib.sha256(json.dumps(expected, separators=(',', ':')).encode('ascii'))
    assert panel.check(tmp_path) == dict(core_rows=4, core_users=3, core_min=201607,
                                        core_max=202608, household_rows=4, household_users=3,
                                        household_min=201608, household_max=202608,
                                        sha256=digest.hexdigest())


@pytest.mark.parametrize("changes", [dict(userid="1.5"), dict(date=201613),
                                     dict(qsp3_9="0.25"), dict(qsp4_2="nan")])
def test_reject_invalid(tmp_path, changes):
    fixture(tmp_path, [dict(date=201608, userid=11) | changes])
    with pytest.raises(ValueError):
        panel.check(tmp_path)


def test_duplicates(tmp_path):
    fixture(tmp_path, [dict(date=201608, userid=11), dict(date=201608, userid="011")])
    with pytest.raises(ValueError, match="duplicate household"):
        panel.check(tmp_path)
    workbook(tmp_path / "frbny-sce-public-microdata3.xlsx", panel.CORE,
             [dict(date=201612, userid=11, tenure=3)])
    with pytest.raises(ValueError, match="duplicate core"):
        panel.check(tmp_path)


def test_year_boundary_and_no_history(tmp_path):
    fixture(tmp_path, [dict(date=201704, userid=11), dict(date=201704, userid=99)])
    expected = [
        [201704, 11, None, 10, [None]*9, [None]*7],
        [201704, 99, None, None, [None]*9, [None]*7],
    ]
    digest = hashlib.sha256(json.dumps(expected, separators=(',', ':')).encode('ascii'))
    assert panel.check(tmp_path)['sha256'] == digest.hexdigest()
