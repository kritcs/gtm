"""GJP administrative-time positive control, DOI 10.7910/DVN/BPCDH5.

Preregister before score. F1 predicts >=60 matched questions in >=30 proxy
families. F2 predicts both disjoint five-person panels beat each of the
past rate, past TF-IDF logistic and matched misplaced panel by >=.01 mean
binary Brier on that same set, with positive lower 2.5th family bootstrap
percentiles for all six paired gains. F2 requires F1. F3 predicts >=20
matched questions in >=10 families with an explicit future window and
both panels beating each of rate, text and misplaced by >0 there.
Each condition is mandatory for the respective hold, else fail.
No inference about founder skill, news independence or learning trust.
"""
import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression

DATA = Path("data/next")
OUT = Path("runs/next")
HASHES = {
    2917330: "1f64e5483741e656ddc667b310799e9aec8a8c5dbb7e12f9af5c5a60fd146286",
    2917350: "adfc00ea8255a14542a6a2128e67b9902d182d7ec53b701d1343c9a6eb61c2b1",
    2917351: "a070cc0e87eda8aba63058669308b41022b38f4030e421ee34173528cbb9e2b2",
    2917352: "00b7556e82a80c130d187daea77aa7e1ef56e21a5b34075205c5610161157363",
    2917353: "bcd56cfbf187ebceb6db1220ce8ea1a9759a67287f9921879379da7505085c17",
    2917354: "3a048cf59585d1106b75e5c334dd33860cfe006b5878f263fe68dcb6b92e7e23",
}
EDIT = re.compile(r"\b(edit(ed)?|revis(ed|ion)|amend(ed|ment)|clarifi\w*|"
                  r"updated?|correction|corrected|erratum|extension|extended)\b", re.I)
WINDOW = re.compile(r"\bbetween (\d{1,2} [a-z]+ 20\d\d) and (\d{1,2} [a-z]+ 20\d\d)\b", re.I)


def inputs(fetch=False):
    DATA.mkdir(parents=True, exist_ok=True)
    for key, expected in HASHES.items():
        dest = DATA / str(key)
        path = dest
        if fetch and not dest.exists():
            path = dest.with_suffix(".part")
            subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(path),
                            f"https://dataverse.harvard.edu/api/access/datafile/{key}"], check=True)
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                raise ValueError(f"Different archive bytes for {key}")
        if path != dest:
            path.replace(dest)


def day(s, fmt="%m/%d/%y"):
    try:
        return datetime.strptime(s, fmt).date()
    except ValueError:
        return None


def metadata(q):
    start = day(q["date_start"])
    dates = [day(q["date_to_close"]), day(q["date_suspend"].split(" ")[0]), day(q["date_closed"])]
    planned, suspend, closed = [(d-start).days if d and start else None for d in dates]
    window = WINDOW.search(q["q_text"])
    left, right = [day(s, "%d %B %Y") for s in window.groups()] if window else (None, None)
    future = bool(left and right and start and (left-start).days >= 4 and left < right)
    edit = bool(EDIT.search(q["q_text"]+" "+q["q_desc"]) or "**" in q["q_text"])
    reason = ""
    if (q["q_type"], q["n_opts"], q["options"].strip()) != ("0", "2", "(a) Yes, (b) No"):
        reason = "format"
    elif not start or not q["q_text"].strip() or planned is None or planned < 10:
        reason = "prompt_or_horizon"
    elif edit:
        reason = "possible_edit"
    donor = not reason
    if donor:
        if q["q_status"].lower() != "closed" or q["outcome"] not in ("a", "b"):
            reason = "unresolved"
        elif suspend is None or closed is None or min(suspend, closed) < 10:
            reason = "short_or_unknown_buffer"
    return dict(id=q["ifp_id"], start=start, close=dates[2], planned=planned,
                suspend_days=suspend, close_days=closed, future=future, edit=edit,
                donor=donor, reason=reason)


