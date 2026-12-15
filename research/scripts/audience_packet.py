"""Illustration only. No prediction or scoring. Never elicit real advice here.
Run from research with --demo (no data) or --archive (development features).
"""
import argparse
import csv
import hashlib
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path("runs/next")
CATALOG = Path("data/relbench/rel-hm/db/article.parquet")
SIDES = ("outgoing", "alt")
METRICS = ("qty", "type_qty", "type_frac", "last_day")
FIELDS = ["product", "type", "department", "buyers", "date"] + [
    f"{side}_{m}" for side in SIDES for m in METRICS
]


def read_features(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != FIELDS:
        raise ValueError("Expected only the fixed card_features.csv columns in order")
    rows = []
    for raw in reader:
        if None in raw or None in raw.values():
            raise ValueError("Malformed row")
        row = {k: int(raw[k]) for k in FIELDS[:4]}
        row["date"] = date.fromisoformat(raw["date"]).isoformat()
        if not 5 <= row["buyers"] <= 50:
            raise ValueError("Early support outside design")
        for side in SIDES:
            q, t, share, last = (float(raw[f"{side}_{m}"]) for m in METRICS)
            if not (1 <= q < float("inf") and 0 <= t <= q and
                    0 <= share <= 1 and -60 <= last <= -1):
                raise ValueError("Invalid aggregate")
            row[side] = (q, t, share, last)
        rows.append(row)
    return rows


def token(purpose, product):
    return hashlib.sha256(f"audience-v1:20261215:{purpose}:{product}".encode()).digest()


def draw(rows):
    if len(rows) < 10 or len({r["product"] for r in rows}) != len(rows):
        raise ValueError("Need at least ten distinct launches and no duplicates")
    return sorted(rows, key=lambda r: token("draw", r["product"]))[:10]


def categories(path):
    """Read only static category columns. Ambiguous or missing names stay unnamed."""
    import pyarrow.parquet as pq

    names = {}
    source = pq.ParquetFile(path)
    for field, stem in (("type", "product_type"), ("department", "department")):
        columns = [stem + "_no", stem + "_name"]
        if not set(columns) <= set(source.schema_arrow.names):
            continue
        groups = {}
        for batch in source.iter_batches(columns=columns):
            for code, name in zip(*[c.to_pylist() for c in batch.columns]):
                if code is not None and isinstance(name, str) and name.strip():
                    groups.setdefault(int(code), set()).add(name.strip())
        names.update({(field, code): next(iter(values))
                      for code, values in groups.items() if len(values) == 1})
    return names


def fiction():
    items = ["Cloud cape", "Comet boots", "Orbit scarf", "Moon gloves", "Meteor vest",
             "Solar hat", "Star socks", "Aurora belt", "Nebula coat", "Eclipse wrap"]
    names = {("type", i): item for i, item in enumerate(items)}
    names.update({("department", 0): "Sky travel", ("department", 1): "Lunar leisure"})
    rows = []
    for i in range(10):
        q, t = 15 + i, 1 + i % 4
        p, u = 24 - i, 5 + i % 5
        rows.append(dict(product=910000+i, type=i, department=i%2, buyers=7+4*i,
                         date=f"2099-{i+1:02}-01", outgoing=(q,t,t/q,-2-i),
                         alt=(p,u,u/p,-14+i)))
    return rows, names


def card(number, row, names):
    def category(field):
        return escape(names.get((field, row[field]), f"{field.title()} {row[field]}"))

    def stats(values):
        q, t, share, last = values
        return [f"{q:.1f}", f"{t:.1f}", f"{share:.1%}", f"{-last:.1f} days"]

    sides = SIDES[::-1] if token("side", row["product"])[-1] & 1 else SIDES
    labels = ["Items bought", "Items of this type", "Share of this type", "Since last purchase"]
    table = "".join(f"<tr><th>{label}</th><td>{a}</td><td>{b}</td></tr>"
                    for label, a, b in zip(labels, *(stats(row[s]) for s in sides), strict=True))
    buttons = "".join(f'<label><input type="radio" name="q{number}" value="{v}">{title}</label>'
                      for v, title in [("A", "Group A"), ("B", "Group B"), ("pass", "Pass")])
    return f"""<article {'hidden' if number > 1 else ''}>
    <small>LAUNCH {number:02} / 10 &nbsp; · &nbsp; {escape(row['date'])}</small>
    <h2>{category('type')}</h2>
    <div>{category('department')} &nbsp; · &nbsp; {row['buyers']} early buyers</div>
    <table><thead><tr><th>Mean per shopper · prior 60 days</th><th>A</th><th>B</th></tr></thead>
    <tbody>{table}</tbody></table>
    <fieldset><legend>Which group of 20 will have more first buyers of this product in the next 28 days?</legend>
    <div class="choices">{buttons}</div></fieldset></article>"""


PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'">
<title>Audience choices · Illustration only</title>
<style>
*{box-sizing:border-box}body{background:#f4f4ee;color:#183b37;font:16px/1.45 system-ui;margin:0}
main{max-width:680px;margin:auto;padding:4vh 14px}small,strong{font:bold .8rem monospace;letter-spacing:.06em}
h1,h2{font:normal 2.3rem Georgia;margin:6px 0}aside{background:#ffebce;color:#723609;padding:12px;border-radius:8px;font-size:.92rem}
article{background:white;border:1px solid #d2ded8;margin:16px 0;padding:clamp(12px,4vw,28px);border-radius:14px}
table{width:100%;border-collapse:collapse;margin:20px 0;font-size:.9rem;font-variant-numeric:tabular-nums}
th,td{text-align:right;padding:8px 4px;border-bottom:1px solid #dae3df;width:23%}
th:first-child{text-align:left;font-weight:400;width:54%}thead{background:#ebf4ef}
fieldset,legend{padding:0;border:0;margin:0;min-width:0}legend{font-weight:600}
nav,.choices{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-top:12px}
button,label{font:600 .92rem system-ui;background:white;border:1px solid #96b1aa;color:inherit;border-radius:8px;padding:12px 4px;cursor:pointer}
button{padding:12px}label{text-align:center;flex:1}input{accent-color:#184e43;vertical-align:middle;margin:0 5px 2px 0}
label:has(:checked),button:not(:disabled):hover,#save:enabled{background:#184e43;color:white}
button:disabled{opacity:.5;cursor:default}footer{margin-top:18px;font-size:.85rem}
@media(max-width:420px){main{padding:12px 8px}label,button,table{font-size:.8rem}}
</style>
<main><strong>ILLUSTRATION ONLY · @@MODE@@</strong><h1>Choose the final 20</h1>
<aside>Do not use for real elicitation. Ex post knowledge contaminates the archive.
Retrospective category labels are illustrative. @@NOTE@@</aside>
<p>Both shortlists share 80 shoppers. Compare the two groups competing for the remaining places.
Pass if you cannot tell.</p>
<noscript>Enable JavaScript to navigate and export this offline demo.</noscript>
<section aria-live="polite">@@CARDS@@</section>
<nav><button id="back">Previous</button><span id="count" role="status"></span><button id="next">Next</button></nav>
<footer><button id="save" disabled>Export JSON</button>
Complete all ten to download locally. Nothing is sent. Reloading clears choices.</footer>
</main>
<script>
const cards = [...document.querySelectorAll('article')];
const back = document.querySelector('#back'), next = document.querySelector('#next');
const save = document.querySelector('#save'), count = document.querySelector('#count');
let index = 0;
function answers() {
  return cards.map((card, i) => ({card:i+1, pick:card.querySelector(':checked')?.value}));
}
function show(i) {
  index = i;
  cards.forEach((card, n) => card.hidden = n !== i);
  back.disabled = i === 0;
  next.disabled = i === cards.length-1;
  const done = answers().filter(a => a.pick).length;
  count.textContent = done + ' / 10 answered';
  save.disabled = done !== cards.length;
}
back.onclick = () => show(index-1);
next.onclick = () => show(index+1);
document.onchange = () => show(index);
save.onclick = () => {
  const data = {illustrationOnly:true, mode:'@@MODE@@', deck:'@@HASH@@', answers:answers()};
  const file = new Blob([JSON.stringify(data,null,2)], {type:'application/json'});
  const link = document.createElement('a');
  link.href = URL.createObjectURL(file);
  link.download = 'illustration-@@HASH@@.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
show(0);
</script></html>"""


def render(rows, names, demo):
    cards = "\n".join(card(i, r, names) for i, r in enumerate(draw(rows), 1))
    mode = "FICTITIOUS DEMO" if demo else "RETROSPECTIVE ARCHIVE"
    note = ("All examples and figures are invented." if demo else
            "These historical launches have already been studied.")
    digest = hashlib.sha256((mode + cards).encode()).hexdigest()
    return (PAGE.replace("@@MODE@@", mode).replace("@@NOTE@@", note)
            .replace("@@HASH@@", digest).replace("@@CARDS@@", cards))


def build(demo):
    if demo:
        rows, names = fiction()
    else:
        with (ROOT / "card_features.csv").open(newline="") as stream:
            rows = read_features(stream)
        if len(rows) != 728:
            raise ValueError("Expected the complete 728-launch development roster")
        names = categories(CATALOG)
    page = render(rows, names, demo)
    ROOT.mkdir(exist_ok=True, parents=True)
    output = ROOT / ("demo.html" if demo else "archive.html")
    output.write_text(page, encoding="utf-8")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", action="store_true")
    group.add_argument("--archive", action="store_true")
    print(build(parser.parse_args().demo))
