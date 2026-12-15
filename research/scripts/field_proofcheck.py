"""Synthetic proof checks only. No file inputs or empirical predictions.

Predictions and hold rule, all exact rational arithmetic:
1. For every binary vector, n=2..4, every nonempty proper support size,
   direct partitions match the cross moment, means and coin identity.
2. For every independent risk vector over {0,1/2,1}, n=2,3, every such
   support and upper threshold, T has the stated heterogeneity penalty and
   E[gB] <= E[g] theta <= theta_+. Both moment bounds hold for true m.
3. Each named invalid extension has the exact counterexample in witnesses().
Hold only if all equalities and inequalities pass. Any mismatch fails.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import prod


def require(condition, case):
    if not condition:
        raise AssertionError(case)


@lru_cache(None)
def partitions(bits, s):
    """Average over distinct index subsets in each arm, R followed by K."""
    n = len(bits) // 2
    d = sum(bits[:n]) - sum(bits[n:])
    choices = list(combinations(range(n), s))
    mass = F(1, len(choices) ** 2)
    rows = []
    for r, k in product(choices, repeat=2):
        u = sum(bits[i] for i in r) - sum(bits[n+i] for i in k)
        rows.append((mass, u, F(n*u, s), F(n*(d-u), n-s), r))
    return rows


def majority(u):
    return F(1 + (u > 0) - (u < 0), 2)


def fixed(bits, s):
    n = len(bits) // 2
    r, k = sum(bits[:n]), sum(bits[n:])
    d = r-k
    rows = partitions(bits, s)
    a = sum(q*x for q, _, x, _, _ in rows)
    b = sum(q*y for q, _, _, y, _ in rows)
    t = sum(q*x*y for q, _, x, y, _ in rows)
    coin = sum(q*(majority(u)-F(1, 2))*(d-u) for q, u, *_ in rows)
    signed = sum(q*((u > 0)-(u < 0)) for q, u, *_ in rows)
    magnitude = sum(q*abs(u) for q, u, *_ in rows)
    require(a == b == d and t == d*d-F(r*(n-r)+k*(n-k), n-1)
            and 2*coin == d*signed-magnitude
            and (r+k != 1 or coin == 0), (bits, s))


def independent(p, s):
    """p uses Fractions. Accumulate the joint law of U and the B payoff."""
    n = len(p) // 2
    theta = sum(p[:n])-sum(p[n:])
    penalty = F(n, n-1)*sum((x-sum(arm)/n)**2
                           for arm in (p[:n], p[n:]) for x in arm)
    mass, payoff = [F()]*(2*s+1), [F()]*(2*s+1)
    t = F()
    for bits in product((0, 1), repeat=2*n):
        w = prod(x if hit else 1-x for x, hit in zip(p, bits))
        if w:
            for q, u, a, b, _ in partitions(bits, s):
                mass[u+s] += w*q
                payoff[u+s] += w*q*b
                t += w*q*a*b
    require(sum(mass) == 1 and sum(payoff) == theta and
            t == theta**2-penalty, (p, s, t))
    for start in range(2*s+2):
        require(sum(payoff[start:]) <= sum(mass[start:])*theta <= max(theta, 0),
                (p, s, start))
    return theta, t


def moments(means):
    """Equiprobable X states with n=2. Check upper bound by squaring."""
    mu = F(sum(means), len(means))
    m = F(sum(x*x for x in means), len(means))
    value = F(sum(max(0, x) for x in means), len(means))-max(0, mu)
    require(max(0, (m/2-abs(mu))/2) <= value and
            (2*value+abs(mu))**2 <= m, means)


def uniform_world(states, s):
    t = gain = delta = F()
    for bits in states:
        for q, _, a, b, _ in partitions(bits, s):
            delta += q*b
            t += q*a*b
            gain += q*majority(a)*b
    require(delta == 0, states)
    return t/len(states), gain/len(states)


def witnesses():
    # A shock violates both bounds. Odd parity violates only majority.
    require(uniform_world([(1,1,0,0), (0,0,1,1)], 1) == (4, 1), 'shock')
    odd = [v for v in product((0, 1), repeat=6)
           if (v[0]+v[1]+v[3]+v[4]) % 2]
    for ix in combinations(range(6), 3):
        for triple in product((0, 1), repeat=3):
            require(sum(tuple(v[i] for i in ix) == triple for v in odd) == 4, ix)
    require(uniform_world(odd, 2) == (0, F(1, 24)), 'parity')

    # Identical deterministic arms. Reverse majority or vary prior by S.
    rows = partitions((1,0,1,0), 1)
    require(sum(q*(1-majority(u))*b for q,u,_,b,_ in rows) == F(1,2), 'reverse')
    require(sum(q*b for q,_,_,b,r in rows if r == (1,)) == F(1,2), 'prior')

    # Signed singleton and full arms, known at decision. T understates m.
    states = [(1,0,0,0), (0,0,1,0)]*3 + [(1,1,0,0), (0,0,1,1)]
    means = [sum(v[:2])-sum(v[2:]) for v in states]
    value = F(sum(max(d, 0) for d in means), len(states))
    t, _ = uniform_world(states, 1)
    require(t == 1 and value == F(5,8) and 4*value**2 > t, 'upper')


def main():
    for n in (2, 3, 4):
        for s in range(1, n):
            for bits in product((0, 1), repeat=2*n):
                fixed(bits, s)
    for n in (2, 3):
        for s in range(1, n):
            for p in product((F(0), F(1,2), F(1)), repeat=2*n):
                independent(p, s)
    for means in product((F(i,2) for i in range(-4,5)), repeat=3):
        moments(means)
    witnesses()
    print("All synthetic proof checks passed.")


if __name__ == '__main__':
    main()
