from datetime import date, timedelta

from scripts import early_forecast as f


def prompt():
    return dict(ifp_id="1-0", q_type="0", n_opts="2", options="(a) Yes, (b) No",
                q_text="Will it rain between 5 January 2012 and 15 January 2012?",
                q_desc="", date_start="1/1/12", date_suspend="1/14/12 0:00",
                date_closed="1/16/12", date_to_close="1/15/12", outcome="a", q_status="closed")


def test_dates():
    q = prompt()
    v = f.metadata(q)
    assert v["future"] and not v["reason"]
    assert f.metadata(dict(q,q_desc="Revised wording"))["reason"] == "possible_edit"
    assert f.metadata(dict(q,date_suspend="NULL"))["reason"]
    assert f.metadata(dict(q,q_type="1"))["reason"]
    assert not f.metadata(dict(q,date_start="1/2/12"))["future"]


def test_pair():
    def parse(day="2012-01-03",arm="1b",typ="0",b=".2"):
        key = 1,"1",day,arm,typ
        pair = [(key,"b",b),(key,"a",".8")]
        return f.parse_first(day+" 01:23:45",pair,date(2012,1,1))[1]
    assert parse() == .8
    assert all(v is None for v in (parse("2012-01-04"),parse("2011-12-31"),
                                    parse(arm="2a"),parse(typ="1"),parse(b=".3")))


def test_prior_only_and_match():
    s = date(2012,1,3)
    meta = {k:dict(start=s+timedelta(days=k),close=s+timedelta(days=k+1),
                   donor=True,planned=20) for k in range(-2,2)}
    words = {k:{str(k)} for k in meta}
    raw = {k:prompt() for k in meta}
    assert f.match(0,meta,words,meta) == -1
    assert f.predict(0,meta,raw,words) == (dict(rate=2/3,text=2/3),1)
    assert not any(f.summary([])[k] for k in ("F1","F2","F3"))


def test_families_and_gates():
    groups = f.families(dict(a=set("abc"),b=set("abcd"),c=set("cd"),d=set("ef")))
    assert groups["a"] == groups["c"] != groups["d"]
    rows = [dict(family=i,future=i<20,match=i,loss_a=.1,loss_b=.1,loss_wrong=.3,
                 loss_rate=.2,loss_text=.2) for i in range(60)]
    assert f.summary(rows)["F2"]
    assert not f.summary(rows[:-1])["F2"]
    for r in rows:
        r["loss_b"] = .21
    assert not f.summary(rows)["F3"]
