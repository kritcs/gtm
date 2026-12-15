"""Exploratory development only, results/sprint48.md. R1 >=99% timestamps.
R2 holds iff prefix-excluded dev has >=200 markets, >=100 families, >=25%
nonempty and oracle >.5. Usage: python scripts/sprint_registry.py extract|score
"""
import gzip
import hashlib
import json
import re
import sys
import tarfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

D = Path('data/sprint')
SHA = '81e0afe5c6c301bc3e04a7e91923e632bb06dd7b'
T = int(datetime(2025, 7, 1, tzinfo=timezone.utc).timestamp())
DAY = 86400
STOP = T + 90 * DAY


def prefix(x):
    return re.split('[-_]', x.lower(), maxsplit=1)[0]


def dev(name):
    return hashlib.sha256(prefix(name).encode()).digest()[0] % 2 == 0


def clean(row):
    try:
        t = datetime.fromisoformat(row['pubtime'])
        if t.tzinfo is None or t.utcoffset().total_seconds() != 0:
            return None
    except (KeyError, ValueError, TypeError):
        return None
    ts = int(t.timestamp())
    if ts >= STOP:
        return ()
    deps = {}
    for dep in row['deps']:
        if dep.get('registry') is not None:
            continue
        name = dep.get('package') or dep['name']
        deps[name] = deps.get(name, False) or dep.get('kind') in ('normal', None)
    # Do not retain other target families' development-window outcomes.
    if ts >= T:
        deps = {k:v for k,v in deps.items() if dev(k)}
    return ts, sorted(k for k,v in deps.items() if v), sorted(k for k,v in deps.items() if not v)


def extract():
    counts = Counter()
    tmp = D / 'early.tmp'
    with tarfile.open(D/'index.tar.gz', 'r|gz', stream=True) as tar, gzip.open(tmp,'wt',compresslevel=1) as f:
        for m in tar:
            if not m.isfile():
                continue
            root, path = m.name.split('/',1)
            assert root.endswith(SHA)
            if '/' not in path or path.startswith('.'):
                continue
            releases, versions = [], set()
            for line in tar.extractfile(m):
                row = json.loads(line)
                counts['rows'] += 1
                r = clean(row)
                if r is None:
                    counts['missing'] += 1
                elif r:
                    assert row['vers'] not in versions
                    versions.add(row['vers'])
                    releases.append(r)
                    name = row['name']
                    assert name.lower() == path.split('/')[-1]
            if releases and min(r[0] for r in releases) < T:
                f.write(json.dumps([name, sorted(releases)],separators=(',',':'))+'\n')
    counts['R1'] = counts['missing'] <= counts['rows']*.01
    print(dict(counts),flush=True)
    (D/'coverage.json').write_text(json.dumps(counts))
    tmp.replace(D/'early.gz')


def records():
    with gzip.open(D/'early.gz','rt') as f:
        for line in f:
            yield json.loads(line)


def first(releases):
    history, outcomes = {}, {}
    for ts, normal, other in releases:
        for names, flag in [(normal,True),(other,False)]:
            for x in names:
                if ts < T:
                    history[x] = history.get(x,False) or flag
                elif x not in history:
                    prev = outcomes.get(x)
                    if prev is None or (ts == prev[0] and flag):
                        outcomes[x] = ts, flag
    return history, {x for x,(_,ok) in outcomes.items() if ok}


def score():
    import numpy as np
    active, targets = set(), set()
    degrees = [Counter(),Counter()]
    for u, rel in records():
        past = [r for r in rel if r[0] < T]
        recent = past[-1][0] >= T - 180*DAY
        if recent and any(r[1] for r in past):
            active.add(u)
        if recent and dev(u) and 90*DAY <= T-past[0][0] <= 730*DAY:
            targets.add(u)
        for j in {x for r in past for x in r[1]} - {u}:
            degrees[0][j] += 1
            if prefix(j) != prefix(u):
                degrees[1][j] += 1
    sizes = Counter(map(prefix,active))
    cohorts = [{j for j in targets if 5 <= d[j] <= 50} for d in degrees]
    banned, positives = [Counter(),Counter()], [Counter(),Counter()]
    for u, rel in records():
        if u not in active:
            continue
        hist, events = first(rel)
        for mode, cohort in enumerate(cohorts):
            for j in cohort.intersection(hist):
                if j != u and (not mode or prefix(u) != prefix(j)):
                    banned[mode][j] += 1
            for j in cohort & events:
                if j != u and (not mode or prefix(u) != prefix(j)):
                    positives[mode][j] += 1
    print('active', len(active), 'dev age-active', len(targets))
    for mode, cohort in enumerate(cohorts):
        rows = []
        for j in sorted(cohort):
            excluded = sizes[prefix(j)] if mode else int(j in active)
            n = len(active) - excluded - banned[mode][j]
            if n >= 200:
                rows.append((j,n,positives[mode][j]))
        (D/f'cohort{mode}.json').write_text(json.dumps(rows))
        if not rows:
            print(mode,'no markets, fail')
            continue
        y = np.array([r[2] for r in rows])
        stats = dict(markets=len(y),families=len({prefix(r[0]) for r in rows}),
                     events=int(y.sum()),nonempty=float((y>0).mean()),
                     oracle=float(y.clip(max=100).mean()),
                     eligible_range=[min(r[1] for r in rows),max(r[1] for r in rows)],
                     quantiles=np.quantile(y,[0,.5,.75,.9,.95,.99,1]).tolist())
        print(mode, json.dumps(stats))
        if mode:
            print('R2', len(y)>=200 and stats['families']>=100 and stats['nonempty']>=.25 and stats['oracle']>.5)


if __name__ == '__main__':
    if sys.argv[1] == 'extract':
        extract()
    elif sys.argv[1] == 'score':
        assert json.loads((D/'coverage.json').read_text())['R1']
        score()
    else:
        raise ValueError('extract or score')
