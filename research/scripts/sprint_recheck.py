"""R3 of results/sprint48.md. Hold only for exact reconstruction of both
development cohorts and every eligible count and label count from raw archive.
"""
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
import tarfile

DIR = Path('data/sprint')


def fam(name):
    return name.lower().replace('_','-').partition('-')[0]


def run():
    births, activity = {}, set()
    peers, normal, banned, events = [Counter() for _ in range(2)], [Counter() for _ in range(2)], [Counter() for _ in range(2)], [Counter() for _ in range(2)]
    candidates = set()
    dates = Counter()
    with tarfile.open(DIR/'index.tar.gz','r|gz',stream=True) as archive:
        for entry in archive:
            if not entry.isfile() or entry.name.count('/') < 2:
                continue
            past, any_first, is_normal = set(), {}, set()
            birth, last = '9999', ''
            for line in archive.extractfile(entry):
                # Only inspect the public clock before any raw fields.
                record = json.loads(line)
                when = record['pubtime']
                if when >= '2025-09-29':
                    continue
                assert len(when)==20 and when.endswith('Z')
                src = record['name']
                if when < '2025-07-01':
                    birth, last = min(birth,when), max(last,when)
                    dates[when[:7]] += 1
                for dep in record['deps']:
                    if dep.get('registry'):
                        continue
                    dest = dep.get('package',dep['name'])
                    norm = dep.get('kind') not in ('build','dev')
                    if when < '2025-07-01' and norm:
                        past.add(dest)
                    if when >= '2025-07-01' and int(hashlib.sha256(fam(dest).encode()).hexdigest()[0:2],16)%2:
                        continue
                    if dest not in any_first or any_first[dest] > when:
                        any_first[dest] = when
                        is_normal.discard(dest)
                    if any_first[dest]==when and norm:
                        is_normal.add(dest)
            if not last:
                continue
            births[src] = birth
            if last >= '2025-01-02':
                activity.add(src)
                if past:
                    candidates.add(src)
                    peers[1][fam(src)] += 1
            for dest, when in any_first.items():
                if dest==src:
                    continue
                for s in range(1+int(fam(src)!=fam(dest))):
                    if dest in past:
                        normal[s][dest] += 1
                    if src in candidates:
                        if when < '2025-07-01':
                            banned[s][dest] += 1
                        elif dest in is_normal:
                            events[s][dest] += 1
    print('pre-origin months', min(dates), max(dates), 'distinct',len(dates),'active candidates',len(candidates))
    for s in range(2):
        reconstructed = {}
        for j in activity:
            if int(hashlib.sha256(fam(j).encode()).hexdigest()[:2],16)%2:
                continue
            age = (date(2025,7,1)-date.fromisoformat(births[j][:10])).days
            age -= (births[j][11:19]!='00:00:00')/2
            if 90<=age<=730 and 5<=normal[s][j]<=50:
                n = len(candidates)-banned[s][j]-(peers[1][fam(j)] if s else int(j in candidates))
                if n>=200:
                    reconstructed[j]=(n,events[s][j])
        old = {k:(n,y) for k,n,y in json.loads((DIR/f'cohort{s}.json').read_text())}
        print('mode',s,'diff entries',len(old.items() ^ reconstructed.items()),'R3',old==reconstructed)

if __name__=='__main__':
    run()
