"""End-to-end synthetic rehearsal only."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import pytest

from scripts import belief_trace
from scripts.belief_queue import prepare, lock, score
from scripts.belief_fixture import example


@pytest.fixture
def files(tmp_path):
    root=tmp_path/"demo"
    example(root)
    pin=prepare(root/"accounts.csv",root/"contacts.csv",root/"auto.json")
    return root,pin


def test_linked_digests_and_blinding(files):
    d,pin=files
    bundle=d/"locked"
    hashes=lock(d/"auto.json",d/"answers.csv",bundle,pin)
    dest=d/"to_check.csv"
    result=belief_trace.plan(bundle/"G.json",dest,hashes["G"],d/"followup.csv")
    assert all(v["exact_if_verified"] for v in result["by_startup"].values())
    audit=dict(automatic_sha256=pin,followup_sha256=sha256((d/"followup.csv").read_bytes()).hexdigest(),
               tracked_through=1_750_000_000)
    res=score(bundle,d/"followup.csv",hashes["bundle"],now=1_800_000_000,**audit)
    assert sorted(r["n_prior"] for r in res["by_startup"].values())==[0,1,5,10,20]
    assert res["HG_versus"]["operator"]["companies"]==4
    assert not res["HG_versus"]["operator"]["complete"]
    assert res["HG_versus"]["G"]["mean"]["known"]==(
        res["legacy"]["G"]["observed_gains"]-res["legacy"]["G"]["observed_losses"])/5
    for k,code in [("G","extra_hits_bounds"),("exchange","extra_hits_bounds")]:
        expected=res["legacy"]["G"]
        if k=="exchange":
            expected=expected["wrong_account"]
        assert [round(5*res["HG_versus"][k]["mean"][m]) for m in ["lower","upper"]]==expected[code]
    with pytest.raises(ValueError, match="period still open"):
        score(bundle,d/"followup.csv",hashes["bundle"],now=100,**audit)
    with pytest.raises(ValueError, match="digest"):
        score(bundle,d/"followup.csv",hashes["X"],now=1_800_000_000,**audit)
    assert res["finite_list_check"]!="hold"
    for k,v in [("tracked_through",1234),("automatic_sha256","bad"),("followup_sha256","bad")]:
        with pytest.raises(ValueError):
            score(bundle,d/"followup.csv",hashes["bundle"],now=1_800_000_000,**{**audit,k:v})
    (bundle/"X.json").chmod(0o600)
    (bundle/"X.json").write_text("{}")
    with pytest.raises(ValueError, match="digest"):
        score(bundle,d/"followup.csv",hashes["bundle"],now=1_800_000_000,**audit)


@pytest.mark.parametrize(("field","bad"),[
    ("operator_at","1800000000"),("operator_rank","30"),("received","1700000000"),
    ("received","1800000000"),("founder_event","1.1")])
def test_reject_late_or_invalid(files,field,bad):
    d,pin=files
    file=d/"answers.csv"
    with file.open(newline="") as stream:
        tab=list(csv.DictReader(stream))
    tab[0][field]=bad
    with file.open("w",newline="") as stream:
        w=csv.DictWriter(stream,fieldnames=tab[0])
        w.writeheader()
        w.writerows(tab)
    with pytest.raises(ValueError):
        lock(d/"auto.json",file,d/"locked",pin)
    assert not (d/"locked").exists()


def test_no_joint_window(files):
    d,pin=files
    data=json.loads((d/"auto.json").read_text())
    for row in data["rows"]:
        if row["startup"]=="S05":
            row["cutoff"]+=200000
            row["invited"]+=200000
    new=d/"late.json"
    new.write_text(json.dumps(data))
    with pytest.raises(ValueError,match="first invitation"):
        lock(new,d/"answers.csv",d/"new",sha256(new.read_bytes()).hexdigest())


def test_no_operator_and_all_unknown(files):
    d,pin=files
    for filename in ("answers","followup"):
        file=d/(filename+".csv")
        with file.open(newline="") as stream:
            rows=list(csv.DictReader(stream))
        for row in rows:
            if filename=="answers":
                row.update(operator_rank="",operator_at="")
            else:
                row.update(event="?",use="NA")
        with file.open("w",newline="") as stream:
            writer=csv.DictWriter(stream,fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
    receipt=lock(d/"auto.json",d/"answers.csv",d/"locked",pin)
    out=score(d/"locked",file,receipt["bundle"],pin,sha256(file.read_bytes()).hexdigest(),
              1_750_000_000,now=1_800_000_000)
    assert out["HG_versus"]["operator"]["mean"] is None
    assert out["finite_list_check"]!="hold"
    assert all(s["loss"]["use"]["changed_scored_answers"]==0 for s in out["by_startup"].values())
