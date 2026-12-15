"""Proposed preregistration, H&M development only. Per source, predict
R1 fewer than 10 launches with nonzero gains in both halves.
R2 no positive recurrence clearing ALL three one-sided controls at .025.
R3 early winner (ties to frozen ridge) does not strictly beat every frozen
policy on late hits. Each holds exactly as stated. Retire unless all three
predictions fail for the same source. No pooling across sources or retuning.
Run after registration: OMP_NUM_THREADS=2 .venv/bin/python scripts/field_retail.py
"""
from hashlib import sha256
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

import audience_auto as auto

KEY = auto.KEY
CELLS = ["K0", "R0", "K1", "R1"]
OUT = Path("runs/field")


def first_events(db, roster):
    db.register("retail_dev", roster[["j"]])
    return db.execute("""
        SELECT j,u,min(d) AS first_day FROM tx JOIN styles ON i=article_id
        SEMI JOIN retail_dev USING(j) SEMI JOIN active USING(u)
        ANTI JOIN early USING(j,u) WHERE d BETWEEN 0 AND 27 GROUP BY j,u
    """).df()


def selections(rows, date, users, first):
    records = []
    for j, source, base, _, alt in rows:
        for side, idx in (("K", base[80:]), ("R", alt)):
            records.extend((source, date, j, side, users[i], first[i]) for i in idx)
    return pd.DataFrame(records, columns=KEY + ["side", "account", "first"])


def recover():
    started = perf_counter()
    models, selectors, previous, seen = auto.train()
    print("Training seconds", perf_counter()-started, flush=True)
    accounts, checks = [], []
    for k, date in enumerate(auto.DATES, 2):
        started = perf_counter()
        db, roster, x, specs = auto.development_pool(date, k)
        try:
            assert not seen.intersection(roster.j)
            seen.update(roster.j)
            rows, features, gaps = auto.plans(x, models)
            choices, _ = auto.freeze(date, rows, features, gaps, specs, selectors, previous)
            users = x.u.to_numpy()
            pairs = pd.MultiIndex.from_frame(x[["j", "u"]])
            del x
            frozen = perf_counter()
            truth = first_events(db, roster).set_index(["j", "u"]).first_day
        finally:
            db.close()
        first = truth.reindex(pairs, fill_value=-1).to_numpy()
        frame = auto.counts(rows, first >= 0, date)
        previous = auto.last_choice(frame)
        check = frame.merge(choices, on=KEY, validate="one_to_one")
        check["buyers"] = check["product"].map(specs.buyers)
        checks.append(check)
        accounts.append(selections(rows, date, users, first))
        del users, pairs, truth, first
        print(date, "plan seconds", frozen-started, "outcome seconds", perf_counter()-frozen, flush=True)
    a = pd.concat(accounts, ignore_index=True)
    lookup = {u: sha256(f"field-retail-v1/{u}".encode()).hexdigest()
              for u in a.account.unique()}
    assert len(set(lookup.values())) == len(lookup)
    a.account = a.account.map(lookup)
    return a, pd.concat(checks, ignore_index=True)


def aggregate(a, size=20):
    assert not a.duplicated(KEY + ["account"]).any()
    assert a["first"].isin(range(-1, 28)).all()
    assert a.side.isin(["K", "R"]).all()
    groups = KEY + ["side"]
    assert a.groupby(groups).size().unstack().eq(size).all().all()
    hits = a.assign(early=a["first"].between(0, 13), late=a["first"].ge(14))
    cells = hits.groupby(groups)[["early", "late"]].sum().unstack()
    cells.columns = [side + str(int(window == "late")) for window, side in cells.columns]
    return cells[CELLS].reset_index()


def verify(cells, check, saved):
    auto.verify(check, saved)
    cols = ["incumbent", "expanded", *auto.POLICIES]
    pd.testing.assert_frame_equal(check.set_index(KEY)[cols].sort_index(),
                                  saved.set_index(KEY)[cols].sort_index(),
                                  check_exact=True, check_dtype=False)
    result = cells.merge(check, on=KEY, validate="one_to_one")
    assert len(result) == len(cells) == len(check)
    assert (result.K0 + result.K1 == result.old).all()
    assert (result.R0 + result.R1 == result.offer).all()
    assert result.buyers.between(5, 50).all()
    return result


