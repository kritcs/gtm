"""63. Exploratory after 62. U1 known 60-70% mechanical share and identities.
U2 positive case-mean gain, U3 positive gain over historical reweighting,
U4 positive hits vs same in every month deletion. Lower >0 holds, upper
<=0 fails, else unresolved. U5 exact checks. See results/third_party.md.
"""
import json
from scripts import court_score as base
from scripts import court_ties as audit

PAIRS = (('B','S'), ('S','flat'), ('flat','C'), ('B','C'), ('D','C'))


def run():
    if not __debug__:
        raise RuntimeError("use assertions")
    archive = base.court_reference.replay()
    result = {key:[] for key in PAIRS}
    for key,m,M,R,E,y,_ in base.inputs():
        p = archive.pop(key)
        b = p['B']
        p['S'] = [(z+base.mean(b))/2 for z in b]
        p['D'] = [(z+r)/2 for z,r in zip(b,R)]
        assert sum(b)==sum(p['S'])
        assert len(set(x-z for x,z in zip(p['flat'],p['S']))) == 1
        select = {a:base.pick(v) for a,v in p.items()}
        assert select['S']==select['B']
        differences = []
        for a,c in PAIRS:
            left,right = select[c],select[a]
            assert left==audit.marginals(p[c]) and right==audit.marginals(p[a])
            delta = base.contrast({'C':p[c], 'ref':p[a]}, {'C':left,'ref':right},y,'ref')
            seen = y[0] is not None
            result[a,c].append((m,seen,delta))
            if seen:
                differences.append(delta['brier_lo'])
                assert differences[-1]==base.loss(p[a],y)[0]-base.loss(p[c],y)[0]
        if differences:
            assert sum(differences[:3])==differences[3]
    assert not archive
    out = {}
    for (a,c), rows in result.items():
        assert len(rows)==68
        hit = lambda k: sum(q[k] for _,_,q in rows)
        err = lambda k: base.mean([q[k] for _,_,q in rows])
        months = {m for m,_,_ in rows}
        omit = [min(sum(q[k] for m,_,q in rows if m!=month) for month in months)
                for k in ('lo','hi')]
        out[a+'_'+c] = dict(observed=base.mean([q['brier_lo'] for _,ok,q in rows if ok]),
                            known=hit('gained')-hit('lost'), changes=hit('changes'),
                            errors=[err('brier_lo'),err('brier_hi')], hits=[hit('lo'),hit('hi')],
                            min_omit=omit)
    def verdict(bounds):
        lo,hi = bounds
        return 'hold' if lo>0 else 'fail' if hi<=0 else 'unresolved'
    share = out['B_S']['observed']/out['B_C']['observed']
    verdicts = [0.6<=share<=0.7,verdict(out['S_flat']['errors']),verdict(out['D_C']['errors']),
                verdict(out['D_C']['min_omit']),True]
    return dict(scores=out,share=share,verdicts=verdicts)


if __name__ == '__main__':
    print(json.dumps(run(),default=float,indent=1))
