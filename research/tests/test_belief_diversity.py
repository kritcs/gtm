from fractions import Fraction as F
from itertools import combinations
import random
from scripts.belief_diversity import one


def test_exact_tie_expectation():
    rng = random.Random(76)
    for n in range(2,11):
        ids = list(range(n))
        for k in (1,2,4,8):
            for _ in range(12):
                stars = {i:rng.choice([1,1,2,2,3]) for i in ids}
                y = {i for i in ids if rng.random()<.15}
                r = {a:rng.sample(ids,n) for a in ['p','a','system']}
                r['stars'] = sorted(ids,key=lambda i:-stars[i])
                pivot = stars[r['stars'][min(k,n)-1]]
                must = {i for i in ids if stars[i]>pivot}
                tie = [i for i in ids if stars[i]==pivot]
                machine = set(r['p'][:k]+r['system'][:k])
                combined = machine | set(r['a'][:k])
                all_draws = list(combinations(tie,min(k,n)-len(must)))
                q = one(r,y,stars,k)
                for col in ('own','backfill','random','slots'):
                    expected = F()
                    for subset in all_draws:
                        roster = combined|must|set(subset)
                        m = len(roster)
                        fill = machine|set([i for i in r['p'] if i not in machine][:m-len(machine)])
                        other = list(combinations(set(ids)-combined,m-len(combined)))
                        alternatives = sum(bool((set(v)|combined)&y) for v in other)
                        expected += dict(own=int(bool(roster&y)),backfill=int(bool(fill&y)),
                                         random=F(alternatives,len(other)),slots=m)[col]
                    assert expected/len(all_draws)==q[col]
