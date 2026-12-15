"""49. Live HN graph opportunity test. Public interaction proxy only.

Eight prespecified UTC cohorts. H1 score beats recent. H2 score beats
metadata. H3 score does not beat actual top-feed order. H4 ordering by
score inside metadata and placement strata does not beat expected matched
allocation. Use paired missing-outcome bounds. See results/six_hours.md.
The output is private. No text, URLs or bylines retained. No tuning or refits.
"""
from datetime import datetime,timezone
import argparse
import hashlib
import hmac
import json
import math
import os
from pathlib import Path
import secrets
import time

import requests

START = int(datetime(2026,12,15,17,27,tzinfo=timezone.utc).timestamp())
TIMES = tuple(START+1800*i for i in range(8))
ROOT = Path(__file__).resolve().parents[1]/'runs/six/live'
BASE = 'https://hacker-news.firebaseio.com/v0/'
POLICIES = ('recent','meta','score','feed','strata')
HORIZON = 7200


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def tag(salt,value):
    return hmac.new(salt,str(value).encode(),hashlib.sha256).hexdigest()


def save(path,data):
    """No overwrite. Keep raw snapshots and outcome keys off git."""
    raw = (json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(0o400)
    return sha(raw)


class PublicFeed:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers['User-Agent']='RelationalResearch/1.0 (academic public HN snapshots)'
        self.last = 0.
        self.errors = 0

    def get(self,name,until):
        for attempt in range(2):
            if time.time()+5>=until:
                return None
            time.sleep(max(0,self.last+.40-time.monotonic()))
            self.last = time.monotonic()
            try:
                r=self.session.get(BASE+name+'.json',timeout=(2,3))
                if r.status_code==429:
                    self.last=time.monotonic()+min(60,max(10,int(r.headers.get('Retry-After','30'))))
                    self.errors+=1
                    return None
                r.raise_for_status()
                return r.json()
            except (requests.RequestException,ValueError):
                self.errors+=1
                time.sleep(.5+attempt)
        return None


def feature(row,T,rank,salt,received):
    if (not isinstance(row,dict) or row.get('type')!='story' or not row.get('by')
            or row.get('dead') or row.get('deleted') or row.get('kids')
            or row.get('descendants')!=0 or not isinstance(row.get('time'),int)
            or not isinstance(row.get('score'),int) or not isinstance(row.get('id'),int)
            or not (T-3900<=row['time']<T-2100) or received>=T):
        return None
    title = str(row.get('title','')).strip().lower()
    kind = 0 if title.startswith('ask hn:') or '?' in title else 1 if title.startswith('show hn:') else 2
    band = sum(rank>x for x in (30,100,300,500))
    return dict(id=row['id'],author=tag(salt,row['by']),t=row['time'],score=row['score'],
                kind=kind,rank=rank,band=band,at=received)


def plan(rows):
    if len({r['id'] for r in rows})!=len(rows):
        raise ValueError('duplicate item')
    k=math.ceil(len(rows)/5)
    def order(r):
        recent=(-r['t'],r['id'])
        meta=(r['kind'],*recent)
        return dict(recent=recent,meta=meta,score=(-r['score'],*meta),
                    feed=(r['rank'],*meta),strata=(r['band'],r['kind'],-r['score'],r['rank'],*recent))
    return {p:[x['id'] for x in sorted(rows,key=lambda z:order(z)[p])[:k]] for p in POLICIES}


def capture(api,T,salt):
    start=int(time.time())
    if start < T-300 or start >= T-30:
        raise ValueError('not in freeze window')
    until=T-30
    new=api.get('newstories',until)
    top=api.get('topstories',until)
    if not isinstance(new,list) or not isinstance(top,list) or not new or not top:
        raise ValueError('missing feed')
    ranks={int(v):i+1 for i,v in enumerate(top[:500])}
    if len(ranks)!=len(top[:500]) or len(new)!=len(set(new)):
        raise ValueError('duplicate feed entries')
    rows=[]
    missing=attempts=old=0
    for i in new[:180]:
        if time.time()>=until:
            break
        attempts+=1
        item=api.get('item/'+str(int(i)),until)
        if not isinstance(item,dict) or item.get('id')!=i:
            missing+=1
            continue
        if item.get('time',T)<T-3900:
            old+=1
        else:
            old=0
        r=feature(item,T,ranks.get(i,501),salt,int(time.time()))
        if r is not None:
            rows.append(r)
        if old>=15:
            break
    actions=plan(rows)
    return dict(T=T,start=start,sealed=int(time.time()),rows=rows,actions=actions,attempted=attempts,
                missing=missing,feed_size=len(new),rank_size=len(top),old_streak=old,errors=api.errors)


def resolve(api,row,T,salt,until):
    i=row['id']
    story=api.get('item/'+str(i),until)
    if (not isinstance(story,dict) or story.get('id')!=i or story.get('type')!='story'
           or story.get('deleted') or story.get('dead') or not story.get('by')
           or tag(salt,story.get('by'))!=row['author']):
        return dict(id=i,y=None,reason='story')
    kids=story.get('kids',[])
    if not isinstance(kids,list) or not isinstance(story.get('descendants'),int) or (
            story['descendants']>0 and not kids):
        return dict(id=i,y=None,reason='structure')
    unknown=False
    gap=False
    # A single qualifying event establishes success even if another is missing.
    for child in kids[:20]:
        c=api.get('item/'+str(int(child)),until)
        if (not isinstance(c,dict) or c.get('id')!=child or c.get('parent')!=i
                or c.get('type')!='comment' or not isinstance(c.get('time'),int)):
            unknown=True
            continue
        if c['time']<T:
            gap=True
            continue
        if c['time']>=T+HORIZON or c.get('deleted') or c.get('dead'):
            continue
        if not c.get('by'):
            unknown=True
        elif tag(salt,c['by'])!=row['author']:
            return dict(id=i,y=1,reason='visible',gap=gap)
    if len(kids)>20 or unknown:
        return dict(id=i,y=None,reason='incomplete',gap=gap)
    return dict(id=i,y=0,reason='none',gap=gap)


def follow(api,doc,salt):
    T=doc['T']
    started=int(time.time())
    if started<T+HORIZON or started>=T+HORIZON+480:
        raise ValueError('not in outcome window')
    if doc['sealed']>=T or doc['actions']!=plan(doc['rows']):
        raise ValueError('late or changed freeze')
    rows=sorted(doc['rows'],key=lambda row:tag(salt,row['id']))
    return dict(T=T,start=started,labels=[resolve(api,r,T,salt,T+HORIZON+480) for r in rows],
                end=int(time.time()),errors=api.errors)


def run_once(T,op,salt):
    fp=ROOT/f'{T}.freeze.json'
    path=ROOT/f'{T}.{op}.json'
    if path.exists():
        return
    api=PublicFeed()
    if op=='freeze':
        doc=capture(api,T,salt)
        if doc['sealed']>=T:
            raise ValueError('expired')
    else:
        blob=fp.read_bytes()
        doc=follow(api,json.loads(blob),salt)
        doc['freeze_sha256']=sha(blob)
    digest=save(path,doc)
    print(T,op,len(doc.get('rows',doc.get('labels',[]))),int(time.time()),digest,flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--collect',action='store_true',required=True)
    parser.parse_args()
    os.umask(0o077)
    ROOT.mkdir(parents=True,exist_ok=True)
    key=ROOT/'key'
    if not key.exists():
        if list(ROOT.glob('*.freeze.json')):
            raise ValueError('missing local key')
        with key.open('xb') as f:
            f.write(secrets.token_bytes(32))
    salt=key.read_bytes()
    schedule=sorted([(T-300,T,'freeze') for T in TIMES]+[(T+HORIZON+30,T,'outcome') for T in TIMES])
    for when,T,op in schedule:
        path=ROOT/f'{T}.{op}.json'
        if path.exists():
            continue
        while time.time()<when:
            time.sleep(min(30,max(0,when-time.time())))
        try:
            run_once(T,op,salt)
        except (ValueError,OSError,KeyError,TypeError) as e:
            print(T,op,'STOP',type(e).__name__,int(time.time()),flush=True)
    print('done',flush=True)


if __name__=='__main__':
    main()
