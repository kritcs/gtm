"""46. Exploratory attribution given the favorable width-four observation.
Predict at L=4 the full top-L union fails to beat a graph+platform union
backfilled to identical size (A1), or a control replacing the expected-stars
list with random remaining movies at equal unique width (A2). Score each
prediction separately: holds iff corresponding expected gain <= 0, fails
otherwise. Randomize only boundary ties of expected stars. Preserve lexical
tie breaks as a separate sensitivity. No refits. See results/belief_sprint.md.
"""
import csv
import json
from fractions import Fraction as F
from math import comb

if __package__:
    from . import belief_support as s
else:
    import belief_support as s


def hit(candidates,positives):
    return int(not candidates.isdisjoint(positives))


def random_gain(pool,positives,k):
    """Exact chance of at least one hit in k uniformly drawn unseen candidates."""
    return 1-F(comb(len(pool-positives),k),comb(len(pool),k))


def one(ranks,positive,stars,L):
    p = ranks['p']
    machine = set(p[:L]+ranks['system'][:L])
    combined = machine | set(ranks['a'][:L])
    cutoff = stars[ranks['stars'][min(len(p),L)-1]]
    above = {i for i in p if stars[i]>cutoff}
    tied = {i for i in p if stars[i]==cutoff}
    draw = min(L,len(p))-len(above)
    base = combined | above
    outside = tied-base
    width = len(base)
    # Within the tied set choose draw movies. Condition on j new ones.
    result = dict(own=F(),backfill=F(),random=F(),slots=F())
    norm = F()
    for j in range(max(0,draw-len(tied-outside)),min(draw,len(outside))+1):
        w = F(comb(len(outside),j)*comb(len(tied-outside),draw-j),comb(len(tied),draw))
        norm += w
        m = width+j
        filled = machine | set([i for i in p if i not in machine][:m-len(machine)])
        if len(filled)!=m:
            raise ValueError('backfill mismatch')
        actual = 1 if hit(base,positive) else random_gain(outside,positive,j)
        random = 1 if hit(combined,positive) else random_gain(set(p)-combined,positive,m-len(combined))
        for key,value in [('own',actual),('backfill',hit(filled,positive)),('random',random),('slots',m)]:
            result[key] += w*value
    if norm != 1:
        raise ValueError('lost probability mass')
    fixed = combined | set(ranks['stars'][:L])
    filled = machine | set([i for i in p if i not in machine][:len(fixed)-len(machine)])
    return dict(**result,lexical=hit(fixed,positive),lexical_backfill=hit(filled,positive),
                tied=int(draw<len(tied)),machine=hit(machine,positive),three=hit(combined,positive))


def summary(rows):
    groups = {}
    for r in rows:
        groups.setdefault((r['T'],r['u']),[]).append(r)
    out = {}
    for L in s.BUDGETS:
        total = {}
        for g in groups.values():
            if len(g)<2:
                continue
            ranks,y = next(s.decisions(g))
            x = one(ranks,y,{r['i']:float(r['stars']) for r in g},L)
            for k,v in x.items():
                total[k] = total.get(k,0)+v
        for k in ['backfill','random']:
            total['net_vs_'+k] = total['own'] - total[k]
        out[L] = total
    return dict(budgets=out,holds=dict(A1=out[4]['net_vs_backfill']<=0,
                                      A2=out[4]['net_vs_random']<=0))


if __name__=='__main__':
    with (s.OUT/'belief_predictions.csv').open(newline='') as stream:
        report = summary(csv.DictReader(stream))
    original = json.loads((s.OUT/'belief_support.json').read_text())
    for L,v in report['budgets'].items():
        if v['lexical']!=original['budgets'][str(L)]['all']['hits']:
            raise ValueError('wrong frozen inputs')
    print(json.dumps(report,indent=2,default=float,allow_nan=False))
