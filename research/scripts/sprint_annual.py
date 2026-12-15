"""R4. Same age, activity, family and eligibility rules as R2 but a one-year
horizon starting July 2024. Require all original R2 gates plus >1 perfect
hit per list, else stop. An exploratory different task. See results/sprint48.md.
"""
from datetime import datetime, timezone
import json
from collections import Counter
import numpy as np
from sprint_registry import DAY, D, prefix, dev, records

START = int(datetime(2024,7,1,tzinfo=timezone.utc).timestamp())
END = START + 365*DAY


def annual():
    eligible = set()
    degree = Counter()
    projects = {}
    for u, releases in records():
        history = [r for r in releases if r[0]<START]
        if not history:
            continue
        used = {j for r in history for j in r[1]}
        for j in used:
            if prefix(u)!=prefix(j):
                degree[j] += 1
        if history[-1][0]<START-180*DAY:
            continue
        if 90*DAY <= START-history[0][0] <= 730*DAY and dev(u):
            eligible.add(u)
        if used:
            projects[u] = 1
    targets = {j for j in eligible if 5<=degree[j]<=50}
    sizes = Counter(map(prefix,projects))
    banned, labels = Counter(),Counter()
    for u, releases in records():
        if u not in projects:
            continue
        first = {}
        for t,normal,other in releases:
            if t>=END:
                break
            for j in targets.intersection(normal+other):
                if prefix(u)==prefix(j):
                    continue
                if j not in first or first[j][0]==t and j in normal:
                    first[j] = t, j in normal
        for j,(t,norm) in first.items():
            if t<START:
                banned[j]+=1
            elif norm:
                labels[j]+=1
    rows = [(j,len(projects)-sizes[prefix(j)]-banned[j],labels[j]) for j in sorted(targets)]
    rows = [r for r in rows if r[1]>=200]
    (D/'annual.json').write_text(json.dumps(rows))
    if not rows:
        print('R4 False no targets')
        return
    y = np.array([r[2] for r in rows])
    k = len({prefix(r[0]) for r in rows})
    print('targets families active events nonempty perfect',len(y),k,len(projects),y.sum(),(y>0).sum(),y.clip(max=100).mean())
    print('quantiles',np.quantile(y,[0,.5,.75,.9,.95,.99,1]))
    print('R4',len(y)>=200 and k>=100 and (y>0).mean()>=.25 and y.clip(max=100).mean()>1)


if __name__=='__main__':
    annual()
