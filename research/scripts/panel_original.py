"""64b. Original releases only. Predict 5x22 unique dates and questions,
>=3 valid ballots per panel and item, >=2 machine inputs per item, full
official human and naive vectors, and >=90% binary labels. Require all.
No scores here. See results/expert_transfer.md. Run after registration.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from statistics import median
from scripts.panel_intake import ROOT, DUE, TARGET, PREFIX, PINS, probability

NEWS = {
    'Anthropic.claude_3p5_sonnet':'cc5c1f1989bbb3faf886103527a16e79e2198d41c97eba32986605e40cf89dac',
    'Google.gemini_1p5_pro':'85b50747b028916b10ce67eba316a1446c6157cb633328f09fab463041144f5c',
    'OpenAI.gpt_4o':'432dfbd92633142826ade50c94f06de7f21b4d0e105e13f9aaced6a75c98d58a',
}
OFFICIAL = {
    'human_super':'ba7d273afae592a35741786eb8d88e370637355bbc2f95b275c0e146cb49910d',
    'human_public':'3ee4d98e6654fbefaf5658b1a825816fbfa4f137f37a50b87b5526f7a407d1da',
    'naive-forecaster':'249e33c6130b547a32ac6cf721d0b8796a01932b83d03a8d7f13ddf45d4473f9',
}


def read(file,digest=None):
    raw=(ROOT/file).read_bytes()
    if sha256(raw).hexdigest()!=(digest or PINS[file]):
        raise ValueError("file changed "+file)
    doc=json.loads(raw)
    if doc['forecast_due_date']!=DUE:
        raise ValueError('wrong date')
    return doc


def assemble():
    questions=read(DUE+'-human.json')['questions']
    series=[q for q in questions if isinstance(q['resolution_dates'],list) and TARGET in q['resolution_dates']]
    keys=sorted({(q['source'],str(q['id'])) for q in series})
    if len(series)!=110 or len(keys)!=110 or sorted(Counter(k[0] for k in keys).values())!=[22]*5:
        raise ValueError('roster')
    for q in series:
        if q.get('combination_of') not in (None,[], 'N/A') or not (
                datetime.fromisoformat(q['freeze_datetime'])<datetime(2024,7,21,tzinfo=timezone.utc)):
            raise ValueError('eligibility')
    valid=set(keys)
    def index(rows):
        z=defaultdict(list)
        for r in rows:
            k=(r['source'],str(r['id']))
            if (not r.get('direction') and (r.get('resolution_date') or '')[:10]==TARGET and k in valid):
                z[k].append(r)
        return z
    raw=[index(read(PREFIX+n+'_individual.json')['forecasts']) for n in ('human_super','human_public')]
    models=[index(read('raw/'+DUE+'.'+m+'_superforecaster_with_news_2.json',pin)['forecasts'])
            for m,pin in NEWS.items()]
    originals=[index(read('raw/'+PREFIX+m+'.json',pin)['forecasts']) for m,pin in OFFICIAL.items()]
    outcomes=index(read(DUE+'_resolution_set.json')['resolutions'])
    rows=[]
    summary=Counter()
    for k in keys:
        def individual(i):
            answers=raw[i][k]
            ids={r['user_id'] for r in answers}
            if len(ids)!=len(answers) or None in ids:
                raise ValueError("duplicate panelist")
            values=[r['forecast'] for r in answers if probability(r['forecast'])]
            summary[['expert_invalid','public_invalid'][i]]+=len(answers)-len(values)
            if len(values)<3:
                raise ValueError('small panel')
            return median(values)
        def one(group):
            if len(group)>1:
                raise ValueError("duplicate forecast")
            return group[0]['forecast'] if group and probability(group[0]['forecast']) else None
        h,p=individual(0),individual(1)
        provided=[one(t[k]) for t in models]
        machine=[v for v in provided if v is not None]
        summary['machines_'+str(len(machine))]+=1
        if len(machine)<2:
            raise ValueError('insufficient machines')
        eh,ep,naive=[one(t[k]) for t in originals]
        if None in (eh,ep,naive):
            raise ValueError("missing official score")
        summary['expert_median_difference']+=abs(eh-h)>1e-5
        summary['public_median_difference']+=abs(ep-p)>1e-5
        labels=outcomes[k]
        if len(labels)>1:
            raise ValueError("duplicate outcome")
        v=labels[0]['resolved_to'] if labels and labels[0]['resolved'] is True else None
        y=int(v) if probability(v) and v in (0,1) else None
        summary['known']+=y is not None
        rows.append(dict(source=k[0],B=median(machine),H=h,P=p,A=eh,N=naive,y=y))
    if summary['known']<99:
        raise ValueError("insufficient outcomes")
    return rows,dict(summary)


if __name__=='__main__':
    rows,summary=assemble()
    print(json.dumps(dict(n=len(rows),**summary)))
