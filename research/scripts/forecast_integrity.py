"""Registration 24 archive integrity follow-up, frozen before this replay.

I1 predicts nonempty matched scores, exact cohort/label/family/match agreement,
all A/B/misplaced probabilities within 1e-12 of both replays, identical first
ten records and matches across replays for every scored target and used donor,
and no selected identifier/date flags. I2 predicts all six control-minus-panel
mean Brier gains >0 after deleting the largest family. I3 predicts all six >0
in every opening year with >=2 years represented. Otherwise each fails.
I2/I3 require agreement of the full reconstruction with saved scores.
Exploratory reuse of the same archive. No F gate changes or model fitting.
"""
import csv
import hashlib
import json
import re
import sqlite3
import tempfile
from collections import Counter
from datetime import datetime, timedelta
from itertools import groupby
from pathlib import Path

if __package__:
    from . import early_forecast as F
else:
    import early_forecast as F


def number(s):
    return (s.lstrip("0") or "0") if re.fullmatch("[0-9]+", s) else None


def valid(stamp):
    if F.day_invalid(stamp):
        return False
    try:
        datetime.fromisoformat(stamp)
        return True
    except ValueError:
        return False


def ingest(db, meta, files, forecast_number=number):
    db.executescript("""
        PRAGMA cache_size=-32768;
        PRAGMA temp_store=FILE;
        PRAGMA threads=1;
        CREATE TABLE ids(year, fid, owner, opt);
        CREATE TABLE records(q,u,s,d,arm,typ,fid,opt,v,year,ok,uid,num);
    """)
    counts = {}
    for year, path in files:
        c = counts[year] = Counter()
        with path.open(newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                q,u,s,d,arm,typ,fid,opt,v = (r[k] for k in (
                    "ifp_id","user_id","timestamp","fcast_date","ctt",
                    "fcast_type","forecast_id","answer_option","value"))
                c["rows"] += 1
                uid, num = number(u), forecast_number(fid)
                ok = valid(s)
                c["bad_shape" if F.day_invalid(s) else "valid" if ok else "bad_calendar"] += 1
                c["date_disagrees"] += int(ok and s[:10] != d)
                for name, raw, key in (("user",u,uid),("forecast",fid,num)):
                    c[name+"_nonnumeric"] += key is None
                    c[name+"_padded"] += key is not None and raw != key
                if num is not None:
                    owner = json.dumps([q,u,s,d,arm,typ,fid], separators=(",",":"))
                    db.execute("INSERT INTO ids VALUES(?,?,?,?)",(year,num,owner,opt))
                if q not in meta or not meta[q]["donor"]:
                    c["outside_donor"] += 1
                elif not u.isdigit():
                    c["skipped_user"] += 1
                else:
                    c["retained_rows"] += 1
                    db.execute("INSERT INTO records VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                               (q,u,s,d,arm,typ,fid,opt,v,year,ok,uid,num))
        db.commit()
    # A forecast can span multiple options. Check owners even outside the donor pool.
    db.executescript("""
        CREATE INDEX by_id ON ids(year,fid);
        CREATE TABLE conflicts AS SELECT year,fid,
          min(owner)!=max(owner) AS reused, count(*)!=count(distinct opt) AS repeated
          FROM ids GROUP BY year,fid HAVING reused OR repeated;
        CREATE UNIQUE INDEX bad ON conflicts(year,fid);
        CREATE TABLE aliases AS SELECT uid FROM records WHERE uid IS NOT NULL
          GROUP BY uid HAVING min(u)!=max(u);
        CREATE UNIQUE INDEX alias ON aliases(uid);
        CREATE INDEX ordered ON records(q,u,s);
    """)
    for year, n, reused, repeated in db.execute(
            "SELECT year,count(*),sum(reused),sum(repeated) FROM conflicts GROUP BY year"):
        counts[year].update(conflicting_ids=n,reused_ids=reused,duplicate_option_ids=repeated)
    return counts


def replay(db, meta):
    full, prefix = {}, {}
    flow = Counter()
    earliest = [Counter(), Counter()]
    query = """SELECT q,u,s,d,arm,typ,fid,opt,v,year,ok,
                (a.uid IS NOT NULL OR r.uid IS NULL OR r.num IS NULL OR c.fid IS NOT NULL)
                FROM records r INDEXED BY ordered
                LEFT JOIN aliases a USING(uid) LEFT JOIN conflicts c USING(year,fid)
                ORDER BY r.q,r.u,r.s"""
    for q, question in groupby(db.execute(query), lambda r:r[0]):
        start = meta[q]["start"]
        end = (start + timedelta(days=2)).isoformat()
        pools = [[],[]]
        for u, records in groupby(question, lambda r:r[1]):
            flow["question_users"] += 1
            first = [None,None]
            malformed = later = disagreement = False
            for _,_,s,d,arm,typ,fid,opt,v,year,ok,bad in records:
                malformed |= not ok
                later |= not ok and bool(F.day(d,"%Y-%m-%d") and d > end)
                disagreement |= bool(ok and s[:10] != d)
                for i in (0,1):
                    if i and (not ok or s[:10] > end):
                        continue
                    stamp = "" if F.day_invalid(s) else s
                    if first[i] is None or stamp < first[i][0]:
                        first[i] = (stamp,[],bad)
                    if first[i][0] == stamp and len(first[i][1]) < 3:
                        first[i][1].append(((year,fid,d,arm,typ),opt,v))
            flow["invalid_stamp"] += malformed
            flow["invalid_stamp_dated_after_cutoff"] += later
            flow["date_disagrees"] += disagreement
            accepted = []
            for i, item in enumerate(first):
                if item is None:
                    earliest[i]["no_prefix"] += 1
                    accepted.append(False)
                    continue
                stamp,pair,bad = item
                why,p = F.parse_first(stamp,pair,start)
                earliest[i][why] += 1
                accepted.append(p is not None)
                if p is not None:
                    pools[i].append((stamp,u,p,pair[0][0],bool(bad or disagreement or malformed)))
                    pools[i] = sorted(pools[i])[:10]
            flow["prefix_only_accepted"] += accepted == [False,True]
            flow["prefix_only_with_later_invalid"] += later and accepted == [False,True]
        for result,pool in zip((full,prefix),pools):
            if len(pool)==10:
                result[q] = pool
    return full,prefix,dict(users=flow,full=earliest[0],prefix=earliest[1])


def means(q, ten):
    flips = [hashlib.sha256(f"{q}/{i}".encode()).digest()[0] % 2 for i in range(0,10,2)]
    return [sum(ten[2*i+(bit ^ side)][2] for i,bit in enumerate(flips))/5 for side in (0,1)]


def contrast(rows):
    if not rows:
        return dict(n=0,positive=False)
    losses = {k:sum((float(r[k])-int(r["y"]))**2 for r in rows)/len(rows) for k in F.ARMS}
    gains = {c+"_minus_"+p:losses[c]-losses[p] for c in F.ARMS[:3] for p in "ab"}
    return dict(n=len(rows),brier=losses,gains=gains,positive=min(gains.values())>0)


def concentration(rows):
    sizes = Counter(r["family"] for r in rows)
    largest = min(sizes,key=lambda k:(-sizes[k],k),default=None)
    years = sorted({r["start"][:4] for r in rows})
    return dict(largest=largest,size=sizes[largest],
                deleted=contrast([r for r in rows if r["family"]!=largest]),
                years={y:contrast([r for r in rows if r["start"][:4]==y]) for y in years})


def prompt_flow(raw, meta):
    counts = Counter()
    for k,q in raw.items():
        v = meta[k]
        counts["questions"] += 1
        for field in ("date_start","date_suspend","date_closed","date_to_close"):
            value = q[field]
            if field == "date_suspend":
                value = value.split(" ")[0]
            counts["unparsed_"+field] += F.day(value) is None
        if not v["donor"]:
            continue
        hit = F.WINDOW.search(q["q_text"])
        if not hit:
            counts["donor_no_literal_window"] += 1
            continue
        left,right = [F.day(x,"%d %B %Y") for x in hit.groups()]
        if not left or not right:
            counts["donor_unparsed_window"] += 1
        elif left >= right:
            counts["donor_unordered_window"] += 1
        elif (left-v["start"]).days < 4:
            counts["donor_too_early"] += 1
        else:
            counts["donor_future"] += 1
    return counts


def check(raw, meta, full, prefix, rows):
    words = {k:F.terms(raw[k]["q_text"]) for k in meta if meta[k]["donor"]}
    groups = F.families(words)
    saved = {r["id"]:r for r in rows}
    errors = Counter(duplicate=len(rows)-len(saved))
    changes = Counter()
    attrition = {"all":Counter(),"future":Counter()}
    clean = []
    for k,v in meta.items():
        j = F.match(k,meta,words,full) if not v["reason"] and k in full else None
        reason = v["reason"] or ("coverage" if k not in full else "unmatched" if not j else "included")
        attrition["all"][reason] += 1
        if v["future"]:
            attrition["future"][reason] += 1
        if bool(j) != (k in saved):
            errors["cohort"] += 1
        if not j or k not in saved:
            continue
        r = saved[k]
        errors["metadata"] += (r["match"],r["family"],r["start"],r["future"],r["y"]) != (
            j,groups[k],str(v["start"]),str(v["future"]),str(int(raw[k]["outcome"]=="a")))
        pj = F.match(k,meta,words,prefix) if k in prefix else None
        flags = dict(match=pj!=j,target=full[k]!=prefix.get(k),donor=full[j]!=prefix.get(j),
                     flagged_target=any(t[-1] for t in full[k]),flagged_donor=any(t[-1] for t in full[j]))
        changes.update({key:int(value) for key,value in flags.items()})
        if not any(flags.values()):
            clean.append(r)
        for pool, donor, counts in ((full,j,errors),(prefix,pj,changes)):
            if not donor:
                counts["unavailable"] += 1
                continue
            for arm,p in zip(("a","b","wrong"),[*means(k,pool[k]),means(donor,pool[donor])[0]]):
                counts[arm] += not abs(float(r[arm])-p)<=1e-12
    errors["unknown"] += len(saved.keys()-meta.keys())
    agree = bool(rows) and not any(errors.values())
    result = concentration(rows)
    return dict(attrition=attrition,full_errors=errors,prefix_or_id_flags=changes,
                all_panels_changed=sum(full.get(k)!=prefix.get(k) for k in full.keys()|prefix.keys()),
                full_panels=len(full),prefix_panels=len(prefix),
                clean_n=len(clean),clean_future=sum(r["future"]=="True" for r in clean),
                I1=agree and not any(changes.values()),I2=agree and result["deleted"]["positive"],
                I3=agree and len(result["years"])>=2 and all(x["positive"] for x in result["years"].values()),
                **result)


def main(forecast_number=number):
    F.inputs()
    with (F.DATA/"2917330").open(encoding="latin1",newline="") as f:
        questions = list(csv.DictReader(f))
    raw = {r["ifp_id"]:r for r in questions}
    if len(raw)!=len(questions):
        raise ValueError("duplicate question")
    meta = {k:F.metadata(q) for k,q in raw.items()}
    with tempfile.TemporaryDirectory() as tmp:
        db = sqlite3.connect(Path(tmp)/"audit.db")
        files = [(i,F.DATA/str(2917350+i)) for i in range(1,5)]
        flows = ingest(db,meta,files,forecast_number=forecast_number)
        full,prefix,users = replay(db,meta)
        db.close()
    source = F.OUT/"forecast_scores.csv"
    with source.open(newline="") as f:
        rows = list(csv.DictReader(f))
    result = check(raw,meta,full,prefix,rows)
    result.update(prompt_flow=prompt_flow(raw,meta),files=flows,earliest=users,scores_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
