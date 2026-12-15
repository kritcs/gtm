import csv
import sqlite3
from datetime import date

from scripts import forecast_integrity as audit


def pair(u, fid, stamp="2012-01-03 23:59:59", day="2012-01-03", q="q"):
    return [(q,u,stamp,day,"1a","0",fid,opt,p) for opt,p in (("b",".2"),("a",".8"))]


def run(tmp_path, extra):
    path = tmp_path/"fake.tsv"
    with path.open("w",newline="") as f:
        w = csv.writer(f,delimiter="\t")
        w.writerow("ifp_id user_id timestamp fcast_date ctt fcast_type forecast_id answer_option value".split())
        for i in range(10):
            w.writerows(pair(str(i),str(i)))
        w.writerows(extra)
    db = sqlite3.connect(":memory:")
    meta = {"q":dict(start=date(2012,1,1),donor=True)}
    counts = audit.ingest(db,meta,[(1,path)])
    result = audit.replay(db,meta)
    db.close()
    return counts[1],*result


def test_later_malformed(tmp_path):
    c, full, prefix, flow = run(tmp_path,pair("0","30","broken","2012-01-04"))
    assert not full and len(prefix["q"])==10
    assert flow["users"]["prefix_only_with_later_invalid"]==1
    assert c["bad_shape"]==2
    _, full, prefix, _ = run(tmp_path,pair("0","30","2012-01-04 00:00:00","2012-01-04"))
    assert full==prefix and not any(t[-1] for t in full["q"])


def test_conflict_alias_disagreement(tmp_path):
    c, full, _, _ = run(tmp_path,pair("00","14","2012-01-05 00:00:00","2012-01-05")
                        + pair("8","01",q="other")
                        + pair("2","15","2012-01-04 00:00:00"))
    assert c["reused_ids"]==1 and c["date_disagrees"]==2
    assert {t[1] for t in full["q"] if t[-1]}=={"0","1","2"}


def test_ties_and_calendar(tmp_path):
    c, full, prefix, flow = run(tmp_path,pair("0","22")+pair("1","23","2012-01-02 27:00:00"))
    assert not full and not prefix and c["bad_calendar"]==2
    assert flow["full"]["ambiguous"]==1 and flow["prefix"]["day2"]==9


def test_saved_replay(tmp_path):
    _, pool, _, _ = run(tmp_path,[])
    raw = {k:dict(q_text=k,outcome="a") for k in ("rain","snow")}
    meta = {k:dict(start=date(2012,1,1),planned=20,reason="",future=True,donor=True) for k in raw}
    panels = {k:pool["q"] for k in raw}
    rows = [dict(id=k,match=j,family=k,start="2012-01-01",future="True",y="1",
                 a=".8",b=".8",wrong=".8",rate=".5",text=".4")
            for k,j in (("snow","rain"),("rain","snow"))]
    out = audit.check(raw,meta,panels,panels,rows)
    assert out["I1"] and not out["I2"] and not out["I3"]
    assert out["clean_future"]==2
    rows[0]["a"]=".7"
    assert not audit.check(raw,meta,panels,panels,rows)["I1"]


def test_concentration():
    rows = [dict(family=f,start=y,a=".9",b=".8",wrong=".4",text=".6",rate=".5",y=v)
            for f,y,v in [("z","2012",1),("z","2012",1),("a","2013",0)]]
    out = audit.concentration(rows)
    assert out["largest"]=="z" and not out["deleted"]["positive"]
    assert out["years"]["2012"]["positive"] and not out["years"]["2013"]["positive"]
    assert not audit.concentration([])["deleted"]["positive"]


def test_window_flow():
    q = dict(date_start="1/1/12",date_suspend="1/11/12 0:00",date_closed="1/15/12",
             date_to_close="1/15/12",q_text="between 4 January 2012 and 11 January 2012")
    meta = {"q":dict(start=date(2012,1,1),donor=True)}
    assert audit.prompt_flow({"q":q},meta)["donor_too_early"]==1
