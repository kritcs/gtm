import csv
import io
import json
import re
import shutil
import subprocess

import pytest

from scripts import audience_packet as packet


def fixture_csv(size=10, **changes):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=packet.FIELDS)
    writer.writeheader()
    for i in range(size):
        row = dict(zip(packet.FIELDS, [900000+i, 11, 12, 8, "2099-01-01",
                                      5, 1, .2, -4, 10, 6, .6, -8], strict=True))
        writer.writerow({**row, **changes})
    return stream.getvalue()


def test_draw_independent_of_order_and_features():
    rows, names = packet.fiction()
    rows.extend(packet.read_features(io.StringIO(fixture_csv())))
    assert len(packet.draw(rows)) == 10
    assert packet.render(rows, names, True) == packet.render(rows[::-1], names, True)
    assert [r["product"] for r in packet.draw(rows)] == [
        r["product"] for r in packet.draw([{**r, "buyers": 5} for r in rows])]
    assert [r["product"] for r in packet.draw(rows[:10])] == [
        910005, 910001, 910003, 910006, 910000, 910007, 910009, 910004, 910002, 910008]
    for bad in (rows[:9], rows + rows[:1]):
        with pytest.raises(ValueError):
            packet.draw(bad)


@pytest.mark.parametrize("change", [
    {"alt_qty": "nan"}, {"outgoing_qty": "inf"}, {"date": "<script>"},
    {"type": "Product name"}, {"department": ""}, {"buyers": 51},
    {"alt_last_day": 0}, {"outgoing_last_day": -61}, {"alt_type_qty": 11},
    {"alt_type_frac": 1.01}, {"product": "123.5"},
])
def test_bad_values(change):
    with pytest.raises(ValueError):
        packet.read_features(io.StringIO(fixture_csv(**change)))


def test_schema_rejects_extra_or_missing_columns():
    data = fixture_csv()
    for bad in (data.replace("product,", "product,label,"), data.replace("type,", "", 1),
                data.replace("department,", "type,", 1), data.rstrip() + ",extra"):
        with pytest.raises(ValueError):
            packet.read_features(io.StringIO(bad))


def test_archive_synthetic_only(tmp_path, monkeypatch):
    pa = pytest.importorskip("pyarrow")
    pq = pytest.importorskip("pyarrow.parquet")
    path = tmp_path / "fake.parquet"
    pq.write_table(pa.table(dict(product_type_no=[11, 11], product_type_name=["<Scarf>"]*2,
                                 department_no=[12, 12], department_name=["DeptFoo", "DeptBar"],
                                 detail_desc=["private"]*2)), path)
    monkeypatch.setattr(packet, "CATALOG", path)
    monkeypatch.setattr(packet, "ROOT", tmp_path)
    source = tmp_path / "card_features.csv"
    source.write_text(fixture_csv())
    with pytest.raises(ValueError, match="728"):
        packet.build(False)
    source.write_text(fixture_csv(728))
    page = packet.build(False).read_text()
    assert page.count("&lt;Scarf&gt;") == page.count("Department 12") == 10
    assert "RETROSPECTIVE ARCHIVE" in page
    for word in ("private", "DeptFoo", "DeptBar", "outgoing", "alt_", "product_type", "@@"):
        assert word not in page
    assert not re.search(r"900[0-7]\d\d", page)
    assert "<td>20.0%</td><td>60.0%</td>" in page
    assert "<td>60.0%</td><td>20.0%</td>" in page
    assert "<td>4.0 days</td>" in page


def test_demo_offline(tmp_path, monkeypatch):
    monkeypatch.setattr(packet, "ROOT", tmp_path)
    monkeypatch.setattr(packet, "CATALOG", tmp_path / "missing")
    page = packet.build(True).read_text()
    assert page.count("<article ") == 10 and page.count('type="radio"') == 30
    assert "FICTITIOUS DEMO" in page and "Do not use for real elicitation" in page
    assert "Ex post knowledge contaminates the archive" in page
    assert "default-src 'none'" in page
    assert all(token not in page for token in ("http:", "https:", "fetch(", "localStorage", "91000"))


@pytest.mark.skipif(not shutil.which("node"), reason="Optional JS smoke test requires Node")
def test_local_export():
    script = packet.render(*packet.fiction(), True).split("<script>")[1].split("</script>")[0]
    harness = """
const buttons = {}, choices = [], panels = Array.from({length:10}, (_,i) => ({
  querySelector: () => choices[i] && {value:choices[i]}
}));
const document = {
  querySelectorAll: () => panels,
  querySelector: id => buttons[id] = {},
  createElement: () => ({click() {}})
};
const URL = {createObjectURL: file => file.text().then(text => console.log(text)),
             revokeObjectURL: () => {}};
const setTimeout = fn => fn();
"""
    actions = """
if (!save.disabled || !back.disabled) throw Error('initial state');
for (let n=0; n<10; n++) {
  if (panels[n].hidden || !save.disabled) throw Error('navigation');
  choices[n] = ['A','B','pass'][n%3];
  document.onchange();
  if (n < 9) next.onclick();
}
if (save.disabled || !next.disabled) throw Error('completion');
back.onclick();
choices[8] = 'A';
document.onchange();
save.onclick();
"""
    result = json.loads(subprocess.check_output(["node", "-e", harness+script+actions]))
    assert result["illustrationOnly"] and result["mode"] == "FICTITIOUS DEMO"
    assert len(result["deck"]) == 64
    assert result["answers"] == [
        dict(card=i, pick=p) for i, p in enumerate(["A","B","pass"]*2+["A","B","A","A"], 1)]
