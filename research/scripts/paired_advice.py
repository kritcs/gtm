"""Prospective study tooling and synthetic checks only. No prediction registered.
Do not collect or score real advice until the population, thresholds, controls
and time horizon are registered. All input/output paths must stay under runs/.
"""
import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path


def require(test, msg):
    if not test:
        raise ValueError(msg)


def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,allow_nan=False).encode()).hexdigest()


def prepare(rows,seed):
    """Input is handoff from an independently frozen, outcome-free matching job."""
    rng=random.Random(seed)
    seen=set()
    blocks=defaultdict(int)
    public,private=[],[]
    require(isinstance(rows,list) and rows,'empty roster')
    rows=rows.copy()
    rng.shuffle(rows)
    for r in rows:
        require(set(r)=={'market','block','target','keep','offer','keep_card','offer_card'},'roster schema')
        require(all(isinstance(x,str) and x.strip() for x in r.values()),'missing data')
        require(r['keep_card']!=r['offer_card'],'identical cards')
        for x in ('keep','offer'):
            key=(r['market'],r[x])
            require(key not in seen,'account reused within market')
            seen.add(key)
        blocks[r['market'],r['block']]+=1
        left=rng.choice(['keep','offer'])
        right='offer' if left=='keep' else 'keep'
        code=f'{rng.getrandbits(96):024x}'
        public.append(dict(code=code,target=r['target'],A=r[left+'_card'],B=r[right+'_card'],pick=''))
        private.append(dict(code=code,market=r['market'],block=r['block'],keep=r['keep'],
                            offer=r['offer'],offer_side='A' if left=='offer' else 'B'))
    require(min(blocks.values())>=2,'no matched control')
    return public,dict(pairs=private,cards=digest(public),roster=digest(rows))


def lock(key,answers):
    require(digest([dict(x,pick='') for x in answers])==key['cards'],'changed cards or order')
    require(all(x['pick'] in ('A','B','pass') for x in answers),'unfinished choices')
    return dict(key=key,answers=answers)


def score(sealed,commitment,labels):
    require(digest(sealed)==commitment,'commitment mismatch')
    require(sealed==lock(sealed['key'],sealed['answers']),'invalid packet')
    y={}
    for r in labels:
        require(set(r)=={'market','account','y'},'label schema')
        ix=(r['market'],r['account'])
        require(ix not in y and type(r['y']) is int and r['y'] in (0,1),'invalid label')
        y[ix]=r['y']
    pairs=sealed['key']['pairs']
    require(set(y)=={(p['market'],p[k]) for p in pairs for k in ['keep','offer']},'incomplete or extra labels')
    blocks=defaultdict(list)
    for p,a in zip(pairs,sealed['answers'],strict=True):
        require(a['code']==p['code'],'pair mismatch')
        m=p['market']
        blocks[m,p['block']].append((int(p['offer_side']==a['pick']),y[m,p['keep']],y[m,p['offer']],a['pick']=='pass'))
    result=defaultdict(lambda:defaultdict(float))
    for (m,_),rows in blocks.items():
        z=result[m]
        q=sum(r[0] for r in rows)/len(rows)
        for override,old,new,skip in rows:
            z['pairs']+=1
            z['passes']+=skip
            z['changes']+=override
            z['baseline']+=old
            z['chosen']+=new if override else old
            z['matched']+=old+q*(new-old)
            z['all_offers']+=new
            z['wins']+=override*max(0,new-old)
            z['losses']+=override*max(0,old-new)
            z['outcome_disagreements']+=old!=new
    totals={k:sum(r[k] for r in result.values()) for k in next(iter(result.values()))}
    return dict(totals=totals,markets=dict(result))


def local(s):
    p=Path(s).resolve()
    require(p.is_relative_to(Path('runs').resolve()),'use a path under runs/')
    return p


def save(p,data):
    with p.open('x') as f:
        json.dump(data,f,indent=2)


def load(p):
    return json.loads(p.read_text())


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=['prepare','lock','score'])
    ap.add_argument('folder',type=local)
    ap.add_argument('input',type=local)
    ap.add_argument('--seed',type=int)
    ap.add_argument('--digest')
    a=ap.parse_args()
    d=a.folder
    if a.action=='prepare':
        require(a.seed is not None,'supply a private seed')
        packet,key=prepare(load(a.input),a.seed)
        d.mkdir(parents=True,exist_ok=False)
        save(d/'private.json',key)
        save(d/'cards.json',packet)
        print('Roster and cards commitment',digest(key))
    elif a.action=='lock':
        data=lock(load(d/'private.json'),load(a.input))
        save(d/'sealed.json',data)
        print('Advice commitment',digest(data))
    else:
        report=score(load(d/'sealed.json'),a.digest,load(a.input))
        save(d/'report.json',report)
        print(report['totals'])
