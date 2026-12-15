"""Rolling equal-card development reanalysis. Frozen before scoring.

For each source independently, pooled March and May only. C1 predict card
hits <= prior-only leader hits. C2 predict card hits <= best pooled legacy
total. C3 predict no positive matched advantage at one-sided permutation
p <= .05 (fails only if both positive and p <= .05). C4 predict concealed
side identification >= .75 for tower, < .75 for nearby. Hold iff stated.
No model selection on scored origins. See results/field_sprint.md.
OMP_NUM_THREADS=2 .venv/bin/python scripts/field_cards.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler

import audience_packet as packet

OUT = Path("runs/field")
DATES = ("2020-02-01", "2020-03-15", "2020-05-01")
KEY = ["source", "date", "product"]
RULES = ["keep", "replace", "summed", "previous", "learned"]
REFERENCE = {"tower": "summed", "nearby": "previous"}
DRAWS = 9999


def display(row, names):
    def side(s):
        q, t, frac, last = row[s]
        return [float(f"{q:.1f}"), float(f"{t:.1f}"), float(f"{frac:.1%}"[:-1]),
                float(f"{-last:.1f}")]

    alt_a = bool(packet.token("side", row["product"])[-1] & 1)
    a, b = (side(s) for s in (packet.SIDES[::-1] if alt_a else packet.SIDES))
    categories = {k: names.get((k, row[k]), f"{k.title()} {row[k]}")
                  for k in ("type", "department")}
    return dict(product=row["product"], date=row["date"], buyers=row["buyers"],
                **categories, alt_a=alt_a, A=a, B=b)


def design(train, test):
    """Signed differences times context. Scale and vocabulary fitted on history."""
    def arrays(g):
        a, b = np.stack(g.A), np.stack(g.B)
        days = (pd.to_datetime(g.date) - pd.Timestamp(DATES[0])).dt.days
        return a-b, np.column_stack([days, g.buyers, (a+b)/2]), (
            g[["type", "department"]].to_dict("records"))

    d, x, c = arrays(train)
    scale = np.sqrt((d**2).mean(axis=0))
    scale[scale == 0] = 1
    z = StandardScaler().fit(x)
    vocab = DictVectorizer(sparse=False).fit(c)

    def encode(delta, context, cats):
        factors = np.column_stack([np.ones(len(delta)), z.transform(context).clip(-3, 3),
                                   vocab.transform(cats)])
        return ((delta/scale)[:, :, None]*factors[:, None, :]).reshape(len(delta), -1)

    return encode(d, x, c), encode(*arrays(test))


def choose(train, test):
    if (pd.Timestamp(train.date.max()) + pd.Timedelta(days=28) > pd.Timestamp(test.date.min())
            or set(train["product"]) & set(test["product"])
            or train.source.nunique() != 1 or set(train.source) != set(test.source)):
        raise ValueError("Require disjoint resolved history from same source")
    x, z = design(train, test)
    sign = np.where(train.alt_a, 1, -1)
    y = sign * (train.offer - train.old).to_numpy()
    margin = Ridge(alpha=len(x), fit_intercept=False).fit(x, y).predict(z)
    probe = LogisticRegression(fit_intercept=False, C=1/len(x), max_iter=1000)
    probe.fit(np.vstack([x, -x]), np.r_[sign, -sign])
    prob = probe.predict_proba(z)[:, 1]
    gains = train[RULES].mul(train.offer-train.old, axis=0).sum()
    leader = gains.idxmax()
    out = test[KEY + RULES + ["buyers", "type", "department", "alt_a"]].copy()
    out["margin_a"] = margin
    out["card"] = np.where(margin == 0, test.alt_a, (margin > 0) == test.alt_a)
    out["prob_alt_a"] = prob
    out["leader"] = leader
    out["rolling"] = test[leader]
    out["reference"] = test[REFERENCE[test.source.iloc[0]]]
    return out


def matched(g, rng, draws=DRAWS):
    """Exact expected hits for uniform permutations and forced wrong donors."""
    g = g.reset_index(drop=True)
    g["band"] = pd.cut(g.buyers, [4, 10, 20, 50])
    base = int(g.incumbent.sum())
    null = np.full(draws, base)
    mean = wrong = float(base)
    movable = mixed = informative = 0
    for _, group in g.groupby(["source", "date", "type", "band"], observed=True):
        d = (group.offer - group.old).to_numpy()
        picks = group.card.to_numpy(int)
        n, k = len(d), picks.sum()
        mean += d.sum()*k/n
        wrong += ((k-picks)@d)/(n-1) if n > 1 else picks@d
        movable += n if n > 1 else 0
        if 0 < k < n:
            mixed += n
            informative += int(np.count_nonzero(d))
            null += (rng.permuted(np.tile(picks, (draws, 1)), axis=1) @ d)
        else:
            null += picks@d
    actual = base + int(g.card @ (g.offer-g.old))
    return dict(movable=movable, mixed=mixed, informative=informative,
                matched_mean=mean, wrong_mean=wrong, matched_gain=actual-mean,
                p=(1+int((null >= actual).sum()))/(draws+1))


def summary(g, rng):
    d = g.offer-g.old
    base = int(g.incumbent.sum())
    hits = {p: base + int(g[p]@d) for p in RULES + ["reference", "rolling", "card"]}
    best = max(hits[p] for p in RULES)
    stats = matched(g, rng)
    correct = np.where(g.prob_alt_a == .5, .5, (g.prob_alt_a > .5) == g.alt_a)
    confident = (g.prob_alt_a >= .8) | (g.prob_alt_a <= .2)
    acc = float(correct.mean())
    return dict(n=len(g), **hits, hindsight=best, oracle=base+int(d.clip(lower=0).sum()),
                leader=",".join(g.leader.unique()), switches=int(g.card.sum()),
                delta_rolling=hits["card"]-hits["rolling"], delta_best=hits["card"]-best,
                delta_reference=hits["card"]-hits["reference"], **stats,
                side_accuracy=acc, confident_share=confident.mean(),
                confident_correct_share=(confident*correct).mean(), alt_a_share=g.alt_a.mean(),
                C1=hits["card"] <= hits["rolling"], C2=hits["card"] <= best,
                C3=not (stats["matched_gain"] > 1e-10 and stats["p"] <= .05),
                C4=(acc >= .75) == (g.source.iloc[0] == "tower"))


def load():
    names = packet.categories(packet.CATALOG)
    frames = []
    for s in REFERENCE:
        with (packet.ROOT/f"auto_{s}_cards.csv").open(newline="") as stream:
            cards = packet.read_features(stream)
        frames.append(pd.DataFrame([display(r, names) for r in cards]).assign(source=s))
    cards = pd.concat(frames, ignore_index=True)
    preds = pd.read_csv(packet.ROOT/"auto_predictions.csv", usecols=KEY+RULES)
    truth = pd.read_csv(packet.ROOT/"auto_launches.csv",
                        usecols=KEY+RULES+["old", "offer", "incumbent", "expanded"])
    for df in [preds, truth]:
        if df.isna().any().any() or not all(df[p].dtype == bool for p in RULES):
            raise ValueError("Malformed legacy export")
    frame = cards.merge(preds, on=KEY, how="outer", validate="1:1").merge(
        truth, on=KEY+RULES, how="outer", validate="1:1")
    if frame.isna().any().any() or set(frame.source) != set(REFERENCE):
        raise ValueError("Mismatched exports")
    for s, g in frame.groupby("source"):
        if (set(g.date) != set(DATES) or len(g) != 728 or not g["product"].is_unique or
                (g.incumbent.sum(), g.expanded.sum()) != (361, 357)):
            raise ValueError(f"Invalid roster for {s}")
    cols = ["date", "product", "buyers", "type", "department", "A", "incumbent", "old"]
    def aligned(s):
        g = frame[frame.source == s].copy()
        g["A"] = [b if flag else a for a, b, flag in zip(g.A, g.B, g.alt_a)]
        return g[cols].sort_values("product").reset_index(drop=True)
    pd.testing.assert_frame_equal(aligned("nearby"), aligned("tower"))
    return frame.sort_values(KEY)


def main():
    frame = load()
    forecasts, reports = [], []
    for s, g in frame.groupby("source"):
        blocks = []
        for date in DATES[1:]:
            today = g[g.date == date]
            pred = choose(g[g.date < date], today.drop(columns=["old", "offer", "incumbent", "expanded"]))
            forecasts.append(pred)
            blocks.append(pred.join(today[["old", "offer", "incumbent"]]))
        scored = pd.concat(blocks)
        for i, (date, block) in enumerate([*scored.groupby("date"), ("pooled", scored)]):
            rng = np.random.default_rng(20261215 + i + 10*(s == "tower"))
            reports.append(dict(source=s, date=date, **summary(block, rng)))
    OUT.mkdir(exist_ok=True, parents=True)
    pd.concat(forecasts).to_csv(OUT/"cards_predictions.csv", index=False)
    report = pd.DataFrame(reports)
    report.to_csv(OUT/"cards_summary.csv", index=False)
    print(report.to_string(index=False))


if __name__ == "__main__":
    main()