def cross_halves(a):
    """Fixed hash ordering within each side. No person in both folds on a side."""
    ordered = a.sort_values("account")
    first_half = ordered.groupby(KEY + ["side"]).cumcount() < 10
    left, right = (aggregate(ordered.loc[mask], 10).set_index(KEY)
                   for mask in (first_half, ~first_half))
    return (np.sign(left.R0-left.K0)*(right.R1-right.K1)
            + np.sign(right.R0-right.K0)*(left.R1-left.K1)).rename("cross")


def controls(g, draws=9999, seed=20261215):
    """Shuffle late gains within matched strata. Separately simulate attrition."""
    rng = np.random.default_rng(seed)
    s = np.sign((g.R0-g.K0).to_numpy(dtype=int))
    d = (g.R1-g.K1).to_numpy(dtype=int)
    observed = int(s @ d)
    result = {}
    def record(name, null):
        result[name+"_mean"] = null.mean()
        result[name+"_p"] = (1 + (null >= observed).sum()) / (draws + 1)

    # Zero late gains carry no information about the within-launch allocation.
    bands = pd.cut(g.buyers, [4, 10, 20, 50], labels=False)
    for name, keys in (("date", [g.date]), ("matched", [g.date, bands])):
        null = np.zeros(draws, dtype=int)
        for ix in g.groupby(keys).indices.values():
            if not np.any(s[ix]) or not np.any(d[ix]):
                continue
            for start in range(0, draws, 256):
                batch = null[start:start+256]
                batch += rng.permuted(np.broadcast_to(d[ix], (len(batch), len(ix))), axis=1) @ s[ix]
        record(name, null)

    null = np.zeros(draws, dtype=int)
    for row, sign in zip(g.itertuples(), s, strict=True):
        late = row.K1 + row.R1
        if sign and late:
            replace = rng.hypergeometric(20-row.R0, 20-row.K0, late, size=draws)
            null += sign * (2*replace-late)
    record("depletion", null)
    return result


def report(g):
    early, late = g.R0-g.K0, g.R1-g.K1
    both = (early != 0) & (late != 0)
    switch = (early > 0) | ((early == 0) & g.learned)
    policies = {name: int((g.K1 + late*g[name]).sum()) for name in auto.POLICIES}
    return dict(n=len(g), **g[CELLS].sum().to_dict(),
                active0=int((early != 0).sum()), active1=int((late != 0).sum()),
                overlap=int(both.sum()), agree=int((early*late > 0).sum()),
                disagree=int((early*late < 0).sum()), T=int(np.sign(early) @ late),
                cross=int(g.cross.sum()), **policies,
                follow=int((g.K1 + late*switch).sum()), best=max(policies.values()))


def main():
    started = perf_counter()
    accounts, check = recover()
    recovered = perf_counter()
    keep = accounts.loc[accounts.side == "K"]
    assert keep.groupby(["date", "product", "account", "first"]).size().eq(2).all()
    cells = aggregate(accounts)
    g = verify(cells, check, pd.read_csv(auto.ROOT/"auto_launches.csv"))
    g = g.join(cross_halves(accounts), on=KEY, validate="one_to_one")
    assert set(g.source) == set(auto.SOURCES)
    for source, block in g.groupby("source"):
        assert len(block) == block["product"].nunique() == 728
        assert (block.incumbent.sum(), block.expanded.sum()) == (361, 357)
        for date, group in block.groupby("date"):
            print(source, date, report(group))
        r = report(block)
        tests = controls(block)
        recurrence = r["T"] > 0 and all(tests[k+"_p"] <= .025 for k in ("date", "matched", "depletion"))
        print(source, "pooled", r, tests)
        print(source, "R1", r["overlap"] < 10, "R2", not recurrence, "R3", r["follow"] <= r["best"])
    OUT.mkdir(parents=True, exist_ok=True)
    cells.to_csv(OUT/"retail.csv", index=False)
    accounts.to_csv(OUT/"retail_accounts.csv", index=False)
    print("Verification, analysis and export seconds", perf_counter()-recovered,
          "total seconds", perf_counter()-started)


if __name__ == "__main__":
    main()
