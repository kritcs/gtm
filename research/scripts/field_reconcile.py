"""39. All common point scores must agree within 1e-10 per launch, counts exactly.

Compare independent JSON lines with retained aggregate logs. No new estimates.
See results/field_sprint.md for the commit and amendment before the retry.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "runs/field"


def reconcile():
    originals = json.loads((ROOT/'split.out').read_text())
    early = json.loads((ROOT/'replication.out').read_text())['pooled']
    chronology = json.loads((ROOT/'fallback.json').read_text())
    records = [json.loads(line) for line in (ROOT/'independent.jsonl').read_text().splitlines()]
    if sorted(r['source'] for r in records) != sorted(chronology):
        raise ValueError("source mismatch")
    for row in records:
        s, n = row['source'], row['n']
        c = chronology[s]['pooled']
        a, b = row['temporal'], row['split']
        if c['rows'] != n or row['matched'] != n or row['dates'] != len(chronology[s]['by_date']):
            raise ValueError("cohort mismatch")
        if round(a['tie_fraction']*n) != c['ties']:
            raise ValueError("tie count mismatch")
        comparisons = [(a[key],c[key]) for key in ('K','R','tie_K','tie_R')]
        comparisons += [(a['fair'],c['tie_coin']),(a['signed_persistence'],c['transfer']),
                        (b['K'],(c['K0']+c['K'])/2),(b['R'],(c['R0']+c['R'])/2)]
        if s in originals:
            v = originals[s]['primary']
            if n != v['n']:
                raise ValueError('split count mismatch')
            comparisons += [(b['fair_vs_'+x],v['gain_vs_'+y])
                            for x,y in [('coin','coin'),('fixed','best'),('matched','matched')]]
            comparisons += [(b['hindsight']-b['fixed'],v['best_hindsight']),
                            (b['fair']-b['K'],v['gain_vs_keep']),
                            (b['fair']-b['R'],v['gain_vs_replace'])]
        else:
            if n != early['markets']:
                raise ValueError('replication count mismatch')
            comparisons.append((a['hindsight']-a['fixed'],early['oracle_gain']))
            for x,y in [('K','tie_K'),('fair','fair'),('R','tie_R')]:
                v = early['ties'][x]
                comparisons += [(b[y+'_vs_matched'],v['held_vs_matched']),
                                (b['hindsight']-b['fixed'],v['held_oracle_gain'])]
                for k,q in [('K','K'),('R','R'),('fixed','best')]:
                    comparisons += [(a[y]-a[k],v['late_vs_'+q]),(b[y]-b[k],v['held_vs_'+q])]
        errors = [abs(x-y/n) for x,y in comparisons]
        if not all(d <= 1e-10 for d in errors):
            raise ValueError((s,errors))
        print(s,n,len(errors),max(errors))


if __name__ == '__main__':
    reconcile()
