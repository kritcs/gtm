"""61a. Same rules as 61 after two spelling and separator repairs. Predict >=65 listed cases, >=60 fully linked cases with two expert
ballots, exact agreement on every complete vector and >=40 cases with
nonconstant expert shares. Hold iff each stated condition. Register before
running. Structure only. Do not publish ballot files, identities or text.
"""
import collections, hashlib, html, io, json, os, re, tarfile, time, csv
from pathlib import Path
import requests
from scripts import court_check

ROOT = Path("runs/third/court")
URL = "https://wusct.wustl.edu/"
NAMES = sorted("rehnquist stevens oconnor scalia kennedy souter thomas ginsburg breyer".split())


def get(url, name):
    dst = ROOT / name
    if not dst.exists():
        time.sleep(.55)
        r = requests.get(URL+url, timeout=18)
        r.raise_for_status()
        with dst.open("xb") as f:
            f.write(r.content)
    return dst.read_bytes()


def clean(s):
    return " ".join(html.unescape(re.sub("<[^>]+>", " ", s)).split()).lower()


def parse(raw):
    s = raw.decode('cp1252', errors='replace').lower()
    head = clean(s.split('voting to')[0])
    if "actual outcome" not in head or "forecasting model expert one expert two expert three" not in head:
        raise ValueError("layout")
    cols = []
    for side in ("reverse", "affirm"):
        x = re.findall(r'voting to '+side+r'\s*</td>\s*</tr>\s*<tr[^>]*>(.*?)</tr>', s, re.S)
        if len(x)!=1:
            raise ValueError("vote row")
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", x[0], re.S)
        if len(cells) not in (4,5):
            raise ValueError("width")
        cols.append([tuple(sorted(clean(c).replace('souter,thomas','souter thomas').replace('ginsbug','ginsburg').replace("o’connor","oconnor").replace("o'connor","oconnor").split()))
                     if clean(c)!="none" else () for c in cells] + [("missing",)]*(5-len(cells)))
    return [(a,b) if sorted(a+b)==NAMES else None for a,b in zip(*cols)]


def run():
    os.umask(0o077)
    ROOT.mkdir(parents=True, exist_ok=True)
    idx=get("cases.php.html","index.html")
    ids=sorted({int(i) for i in re.findall(rb'cases.php@id=(\d+)\.html',idx)})
    packed=get("media/final.tar.gz","final.tar.gz")
    with tarfile.open(fileobj=io.BytesIO(packed)) as t:
        with t.extractfile("final/final5.csv") as fp:
            meta=list(csv.DictReader(io.StringIO(fp.read().decode('latin1'))))
    keys=collections.Counter(r["docket"].strip() for r in meta if r["term"]=="2002")
    d=collections.Counter(listed=len(ids))
    hist=collections.Counter()
    records={}
    for ident in ids:
        try:
            raw=get(f"cases.php@id={ident}.html",f"{ident}.html")
        except requests.RequestException:
            d["fetch_failed"]+=1
            continue
        p=[]
        for reader in (parse,court_check.parse):
            try:
                p.append(reader(raw))
            except ValueError as exc:
                d[str(exc)]+=1
                p.append(None)
        if p[0]!=p[1]:
            d["disagree"]+=1
            if p.count(None)==0:
                for i,(a,b) in enumerate(zip(*p)):
                    if a!=b:
                        d["mismatch_col_"+str(i)]+=1
            continue
        if not p[0]:
            d['unreadable']+=1
            continue
        date=re.search(r'([A-Z][a-z]+ \d+, 200[23])\s*\(([^()]+)\)',raw.decode('latin1'))
        docket=date[2].strip() if date else ""
        experts=[e for e in p[0][1:4] if e]
        hist[len(experts)]+=1
        model,actual=p[0][0],p[0][-1]
        d['model']+=bool(model)
        d['actual']+=bool(actual)
        d['dated']+=bool(date)
        d['linked_input']+=keys[docket]==1
        d['agreed_columns']+=sum(x is not None for x in p[0])
        if model and len(experts)>=2 and date:
            d['eligible']+=1
            d['fully_linked']+=bool(actual)
            d['eligible_with_inputs']+=keys[docket]==1
            d['varying']+=len({sum(j in a for a,b in experts) for j in NAMES})>1
        records[ident]=dict(date=date[1] if date else None,docket=docket,votes=p[0])
    out=json.dumps(records,sort_keys=True).encode()
    (ROOT/'vectors.json').write_bytes(out)
    print(json.dumps(dict(counts=d,experts=hist,sha=hashlib.sha256(out).hexdigest(),
                          archive=hashlib.sha256(packed).hexdigest(),
                          index=hashlib.sha256(idx).hexdigest()),indent=1))


if __name__=="__main__":
    run()
