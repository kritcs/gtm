"""Registration 60, J2 and J3. Synthetic exhaustive checks only.

J2 requires exact agreement on joint margins and both cheapest possible
certificates. J3 requires both queue objectives to attain their exhaustive
optima and the same selection after known hits change. Any discrepancy
fails the corresponding check. Run explicitly after the code is frozen.
"""
from itertools import combinations, product

import pytest

from scripts.belief_joint import optimize


ARMS = ("G", "X", "H", "exchange", "operator")
CHOSEN = set("12345")

# Eight toy accounts per site. Account numbers can recur at different sites.
# Rows contain outcomes, then the five rival lists, in ARMS order.
SHARED = ("1?01??0?", "12346", "12456", "13467", "12467", "12378")
SECOND = ("?0010?1?", "23456", "12348", "23458", "13458", "12346")
NO_OPERATOR = (*SECOND[:-1], None)
COMPETING = ("111011??", "12347", "12348", "12347", "12348", "12347")
TIEBREAK = ("1100??00", "12346", "12347", "12347", "12347", "12347")
TIE = ("10000000", "12345", "23456", "23457", "23458", "34567")
WIN = ("10000000", "23456", "23457", "23458", "34567", "34568")
CASES = (
    (TIE,), (WIN,), ((*WIN[:-1], None),), ((*TIE[:-1], None),),
    (COMPETING,), (TIEBREAK,), (SHARED,), (SHARED, SECOND), (SHARED, NO_OPERATOR),
)


def fixture(rows, flip=False):
    """Build the optimizer input and a separate list of literal roster scores."""
    cases, labels, rivals, proposed = {}, {}, {}, set()
    arms = ARMS if all(row[-1] is not None for row in rows) else ARMS[:-1]
    for s, (outcomes, *lists) in enumerate(rows, 1):
        firm = f"S{s}"
        keys = {str(i): (firm, f"A{i}") for i in range(1, 9)}
        for i, value in enumerate(outcomes, 1):
            if value != "?":
                labels[keys[str(i)]] = int(value) ^ int(flip)
        chosen = {keys[i] for i in CHOSEN}
        proposed.update(chosen)
        cases[firm] = {}
        for arm, picks in zip(ARMS, lists, strict=True):
            if picks is None:
                continue
            other = {keys[i] for i in picks}
            low = sum(labels.get(i, 0) for i in chosen - other)
            low -= sum(labels.get(i, 1) for i in other - chosen)
            disputed = {a for s, a in (chosen ^ other) - labels.keys()}
            cases[firm][arm] = (low, disputed)
            if arm in arms:
                rivals.setdefault(arm, set()).update(other)

    unknown = sorted(set().union(*(proposed ^ r for r in rivals.values())) - labels.keys())
    completions = []
    for values in product((0, 1), repeat=len(unknown)):
        # An unresolved account shared by every list cancels from every score.
        y = labels | dict(zip(unknown, values))
        hits = sum(y.get(i, 0) for i in proposed)
        gains = {arm: hits - sum(y.get(i, 0) for i in other) for arm, other in rivals.items()}
        completions.append((y, gains))
    return cases, unknown, completions


def enumerate_checks(cases, unknown, completions, cap):
    """Partition full outcomes by what each possible audit would reveal."""
    for n in range(len(unknown) + 1):
        for keys in combinations(unknown, n):
            if any(sum(s == firm for s, _ in keys) > cap for firm in cases):
                continue
            groups = {}
            for y, gains in completions:
                groups.setdefault(tuple(y[k] for k in keys), []).append(gains)
            for compatible in groups.values():
                low = {arm: min(g[arm] for g in compatible) for arm in compatible[0]}
                high = {arm: max(g[arm] for g in compatible) for arm in compatible[0]}
                hold = len(low) == len(ARMS) and min(low.values()) > 0
                fail = min(high.values()) <= 0
                yield frozenset(keys), hold, fail, {arm: high[arm] - low[arm] for arm in low}


@pytest.mark.parametrize("rows", CASES)
def test_j2(rows):
    cases, unknown, completions = fixture(rows)
    margins = [min(gains.values()) for _, gains in completions]
    bounds = [min(margins), max(margins)]
    for cap in (0, 1, 2, 20):
        report, _ = optimize(cases, cap)
        checks = list(enumerate_checks(cases, unknown, completions, cap))
        assert report["complete_margin"] == bounds
        assert report["joint_margin"] == (bounds if all(row[-1] for row in rows) else None)
        assert report["min_for_hold"] == min((len(k) for k, h, _, _ in checks if h), default=None)
        assert report["min_for_fail"] == min((len(k) for k, _, f, _ in checks if f), default=None)


@pytest.mark.parametrize("rows", CASES)
def test_j3(rows):
    cases, unknown, completions = fixture(rows)
    changed, _, _ = fixture(rows, flip=True)
    for cap in (0, 1, 2, 20):
        report, selected = optimize(cases, cap)
        assert optimize(changed, cap)[1] == selected
        widths = {}
        for keys, _, _, residual in enumerate_checks(cases, unknown, completions, cap):
            assert widths.setdefault(keys, residual) == residual
        assert report["width_before"] == widths[frozenset()]
        observed = widths[frozenset(selected)]
        assert report["width_if_verified"] == observed
        assert (max(observed.values()), sum(observed.values())) == min(
            (max(w.values()), sum(w.values())) for w in widths.values()
        )
