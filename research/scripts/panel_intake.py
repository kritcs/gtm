"""64. Predict A1 >=75 in 3 sources with sound clocks, A2 both panels
complete, A3 medians match, A4 >=90% genuine automatic coverage, A5 >=90%
binary outcomes without disagreement. Exact gates in results/expert_transfer.md.
No performance calculations. Keep local data under runs/panel/.
"""
import json
import hashlib
import tarfile
from collections import defaultdict, Counter
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

ROOT = Path("runs/panel")
DUE = "2024-07-21"
TARGET = "2024-10-19"
PREFIX = DUE+".ForecastBench."
PINS = {
    DUE+"-human.json":"ceff6de2cea2782926f115cb82270aafd7508640f27de0b5d79945943282731e",
    DUE+"_resolution_set.json":"929876b9d165d2750fbdac2ddfc721ea819e1b06cfdf8ab2fb467f29dfaa088e",
    PREFIX+"human_super_individual.json":"66382a5f679f7fc01ecf3b142bb02bb895c111774d58f209497e6483085629af",
    PREFIX+"human_public_individual.json":"4b3661081a54be787832f89051b19c2ada2f8c96396d692db3f5a753bec2b1fd",
    "processed_forecast_sets.tar.gz":"54334504f900d7a130e124ce28c7287e8961228a39e15033fb9f1b9c227a0b95",
}
MODELS = ("human_super","human_public","llm_crowd_median_with_news","naive-forecaster")


def key(r):
    return r['source'],str(r['id'])


def probability(v):
    return type(v) in (float,int) and 0<=v<=1


def load():
    for file,pin in PINS.items():
        with (ROOT/file).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=pin:
                raise ValueError("input digest mismatch "+file)

    def read(path,field):
        data=json.loads((ROOT/path).read_bytes())
        if data['forecast_due_date']!=DUE:
            raise ValueError("wrong issue")
        return data[field]

    roster=[r for r in read(DUE+"-human.json",'questions')
            if isinstance(r['resolution_dates'],list) and TARGET in r['resolution_dates']]
    keys=set(map(key,roster))
    counts=Counter()
    counts["duplicates"]=len(roster)-len(keys)
    counts["bad_date"]=sum(datetime.fromisoformat(r['freeze_datetime'])>=datetime(2024,7,21,tzinfo=timezone.utc)
                           for r in roster)
    counts["combinations"]=sum(bool(r.get('combination_of')) for r in roster)
    def index(rows):
        z=defaultdict(list)
        for r in rows:
            if (not r.get('direction') and (r['resolution_date'] or '')[:10]==TARGET
                    and key(r) in keys):
                z[key(r)].append(r)
        return z

    labels=index(read(DUE+"_resolution_set.json",'resolutions'))
    raw={m:index(read(PREFIX+m+"_individual.json",'forecasts')) for m in MODELS[:2]}
    proc={}
    with tarfile.open(ROOT/"processed_forecast_sets.tar.gz") as archive:
        for file in archive:
            for m in MODELS:
                if file.name.endswith('/'+DUE+'/'+PREFIX+m+'.json'):
                    doc=json.load(archive.extractfile(file))
                    if m in proc or doc['forecast_due_date']!=DUE:
                        raise ValueError("unexpected model release")
                    proc[m]=index(doc["forecasts"])
    records=[]
    for k in sorted(keys):
        values={}
        for m in MODELS:
            items=proc[m][k]
            if (len(items)!=1 or items[0]['imputed'] or not probability(items[0]['forecast'])
                    or items[0]['forecast_due_date'][:10]!=DUE):
                counts[m+"_missing"]+=1
                continue
            values[m]=items[0]['forecast']
        for m in MODELS[:2]:
            group=raw[m][k]
            ids=[r['user_id'] for r in group]
            if (len(set(ids))!=len(ids) or None in ids or len(ids)<3 or
                    any(not probability(r['forecast']) for r in group)):
                counts[m+"_bad_ballots"]+=1
                continue
            v=median(r['forecast'] for r in group)
            if m not in values or abs(values[m]-v)>1e-5:
                counts[m+"_mismatch"]+=1
            values[m]=v
        if all(m in values for m in MODELS[2:]):
            counts['automatic']+=1
        def outcome(r):
            v=r['resolved_to']
            return int(v) if r['resolved'] is True and probability(v) and v in (0,1) else None
        y=outcome(labels[k][0]) if len(labels[k])==1 else None
        options={outcome(r) for m in MODELS for r in proc[m][k]}|{y}
        if len(options-{None})>1:
            counts["disagreement"]+=1
            y=None
        counts['known']+=y is not None
        records.append((k,values,y))
    return counts,records


if __name__=='__main__':
    counts,records=load()
    print(json.dumps(dict(rows=len(records),source=Counter(k[0] for k,_,_ in records),counts=counts),indent=2))
