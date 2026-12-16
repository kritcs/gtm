"""Offline arithmetic for a proposed matched identity-reveal study.

No field data, experiment, randomization or hypothesis test is run on import.
Before use register assignment and scoring and independently check freeze times,
the committed roster, assignment probabilities and outcome ascertainment.
"""
from collections import defaultdict
from fractions import Fraction
from itertools import product
import re


FIELDS = frozenset("startup account pair arm g p0 p1 event".split())


def _probability(value):
    if not re.fullmatch(r"(?:0|1|0?\.[0-9]+|1\.0+)", value):
        raise ValueError("expected a decimal probability in [0,1]")
    return Fraction(value)


def _gain(row):
    """Bound the reduction in Brier loss, using the same outcome in both terms."""
    g = _probability(row["g"])
    p0, p1 = (g if row[k] == "pass" else _probability(row[k]) for k in ("p0", "p1"))
    possible = (0, 1) if row["event"] == "?" else (int(row["event"]),)
    gains = [(p0 - y)**2 - (p1 - y)**2 for y in possible]
    return min(gains), max(gains)


def _two_sided(differences):
    """Exact conditional sharp-null probability, including ties and observed draw."""
    observed = abs(sum(differences))
    extreme = sum(abs(sum(s * d for s, d in zip(sign, differences))) >= observed
                  for sign in product((-1, 1), repeat=len(differences)))
    return Fraction(extreme, 2**len(differences))


def score(rows):
    """Score one or more firms, each with ten distinct pairs and twenty accounts.

    Each mapping has exactly the string fields startup, account, pair (S, A, P
    followed by digits), arm (reveal or retest), g (frozen automatic probability),
    p0 and p1 (initial and second answers, decimal probabilities or 'pass'), and
    event ('0', '1', '?'). An explicit pass uses g. Blank answers are invalid.

    Bounds are exact Fractions for the mean paired difference in Brier gains,
    reveal minus retest. Positive values favor reveal. Missing binary outcomes
    can vary freely, including across accounts within a pair. Equal weight per
    pair within each firm and per firm overall. No assumption of random missingness.

    Only one complete firm gets a two-sided p-value. It requires preassigned
    pairs and independent fair within-pair coins, conditional on a sharp null
    that assignment leaves every account's gain unchanged. It says nothing
    about variation across firms. Missing outcomes suppress the test even
    when they cannot change the score.
    """
    sites = defaultdict(lambda: defaultdict(dict))
    seen = set()
    missing = defaultdict(int)
    for row in rows:
        if set(row) != FIELDS or not all(isinstance(v, str) for v in row.values()):
            raise ValueError("expected the full set of string fields")
        s, a, p, arm = (row[k] for k in ("startup", "account", "pair", "arm"))
        if not all(re.fullmatch(prefix + "[0-9]+", key)
                   for prefix, key in zip("SAP", (s, a, p))):
            raise ValueError("invalid startup, account or pair identifier")
        if (s, a) in seen:
            raise ValueError("duplicate account in firm")
        seen.add((s, a))
        if arm not in ("reveal", "retest") or arm in sites[s][p]:
            raise ValueError("expected one reveal and one retest per pair")
        if row["event"] not in ("0", "1", "?"):
            raise ValueError("invalid event")
        missing[s] += row["event"] == "?"
        sites[s][p][arm] = _gain(row)
    if not sites:
        raise ValueError("empty roster")

    firms = {}
    p_value = None
    for s, pairs in sites.items():
        if len(pairs) != 10 or any(len(arms) != 2 for arms in pairs.values()):
            raise ValueError("expected ten complete pairs per firm")
        low, high = [], []
        for arms in pairs.values():
            r0, r1 = arms["reveal"]
            t0, t1 = arms["retest"]
            low.append(r0 - t1)
            high.append(r1 - t0)
        firms[s] = dict(lower=sum(low) / 10, upper=sum(high) / 10, missing=missing[s])
        if len(sites) == 1 and not missing[s]:
            p_value = _two_sided(low)
    return dict(lower=sum(x["lower"] for x in firms.values()) / len(firms),
                upper=sum(x["upper"] for x in firms.values()) / len(firms),
                by_startup=firms, p_value=p_value)
