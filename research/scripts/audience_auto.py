"""Development reanalysis, before scoring. Separately for nearby and tower:
B1 predict ridge total hits <= better fixed. B2 predict strongest automatic
(including both fixed policies) <= better fixed. B3 predict positive expected
gain for 70% symmetric correctness above strongest automatic. Hold exactly
on those inequalities. No tuning. Abort on pair or 728/361/357 mismatch.
OMP_NUM_THREADS=2 .venv/bin/python scripts/audience_auto.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from audience_rule import card_features, development_pool, refit
from discovery_match import DATES, FEATURES, FOLDER, TRAIN, expanded, outcomes
from discovery_pairs import compare

ROOT = Path("runs/next")
SOURCES = ("nearby", "tower")
KEY = ["source", "date", "product"]
COUNTS = ["W", "L", "old", "offer", "discordant", "gain_possible"]
POLICIES = ["keep", "replace", "summed", "previous", "learned"]


def plans(x, models):
    """Build both decisions without labels. Arrays index x by position."""
    assert x.index.equals(pd.RangeIndex(len(x))) and "label" not in x
    a = x[FEATURES].to_numpy(dtype="float32")
    x["score"] = np.mean([m.predict_proba(a)[:, 1] for m in models], axis=0)
    del a
    rows, features, gaps = [], [], []
    for j, g in x.groupby("j"):
        score = g.score.to_numpy()
        assert g.u.is_unique and np.isfinite(score).all()
        rank = np.lexsort((g.u.to_numpy(), -score))
        ext = g.extension.to_numpy(bool)
        orig, added = rank[~ext[rank]], rank[ext[rank]]
        assert len(orig) >= 120 and len(added) >= 20
        base, old = orig[:100], orig[80:100]
        values = g[FEATURES + ["score"]].to_numpy(dtype=float)
        ix = g.index.to_numpy()
        for source, alt in zip(SOURCES, (orig[100:120], added[:20]), strict=True):
            rows.append((j, source, ix[base], ix[rank[:100]], ix[alt]))
            features.append(np.r_[values[old].mean(0), values[alt].mean(0)])
            gaps.append(score[alt].sum() - score[old].sum())
    return rows, np.array(features), np.array(gaps)


def counts(rows, y, date):
    records = []
    for j, source, base, full, alt in rows:
        old, offer = y[base[80:]], y[alt]
        w, l = compare(old, offer)
        assert w-l == int(offer.sum())-int(old.sum())
        records.append((source, date, j, w, l, old.sum(), offer.sum(), int(w+l>0),
                        int(w>0), y[base].sum(), y[full].sum()))
    return pd.DataFrame(records, columns=KEY + COUNTS + ["incumbent", "expanded"])


def verify(frame, saved):
    def indexed(df):
        if df.duplicated(KEY).any():
            raise ValueError("Duplicate source/date/product")
        return df.set_index(KEY)[COUNTS].sort_index()
    pd.testing.assert_frame_equal(indexed(frame), indexed(saved), check_dtype=False,
                                  check_exact=True)


def last_choice(frame):
    return (frame.offer - frame.old).groupby(frame.source).sum().gt(0).to_dict()


def fit_selectors(f, jan):
    selectors = {}
    for source in SOURCES:
        mask = jan.source.eq(source).to_numpy()
        d = (jan.offer - jan.old).to_numpy()[mask]
        selectors[source] = make_pipeline(StandardScaler(), Ridge(alpha=len(d))).fit(f[mask], d)
    return selectors


def train():
    dates = [*TRAIN, *DATES]
    for a, b in zip(dates, dates[1:]):
        assert pd.Timestamp(a) + pd.Timedelta(days=28) <= pd.Timestamp(b)
    batches, seen = [], set()
    for k, date in enumerate(TRAIN):
        x = expanded(date, k)
        assert not seen.intersection(x.j)
        seen.update(x.j)
        y = x.pop("label").to_numpy(bool)
        if k == 1:
            rows, f, _ = plans(x, refit(batches))
            jan = counts(rows, y, date)
            selectors = fit_selectors(f, jan)
        batches.append((x[FEATURES + ["extension", "depth"]].to_numpy(dtype="float32"), y))
        del x
    return refit(batches), selectors, last_choice(jan), seen


def freeze(date, rows, f, gaps, specs, selectors, previous):
    choices = pd.DataFrame([(s, date, j) for j, s, *_ in rows], columns=KEY)
    choices["score_gap"] = gaps
    choices["keep"] = False
    choices["replace"] = True
    choices["summed"] = gaps > 0
    cards = {}
    for source in SOURCES:
        mask = choices.source.eq(source).to_numpy()
        choices.loc[mask, "ridge_gain"] = selectors[source].predict(f[mask])
        cards[source] = card_features(date, [rows[i] for i in np.flatnonzero(mask)], f[mask], specs)
    assert np.isfinite(choices.ridge_gain).all()
    choices["previous"] = [previous[s] for s in choices.source]
    choices["learned"] = choices.ridge_gain > 0
    return choices, cards


def summary(g):
    """Total top-100 hits. Uniform permutation expectation conditional on date."""
    d = g.offer - g.old
    base = int(g.incumbent.sum())
    result = dict(n=len(g), G=int(d.clip(lower=0).sum()), H=int(-d.clip(upper=0).sum()))
    for p in POLICIES:
        result[p] = base + int((g[p]*d).sum())
        result[p+"_switches"] = int(g[p].sum())
        result[p+"_random"] = base + float((g[p].groupby(g.date).transform("mean")*d).sum())
    best = max(result[p] for p in POLICIES)
    fixed = max(result["keep"], result["replace"])
    result.update(best=best, fixed=fixed, leaders=",".join(p for p in POLICIES if result[p]==best),
                  oracle=base+result["G"], B1=result["learned"]<=fixed, B2=best<=fixed)
    for sensitivity in (50, 60, 70, 80, 100):
        for specificity in (50, 60, 70, 80, 100):
            result[f"net_{sensitivity}_{specificity}"] = (
                100*(base-best) + sensitivity*result["G"] - (100-specificity)*result["H"]
            ) / 100
    result["B3"] = result["net_70_70"] > 0
    return result


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    models, selectors, previous, seen = train()
    frames, predictions = [], []
    exports = {s: [] for s in SOURCES}
    for k, date in enumerate(DATES, 2):
        db, r, x, specs = development_pool(date, k)
        try:
            assert not seen.intersection(r.j)
            seen.update(r.j)
            rows, f, gaps = plans(x, models)
            choices, cards = freeze(date, rows, f, gaps, specs, selectors, previous)
            predictions.append(choices)
            pd.concat(predictions).to_csv(ROOT/"auto_predictions.csv", index=False)
            for s in SOURCES:
                exports[s].append(cards[s])
                pd.concat(exports[s]).to_csv(ROOT/f"auto_{s}_cards.csv", index=False)
            truth = outcomes(db, r)
        finally:
            db.close()
        y = pd.MultiIndex.from_frame(x[["j", "u"]]).isin(pd.MultiIndex.from_frame(truth[["j", "u"]]))
        del x, db, truth
        frame = counts(rows, y, date)
        previous = last_choice(frame)
        frames.append(frame.merge(choices, on=KEY, validate="one_to_one"))
    df = pd.concat(frames, ignore_index=True)
    verify(df, pd.read_csv(FOLDER/"pairs.csv"))
    reports = []
    for s in SOURCES:
        g = df[df.source == s]
        assert len(g) == 728 and g["product"].is_unique
        assert (g.incumbent.sum(), g.expanded.sum()) == (361, 357)
        for date, block in [*g.groupby("date"), ("pooled", g)]:
            reports.append(dict(source=s, date=date, **summary(block)))
    df.to_csv(ROOT/"auto_launches.csv", index=False)
    report = pd.DataFrame(reports)
    report.to_csv(ROOT/"auto_summary.csv", index=False)
    print(report[["source", "date", "n", *POLICIES, "best", "leaders", "net_70_70",
                  "B1", "B2", "B3"]].to_string(index=False))


if __name__ == "__main__":
    main()
