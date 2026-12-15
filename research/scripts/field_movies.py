"""MovieLens 1M preregistration, 15 Dec 2026. Run only after registration.

Predict positive hindsight opportunity in days 14–27 but no positive pooled
gain over the better fixed list from following the days 0–13 winner (ties K).
Predict signed transfer at most its same-date shuffle expectation.
Each prediction fails if its inequality reverses or reaches an excluded tie.
Stop on invalid input, incomplete horizon, or no usable markets. No retuning.
This is descriptive evidence on first recorded ratings in a selected cohort.
See results/field_sprint.md for design, limitations and reporting rules.
"""

import csv
import hashlib
from datetime import date
from pathlib import Path
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "data/field/ml-1m.zip"
SHA256 = "a6898adb50b9ca05aa231689da44c217cb524e7ebd39d264c56e2832f2c54e20"
OUT = ROOT / "runs/field"
DAY = 86400
ORIGINS = tuple(date(2000 + i // 12, 1 + i % 12, 1) for i in range(6, 30))
BANDS = ((5, 50), (51, 500), (501, 6040))
SIZE = 20


def epoch(d):
    return (d - date(1970, 1, 1)).days * DAY


def first_pairs(events):
    """Columns are seconds, account, movie. Keep earliest per pair."""
    t, u, m = events.T
    pairs = u.astype(np.int64) * 3953 + m
    order = np.argsort(t, kind="stable")
    keep = np.unique(pairs[order], return_index=True)[1]
    return events[order[np.sort(keep)]]


def read_archive():
    if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected archive checksum")
    genres = np.zeros(3953, dtype=np.int32)
    bits = {}
    with ZipFile(ARCHIVE) as archive:
        with archive.open("ml-1m/movies.dat") as movies:
            for line in movies:
                movie, _, tags = line.strip().split(b"::")
                mid = int(movie)
                for tag in tags.split(b"|"):
                    genres[mid] |= bits.setdefault(tag, 1 << len(bits))
        with archive.open("ml-1m/ratings.dat") as ratings:
            rows = np.loadtxt((line.replace(b"::", b" ") for line in ratings),
                              dtype=np.int64)
    if rows.shape != (1000209, 4):
        raise ValueError("Unexpected rating dimensions")
    u, m, stars, t = rows.T
    if (u.min() < 1 or u.max() > 6040 or m.min() < 1 or m.max() > 3952
            or stars.min() < 1 or stars.max() > 5 or t.min() < 0
            or not genres[m].all() or t.max() < epoch(ORIGINS[-1]) + 28 * DAY):
        raise ValueError("Invalid ratings, metadata or horizon")
    return first_pairs(rows[:, [3, 0, 1]]), genres


def token(kind, value):
    return hashlib.sha256(f"ml-1m/{kind}/{value}".encode()).hexdigest()[:24]


def choose(past, genres, start):
    """Only earlier first pairs are available to the list builder."""
    t, u, m = past.T
    if np.any(t >= start):
        raise ValueError("post-cutoff input to choice")
    recent = t >= start - 28 * DAY
    ru, rm = u[recent], m[recent]
    activity = np.bincount(ru)
    active = np.flatnonzero(activity)
    if len(active) < 2 * SIZE:
        return
    seen = np.zeros((len(genres), len(activity)), dtype=bool)
    relevant = u < len(activity)
    seen[m[relevant], u[relevant]] = True
    total = np.bincount(m, minlength=len(genres))
    now = np.bincount(rm, minlength=len(genres))
    # Stable token order breaks ties without favoring sequential user IDs.
    active = np.array(sorted(active, key=lambda i: token("user", i)))
    busy = active[np.argsort(-activity[active], kind="stable")]
    recent_tags = genres[rm]
    ranked = {}
    for lo, hi in BANDS:
        movies = np.flatnonzero((total >= lo) & (total <= hi) & (now > 0))
        movies = sorted(movies, key=lambda i: (-now[i], token("movie", i)))
        for mid in movies[:100]:
            eligible = busy[~seen[mid, busy]]
            if len(eligible) < 2 * SIZE:
                continue
            k = eligible[:SIZE]
            tags = genres[mid]
            if tags not in ranked:
                overlap = np.bincount(ru[(recent_tags & tags) != 0],
                                      minlength=len(activity))
                ranked[tags] = busy[np.argsort(-overlap[busy], kind="stable")]
            order = ranked[tags]
            excluded = seen[mid].copy()
            excluded[k] = True
            r = order[~excluded[order]][:SIZE]
            if len(set(k) | set(r)) != 2 * SIZE:
                raise ValueError("invalid lists")
            yield lo, mid, k, r


def score(events, genres, origin):
    """Freeze both lists before matching future events at each origin."""
    start = epoch(origin)
    left, right = np.searchsorted(events[:, 0], [start, start + 28 * DAY])
    lists = list(choose(events[:left], genres, start))
    hits = {(u, m): int((t - start) // DAY) for t, u, m in events[left:right]}
    for band, movie, k, r in lists:
        key = ("movies", origin.isoformat(), int(movie))
        counts = [0] * 4
        accounts = []
        for side, users in enumerate((k, r)):
            for user in users:
                day = hits.get((user, movie), -1)
                accounts.append((*key, "KR"[side], token("user", user), day))
                if day >= 0:
                    counts[2 * (day // 14) + side] += 1
        yield band, (*key, *counts), accounts


def summarize(rows):
    dates = np.array([row[1] for row in rows])
    counts = [row[3:] for row in rows]
    k0, r0, k1, r1 = np.asarray(counts, dtype=int).reshape(-1, 4).T
    sign = np.sign(r0 - k0)
    diff = r1 - k1
    # Exact expectation over permutations of later gaps within each date.
    expected = 0.0
    for d in np.unique(dates):
        block = dates == d
        expected += sign[block].sum() * diff[block].mean()
    best = max(k1.sum(), r1.sum())
    oracle = np.maximum(k1, r1).sum()
    follow = np.where(r0 > k0, r1, k1).sum()
    return dict(markets=len(rows), K0=int(k0.sum()), R0=int(r0.sum()),
                K1=int(k1.sum()), R1=int(r1.sum()), oracle_gain=int(oracle - best),
                follow_gain=int(follow - best), follow_vs_K=int(follow - k1.sum()),
                follow_vs_R=int(follow - r1.sum()), transfer=int(sign @ diff),
                shuffle_mean=float(expected),
                both_differ=int(((k0 != r0) & (k1 != r1)).sum()))


def main():
    events, genres = read_archive()
    OUT.mkdir(parents=True, exist_ok=True)
    groups = {lo: [] for lo, _ in BANDS}
    with (OUT / "movies.csv").open("w", newline="") as f, (
            OUT / "movies_accounts.csv").open("w", newline="") as g:
        panel, accounts = csv.writer(f), csv.writer(g)
        panel.writerow(["source", "date", "product", "K0", "R0", "K1", "R1"])
        accounts.writerow(["source", "date", "product", "side", "account", "first"])
        for origin in ORIGINS:
            n = 0
            for band, row, detail in score(events, genres, origin):
                panel.writerow(row)
                accounts.writerows(detail)
                groups[band].append(row)
                n += 1
            print(origin, n)
    pooled = [row for values in groups.values() for row in values]
    for lo, hi in BANDS:
        print(f"{lo}-{hi}", summarize(groups[lo]))
    print("pooled", summarize(pooled))
    if not pooled:
        raise ValueError("No usable markets")


if __name__ == "__main__":
    main()