def responses(eligible):
    # Retain earliest time across years and conditions, including revisions.
    seen = {}
    for year in range(1, 5):
        with (DATA / str(2917350+year)).open(newline="") as f:
            rows = csv.reader(f, delimiter="\t")
            header = next(rows)
            ix = [header.index(k) for k in ("ifp_id", "user_id", "timestamp", "fcast_date",
                                            "ctt", "fcast_type", "forecast_id", "answer_option", "value")]
            for row in rows:
                if row[ix[0]] not in eligible:
                    continue
                q, user, stamp, date, arm, typ, fid, opt, val = (row[i] for i in ix)
                if not user.isdigit():
                    continue
                key = q, user
                if day_invalid(stamp):
                    stamp = ""
                if key not in seen or stamp < seen[key][0]:
                    seen[key] = stamp, []
                if stamp == seen[key][0]:
                    seen[key][1].append(((year, fid, date, arm, typ), opt, val))
    return seen


def day_invalid(s):
    return not re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", s)


def parse_first(stamp, pair, start):
    if len(pair) != 2 or pair[0][0] != pair[1][0] or sorted(r[1] for r in pair) != ["a","b"]:
        return "ambiguous", None
    (_, fid, date, arm, typ), _, _ = pair[0]
    if typ != "0" or arm not in {"1a", "1b"}:
        return "condition_or_revision", None
    d = day(stamp, "%Y-%m-%d %H:%M:%S")
    if not d or d.isoformat() != date or not fid:
        return "invalid_time_or_id", None
    lag = (d-start).days
    if lag < 0 or lag > 2:
        return "before" if lag < 0 else "late", None
    try:
        a, b = [float(r[2]) for r in sorted(pair)]
    except ValueError:
        return "invalid_value", None
    if not (0 <= a <= 1 and 0 <= b <= 1 and abs(a+b-1) <= 1e-6):
        return "invalid_value", None
    return f"day{lag}", a


def panels(meta):
    pool = defaultdict(list)
    counts = defaultdict(Counter)
    for (q,u), (stamp,pair) in responses({k for k,v in meta.items() if v["donor"]}).items():
        reason, a = parse_first(stamp, pair, meta[q]["start"])
        counts[q][reason] += 1
        if a is not None:
            pool[q].append((stamp,u,a))
    out = {}
    for k,v in meta.items():
        v.update(counts[k])
        v["n"] = len(pool[k])
        if v["n"] < 10:
            v["reason"] = v["reason"] or "coverage"
        else:
            # Pair adjacent responses, assign parity using a deterministic coin.
            a,b = [],[]
            ten = sorted(pool[k])[:10]
            for i in range(0,10,2):
                flip = hashlib.sha256(f"{k}/{i}".encode()).digest()[0] % 2
                a.append(ten[i+flip][2])
                b.append(ten[i+1-flip][2])
            out[k] = float(np.mean(a)), float(np.mean(b))
            v.update(first=ten[0][0], tenth=ten[-1][0])
    return out


def terms(s):
    return set(re.findall("[a-z]{3,}", s.lower())) - ENGLISH_STOP_WORDS - {
        "january","february","march","april","may","june","july","august",
        "september","october","november","december","time","point"}


def related(a,b):
    return a == b or len(a & b) >= max(2, .5*min(len(a),len(b)))


def families(words):
    # Post-hoc dependence grouping only. Never use future transitive links to predict.
    group = {k:k for k in words}
    for k in words:
        for j in words:
            if k < j and group[k] != group[j] and related(words[k],words[j]):
                old, new = sorted([group[k],group[j]], reverse=True)
                group = {i:new if g == old else g for i,g in group.items()}
    return group


def match(k, meta, words, available):
    v = meta[k]
    candidates = []
    for j in available:
        w = meta[j]
        lag = (v["start"]-w["start"]).days
        ratio = max(v["planned"],w["planned"])/min(v["planned"],w["planned"])
        if 0 <= lag <= 90 and ratio <= 2 and not related(words[k],words[j]):
            candidates.append((lag,ratio,j))
    return min(candidates)[2] if candidates else None


