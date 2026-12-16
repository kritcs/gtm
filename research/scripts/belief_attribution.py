"""Offline diagnostic for the sealed 20-account pilot. No study or training.

Test arithmetic on synthetic inputs only. Splits the trial-start comparison
into blanket shrinkage, the response mask, the mean forecast and individual
assignment. Do not use to change the registered primary decision.
"""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path

from scripts import belief_pilot as pilot
from scripts import belief_queue as queue
from scripts.belief_trace import load_freeze

STEPS = ("shrink", "response_pattern", "answer_mean", "assignment", "overall")


def decompose(rows, events):
    """Exact changes on a full roster. Upper and lower use shared outcomes."""
    if len(rows) != 20 or len(events) != 20 or any(y not in ("0","1","?") for y in events):
        raise ValueError("expected twenty trial outcomes")
    g = [Q(r["base_event"]) for r in rows]
    h = [Q(r["founder_event"]) if r["founder_event"] else None for r in rows]
    supplied = [v for v in h if v is not None]
    automatic = sum(g)/20
    avg = sum(supplied)/len(supplied) if supplied else automatic
    shrink = [(v+automatic)/2 for v in g]
    mask = [v if a is None else s for v,a,s in zip(g,h,shrink)]
    flat = [v if a is None else (v+avg)/2 for v,a in zip(g,h)]
    full = [pilot.probability(r,"event",True) for r in rows]
    arms = [g, shrink, mask, flat, full]
    picks = [set(queue.rank(rows,p)) for p in arms]
    if picks[0]!=picks[1] or any({i for i,r in enumerate(rows) if r[k]}!=picks[j]
                                 for j,k in ((0,"base_pick"),(4,"blend_pick"))):
        raise ValueError("locked ranking mismatch")
    known = sum(y!="?" for y in events)
    parts = {}
    for key,j,i in zip(STEPS,(0,1,2,3,0),(1,2,3,4,4)):
        dif = queue.compare(events,picks[i],picks[j])
        terms = [[(u-v)*(u+v-2*t) for t in ((0,1) if y=="?" else (int(y),))]
                 for u,v,y in zip(arms[j],arms[i],events)]
        subtotal = sum((a[0] for a in terms if len(a)==1),Q())
        parts[key] = dict(changed=dif["changes"], known_hits=dif["known"],
                          hits_low=dif["lower"], hits_high=dif["upper"],
                          observed_brier_gain=subtotal/known if known else None,
                          brier_low=sum(map(min,terms))/20, brier_high=sum(map(max,terms))/20)
    for field in ("known_hits","observed_brier_gain"):
        total = parts["overall"][field]
        if total is not None and sum(parts[k][field] for k in STEPS[:-1]) != total:
            raise ValueError("components disagree")
    return dict(answered=len(supplied), known=known, steps=parts)


def report(dest, followup, digest, automatic_sha256, followup_sha256, tracked_through):
    previous = queue.score(dest,followup,digest,automatic_sha256,followup_sha256,tracked_through)
    lock = queue.verified(dest/"bundle.json",digest)
    rows = load_freeze(dest/"G.json",lock["files"]["G"])
    raw = followup.read_bytes()
    if sha256(raw).hexdigest()!=followup_sha256:
        raise ValueError("changed follow-up")
    outcomes = pilot.read_csv(queue.FrozenCSV(raw),pilot.FOLLOWUP)
    groups = defaultdict(list)
    for row in rows:
        groups[row["startup"]].append(row)
    by = {}
    for site, group in groups.items():
        by[site] = decompose(group,[outcomes[site,r["account"]]["event"] for r in group])
        check = previous["by_startup"][site]["HG_versus"]["G"]
        total = by[site]["steps"]["overall"]
        if (total["hits_low"],total["hits_high"]) != (check["lower"],check["upper"]):
            raise ValueError("disagreement with primary comparison")
    return dict(by_startup=by,original_decision=previous["finite_list_check"],
                bundle_sha256=digest,followup_sha256=followup_sha256)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("followup", type=Path)
    parser.add_argument("--sha256", dest="digest", required=True)
    parser.add_argument("--automatic-sha256", required=True)
    parser.add_argument("--followup-sha256", required=True)
    parser.add_argument("--tracked-through", type=int, required=True)
    try:
        print(json.dumps(report(**vars(parser.parse_args())),default=float,indent=2))
    except (OSError, ValueError, csv.Error, KeyError, TypeError) as error:
        parser.error(str(error))
