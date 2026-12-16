"""Synthetic invariants of the trial-start decomposition."""
from fractions import Fraction
from hashlib import sha256
from itertools import product

from scripts import belief_pilot as pilot, belief_queue as queue, belief_fixture
from scripts.belief_attribution import decompose, report, STEPS


def roster(answers):
    return pilot.register([dict(startup="S1",account=f"A{i}",n_prior="0",priority=str(i+1),
                                base_event=str(i/20),base_use="0.3",founder_event=a,founder_use="")
                           for i,a in enumerate(answers)])


def test_no_answers_and_all_answers():
    r = decompose(roster([""]*20),["?"]*20)
    for k in ("brier_low","brier_high","hits_low","hits_high"):
        assert r["steps"]["overall"][k]==0
    assert r["steps"]["overall"]["observed_brier_gain"] is None
    r = decompose(roster(["0"]*20),["1"]*20)
    assert r["answered"]==20
    for k in STEPS:
        assert r["steps"][k]["changed"]==0
    for k in ("response_pattern","assignment"):
        assert r["steps"][k]["observed_brier_gain"]==0


def test_unknowns_are_shared_in_each_step():
    rows = roster(["","0","0.7","1"]*5)
    y = ["1","0"]*10
    indices = (1,15,17,18)
    for i in indices:
        y[i] = "?"
    all_parts = decompose(rows,y)["steps"]
    possible = []
    for each in product("01",repeat=4):
        z = y.copy()
        for i,value in zip(indices,each):
            z[i] = value
        possible.append(decompose(rows,z)["steps"])
    for key, part in all_parts.items():
        for label, field in (("brier","observed_brier_gain"),("hits","known_hits")):
            assert part[label+"_low"]==min(p[key][field] for p in possible)
            assert part[label+"_high"]==max(p[key][field] for p in possible)
    assert all_parts["shrink"]["changed"]==0
    assert isinstance(all_parts["overall"]["brier_low"],Fraction)


def test_replay(tmp_path):
    p=tmp_path/"example"
    belief_fixture.example(p)
    h=queue.prepare(p/"accounts.csv",p/"contacts.csv",p/"auto.json")
    ids=queue.lock(p/"auto.json",p/"answers.csv",p/"locked",h)
    f=p/"followup.csv"
    data=report(p/"locked",f,ids["bundle"],h,sha256(f.read_bytes()).hexdigest(),1750000000)
    assert len(data["by_startup"])==5
    assert data["original_decision"]=="unresolved"
