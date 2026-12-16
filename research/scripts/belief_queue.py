"""Offline feasibility tool only. No participant data, networking or empirical test.

Synthetic requirement: use only strictly earlier donor and local labels, match
the original pilot scorer, preserve digests and ranking quotas, and reject
malformed clocks. See docs/automatic-pilot.md. No field use has been approved
or executed as part of this build. Register actual comparisons before use.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import json
import io
from pathlib import Path
import re
import time

from scripts import belief_pilot as pilot

ANSWERS = "startup account received founder_event founder_use operator_rank operator_at".split()
BOTH = ("event","use")
REQUIRED = ("G","X","H","operator","exchange")


def encode(x):
    return json.dumps(x,sort_keys=True,allow_nan=False).encode()


def store(path,obj):
    data=encode(obj)
    with path.open("xb") as f:
        path.chmod(0o400)
        f.write(data)
    return sha256(data).hexdigest()


def verified(path,digest):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=digest:
        raise ValueError("digest mismatch")
    return json.loads(data)


def number(s):
    if not isinstance(s,str) or not re.fullmatch("[1-9][0-9]*",s):
        raise ValueError("expected a positive integer")
    return int(s)


def prepare(accounts,contacts,path):
    from scripts.belief_inputs import load
    from scripts.belief_automatic import predict
    def pins():
        return {k:sha256(p.read_bytes()).hexdigest() for k,p in
                [("accounts",accounts),("contacts",contacts)]}
    snapshots=pins()
    rows=load(accounts,contacts)
    if pins()!=snapshots:
        raise ValueError("inputs changed")
    scores=predict(rows)
    prior=Counter(r["startup"] for r in rows if r["role"]=="local")
    out=[]
    for r in rows:
        if r["role"]!="target":
            continue
        s,a=r["startup"],r["account"]
        p={arm:{j:format(float(v),".17f") for j,v in values.items()}
           for arm,values in scores[s,a].items()}
        out.append(dict(startup=s,account=a,n_prior=str(prior[s]),priority=str(r["priority"]),
                        cutoff=r["cutoff"],invited=r["invited"],p=p))
    if max(r["cutoff"] for r in out) >= min(r["invited"] for r in out):
        raise ValueError("no common window to seal this batch")
    return store(path,dict(version=1,rows=out,sources=snapshots))


def lock(path,answers,dest,digest):
    data=verified(path,digest)
    if data.get("version")!=1:
        raise ValueError("unsupported version")
    ans=pilot.read_csv(answers,ANSWERS)
    rows=data["rows"]
    if set(ans)!={(r["startup"],r["account"]) for r in rows} or len(ans)!=len(rows):
        raise ValueError("answers must cover the complete roster")
    groups=defaultdict(list)
    for r in rows:
        groups[r["startup"]].append(r)
    frozen={}
    opened=max(r["cutoff"] for r in rows)
    deadline=min(r["invited"] for r in rows)
    for s,group in groups.items():
        operators=[]
        for r in group:
            item=ans[s,r["account"]]
            stamp=number(item["received"])
            if not opened<stamp<deadline:
                raise ValueError("answers must precede the first invitation and follow the cutoff")
            r["received"]=stamp
            if item["operator_rank"] or item["operator_at"]:
                r["operator_rank"]=number(item["operator_rank"])
                r["operator_at"]=number(item["operator_at"])
                if r["operator_at"]>=r["cutoff"]:
                    raise ValueError("late operator rank")
                operators.append(r["operator_rank"])
            for endpoint in BOTH:
                r["founder_"+endpoint]=item["founder_"+endpoint]
        if operators and sorted(operators)!=list(range(1,21)):
            raise ValueError("operator ranking must be complete or entirely absent")
    for arm in ("G","X"):
        records=[]
        for r in rows:
            record={k:r[k] for k in pilot.FORECAST if not k.startswith("base_")}
            record.update({"base_"+j:r["p"][arm][j] for j in BOTH})
            records.append(record)
        frozen[arm]={"version":1,"rows":pilot.register(records)}
    dest.mkdir(mode=0o700)
    hashes={k:store(dest/(k+".json"),payload) for k,payload in frozen.items()}
    seal=store(dest/"bundle.json",dict(version=1,files=hashes,automatic=digest,sources=data["sources"],rows=rows))
    return {"bundle":seal,**hashes}


def rank(rows,p):
    return sorted(range(len(p)),key=lambda i:(-p[i],int(rows[i]["priority"])))[:5]


def compare(y,chosen,ref):
    added=set(chosen)-set(ref)
    removed=set(ref)-set(chosen)
    net=sum(y[i]=="1" for i in added)-sum(y[i]=="1" for i in removed)
    return dict(changes=len(added),known=net,
                disputed_starts=sum(y[i]=="1" for i in added|removed),
                disputed_unknown=sum(y[i]=="?" for i in added|removed),lower=net-sum(y[i]=="?" for i in removed),
                upper=net+sum(y[i]=="?" for i in added))


def score_group(rows,labels,g,x,*,audit=None):
    # Always use the same ordered roster. Founder-only passes use G.
    keys=[(r["startup"],r["account"]) for r in rows]
    priors={r["n_prior"] for r in rows}
    if len(rows)!=20 or len(priors)!=1:
        raise ValueError("unexpected company roster")
    loss,actions={},{}
    for endpoint in BOTH:
        y=[labels[k][endpoint] for k in keys]
        p={arm:[Fraction(r["p"][arm][endpoint]) for r in rows] for arm in ("G","X","G0","X0")}
        supplied=[r["founder_"+endpoint] for r in rows]
        p["H"]=[Fraction(h) if h else q for h,q in zip(supplied,p["G"])]
        for arm,table,mode in [("HG",g,True),("HX",x,True),("exchange",g,"swapped")]:
            p[arm]=[pilot.probability(table[k],endpoint,mode) for k in keys]
        ok=[i for i,t in enumerate(y) if t in ("0","1")]
        subset=[i for i in ok if supplied[i]]
        def brier(idx):
            if not idx:
                return None
            return {k:float(sum((v[i]-int(y[i]))**2 for i in idx)/len(idx)) for k,v in p.items()}
        changed = [i for i in subset if Fraction(supplied[i])!=Fraction(g[keys[i]]["swapped_"+endpoint])]
        loss[endpoint]=dict(changed_scored_answers=len(changed),answered=sum(bool(h) for h in supplied),observed=len(ok),
                            observed_answered=len(subset),all=brier(ok),answered_only=brier(subset))
        if endpoint=="event":
            actions={k:rank(rows,z) for k,z in p.items()}
            for a,table,field in [("G",g,"base_pick"),("X",x,"base_pick"),("HG",g,"blend_pick"),
                                  ("HX",x,"blend_pick"),("exchange",g,"swapped_pick")]:
                if set(actions[a])!={i for i,k in enumerate(keys) if table[k][field]}:
                    raise ValueError("pilot selection replay mismatch")
    if "operator_rank" in rows[0]:
        actions["operator"]=[i for i,r in enumerate(rows) if r["operator_rank"]<=5]
    if any(len(set(v))!=5 for v in actions.values()):
        raise ValueError("bad quota")
    y=[labels[k]["event"] for k in keys]
    differences={arm:compare(y,actions["HG"],sel) for arm,sel in actions.items() if arm!="HG"}
    if audit is not None:
        # Keep account keys out of the standard aggregate score. This private
        # input is derived from the same selections and validated labels.
        missing={i for i,v in enumerate(y) if v=="?"}
        audit[keys[0][0]]={
            arm:(differences[arm]["lower"],
                 {keys[i][1] for i in (set(actions["HG"]) ^ set(actions[arm])) & missing})
            for arm in REQUIRED if arm in actions
        }
    answered = [r for r in rows if r["founder_event"] or r["founder_use"]]
    pairing = dict(double_pass=len(rows)-len(answered),
                   unmatched_answerers=sum(not g[r["startup"],r["account"]]["paired"] for r in answered))
    return dict(n_prior=int(rows[0]["n_prior"]),loss=loss,HG_versus=differences,
                pairing=pairing,G_versus_X=compare(y,actions["G"],actions["X"]))


class FrozenCSV:
    """Reuse exactly the bytes checked against the external digest."""
    def __init__(self,raw):
        self.raw=raw

    def open(self,encoding,newline):
        return io.StringIO(self.raw.decode(encoding),newline=newline)


def score(dest,followup,digest,automatic_sha256,followup_sha256,tracked_through,now=None,*,audit=None):
    from scripts.belief_trace import load_freeze
    data=verified(dest/"bundle.json",digest)
    if data.get("version")!=1:
        raise ValueError("unsupported bundle")
    original_keys=("startup","account","n_prior","priority","cutoff","invited","p")
    initial=[{k:r[k] for k in original_keys} for r in data["rows"]]
    record=encode(dict(version=1,sources=data["sources"],rows=initial))
    if not data["automatic"]==automatic_sha256==sha256(record).hexdigest():
        raise ValueError("automatic digest mismatch")
    if now is None:
        now=int(time.time())
    if any(now<r["invited"]+37*86400 for r in data["rows"]):
        raise ValueError("follow-up period still open")
    if not (max(r["invited"] for r in data["rows"])+37*86400<=tracked_through<=now):
        raise ValueError("invalid tracking watermark")
    original={}
    tables={}
    payload=followup.read_bytes()
    label_pin=sha256(payload).hexdigest()
    if label_pin!=followup_sha256:
        raise ValueError("follow-up digest mismatch")
    source=FrozenCSV(payload)
    for arm in ("G","X"):
        path=dest/(arm+".json")
        h=data["files"][arm]
        raw=load_freeze(path,h)
        tables[arm]={(r["startup"],r["account"]):r for r in raw}
        if len(raw)!=len(data["rows"]):
            raise ValueError("arm roster mismatch")
        for r in data["rows"]:
            row=tables[arm][r["startup"],r["account"]]
            if (any(row[k]!=r[k] for k in ("priority","n_prior","founder_event","founder_use"))
                    or any(row["base_"+j]!=r["p"][arm][j] for j in BOTH)):
                raise ValueError("locked arm changed")
        original[arm]=pilot.score(path,source,h)["pooled"]
    labels=pilot.read_csv(source,pilot.FOLLOWUP)
    by=defaultdict(list)
    for row in data["rows"]:
        by[row["startup"]].append(row)
    if audit is not None and audit:
        raise ValueError("audit output must start empty")
    out={s:score_group(group,labels,tables["G"],tables["X"],audit=audit) for s,group in by.items()}
    comparisons={}
    for key in ["G","X","G0","X0","H","HX","exchange","operator"]:
        d=[x["HG_versus"][key] for x in out.values() if key in x["HG_versus"]]
        summary={k:sum(r[k] for r in d)/len(d) for k in ("changes","known","lower","upper")} if d else None
        comparisons[key]=dict(companies=len(d),complete=len(d)==len(out),mean=summary)
    required = [comparisons[k] for k in REQUIRED]
    gate = "unresolved"
    if any(v["complete"] and v["mean"]["upper"]<=0 for v in required):
        gate = "fail"
    elif all(v["complete"] and v["mean"]["lower"]>0 for v in required):
        gate = "hold"
    return dict(by_startup=out,HG_versus=comparisons,legacy=original,followup_sha256=label_pin,
                tracked_through=tracked_through,finite_list_check=gate)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest="action",required=True)
    for name,args in (("example",["path"]),("prepare",["accounts","contacts","path"]),
                      ("lock",["path","answers","dest"]),("score",["dest","followup"])):
        c=commands.add_parser(name)
        for arg in args:
            c.add_argument(arg,type=Path)
        if name in ("lock","score"):
            c.add_argument("--sha256",dest="digest",required=True)
        if name=="score":
            c.add_argument("--automatic-sha256",required=True)
            c.add_argument("--followup-sha256",required=True)
            c.add_argument("--tracked-through",type=int,required=True)
    opts=vars(parser.parse_args())
    name=opts.pop("action")
    from scripts.belief_fixture import example
    try:
        result={"prepare":prepare,"lock":lock,"score":score,"example":example}[name](**opts)
        if result is not None:
            print(json.dumps(result,indent=2) if not isinstance(result,str) else result)
    except (csv.Error,ValueError,OSError,KeyError,TypeError) as e:
        parser.error(str(e))


if __name__=="__main__":
    main()