def predict(k, meta, raw, words):
    history = [j for j,v in meta.items() if v["donor"] and v["close"]
               and v["close"] < meta[k]["start"] and v["start"] < v["close"]
               and raw[j]["q_status"].lower() == "closed" and raw[j]["outcome"] in {"a","b"}
               and not related(words[j],words[k])]
    y = [int(raw[j]["outcome"]=="a") for j in history]
    rate = (1+sum(y))/(2+len(y))
    text = rate
    if len(set(y)) == 2:
        vec = TfidfVectorizer(ngram_range=(1,2), stop_words="english")
        x = vec.fit_transform(raw[j]["q_text"] for j in history)
        model = LogisticRegression(C=1, max_iter=500, tol=1e-7).fit(x,y)
        text = float(model.predict_proba(vec.transform([raw[k]["q_text"]]))[0,1])
    return dict(rate=rate,text=text),len(y)


ARMS = ("rate","text","wrong","a","b")


def score(meta, raw, words, pool):
    scores = []
    for k,v in meta.items():
        if v["reason"]:
            continue
        p,n = predict(k,meta,raw,words)
        p.update(a=pool[k][0],b=pool[k][1],wrong=pool[v["match"]][0])
        y = int(raw[k]["outcome"]=="a")
        scores.append(dict(id=k,family=v["family"],future=v["future"],match=v["match"],
                           start=v["start"],history=n,y=y,**p,
                           **{"loss_"+j:(p[j]-y)**2 for j in ARMS}))
    return scores


def report(rows):
    groups = sorted({r["family"] for r in rows})
    stats = dict(n=len(rows),families=len(groups),donors=len({r["match"] for r in rows}))
    if not rows:
        return stats
    size = np.zeros(len(groups))
    sums = np.zeros((len(groups),len(ARMS)))
    for r in rows:
        i = groups.index(r["family"])
        size[i] += 1
        sums[i] += [r["loss_"+j] for j in ARMS]
    losses = sums.sum(axis=0)/len(rows)
    stats["brier"] = dict(zip(ARMS,losses.tolist()))
    ix = np.random.default_rng(20261215).integers(len(groups),size=(5000,len(groups)))
    boots = sums[ix].sum(axis=1)/size[ix].sum(axis=1)[:,None]
    gains = {}
    for i in [3,4]:
        for j in range(i):
            lo,hi = np.quantile(boots[:,j]-boots[:,i],[.025,.975])
            gains[ARMS[j]+"_minus_"+ARMS[i]] = dict(delta=float(losses[j]-losses[i]),
                                                     lo=float(lo),hi=float(hi))
    stats["paired"] = gains
    return stats


def summary(scores):
    full = report(scores)
    strict = report([r for r in scores if r["future"]])
    f1 = full["n"] >= 60 and full["families"] >= 30
    f2 = f1 and all(v["delta"] >= .01 and v["lo"] > 0 for k,v in full["paired"].items()
                    if k != "a_minus_b")
    f3 = strict["n"] >= 20 and strict["families"] >= 10 and all(
        v["delta"] > 0 for k,v in strict["paired"].items() if k != "a_minus_b")
    return dict(full=full,future=strict,F1=f1,F2=f2,F3=f3)


def write(name, rows):
    with (OUT / f"forecast_{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f,fieldnames=sorted({k for r in rows for k in r}))
        w.writeheader()
        w.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("fetch","audit","score"))
    mode = parser.parse_args().mode
    inputs(mode=="fetch")
    if mode=="fetch":
        return
    OUT.mkdir(parents=True,exist_ok=True)
    with (DATA / "2917330").open(encoding="latin1",newline="") as f:
        rows = list(csv.DictReader(f))
    raw = {r["ifp_id"]:r for r in rows}
    if len(raw) != len(rows):
        raise ValueError("duplicate question")
    meta = {k:metadata(q) for k,q in raw.items()}
    words = {k:terms(raw[k]["q_text"]) for k,v in meta.items() if v["donor"]}
    groups = families(words)
    pool = panels(meta)
    for k,v in meta.items():
        if not v["reason"]:
            v["family"] = groups[k]
            v["match"] = match(k,meta,words,pool)
            if not v["match"]:
                v["reason"] = "unmatched"
    write("audit",list(meta.values()))
    if mode=="score":
        scores = score(meta,raw,words,pool)
        write("scores",scores)
        result = summary(scores)
        result["eligibility"] = Counter(v["reason"] or "included" for v in meta.values())
        output = json.dumps(result,indent=2,allow_nan=False)
        (OUT / "forecast_summary.json").write_text(output+"\n")
        print(output)


if __name__ == "__main__":
    main()
