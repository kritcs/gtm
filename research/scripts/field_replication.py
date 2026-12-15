"""Registration 35. MovieLens 100K, frozen before inspecting ratings.

Predict pooled late oracle gain > 0, signed transfer above date expectation,
early winner gain <= 0 over best fixed, and cross-person gain > 0 over
date-matched decisions but <= 0 over best fixed. Each reversed condition
fails (tolerance 1e-9). Primary ties keep. Advance temporal only with positive
oracle, signed excess, gain over both fixed and at least one joint gap.
Advance cross-person only on positive gain over both fixed and matched.
Stop on invalid data. See results/field_sprint.md.
"""
import csv
import hashlib
import json
from datetime import date
from functools import lru_cache
from zipfile import ZipFile

import numpy as np

if __package__:
    from . import field_movies as fm, field_split as fs
else:
    import field_movies as fm
    import field_split as fs

ARCHIVE = fm.ROOT / "data/field/ml-100k.zip"
SHA256 = "50d2a982c66986937beb9ffb3aa76efe955bf3d5c6b761f4e3a7cd717c6a3229"
ORIGINS = tuple(date(1997+i//12, 1+i%12, 1) for i in range(10, 15))
PANEL = "source date product K0 R0 K1 R1".split()
DETAIL = "source date product side account first".split()
TIES = {"K": 0., "fair": .5, "R": 1.}
EPS = 1e-9


def read_genres(lines, n=1682):
    genres = np.zeros(n+1, dtype=np.int32)
    seen = set()
    for line in lines:
        fields = line.rstrip(b"\r\n").split(b"|")
        if len(fields) != 24 or not fields[0].isdigit() or set(fields[5:]) - {b"0", b"1"}:
            raise ValueError("invalid movie row")
        mid = int(fields[0])
        if not 1 <= mid <= n or mid in seen:
            raise ValueError("invalid movie id")
        seen.add(mid)
        genres[mid] = sum(int(flag) << j for j, flag in enumerate(fields[5:]))
    if len(seen) != n:
        raise ValueError("missing movie")
    return genres


def read_events(lines, n=100000, users=943, movies=1682):
    rows = []
    for line in lines:
        fields = line.rstrip(b"\r\n").split(b"\t")
        if len(fields) != 4 or not all(v.isdigit() for v in fields):
            raise ValueError("invalid rating row")
        rows.append(tuple(map(int, fields)))
    if len(rows) != n:
        raise ValueError("invalid row count")
    data = np.asarray(rows, dtype=np.int64)
    u, m, stars, t = data.T
    if (not np.array_equal(np.unique(u), np.arange(1, users+1))
            or not np.array_equal(np.unique(m), np.arange(1, movies+1))
            or np.bincount(u)[1:].min() < 20 or stars.min() < 1 or stars.max() > 5
            or t.min() < fm.epoch(date(1997, 9, 19))
            or t.max() >= fm.epoch(date(1998, 4, 24))
            or t.min() > fm.epoch(ORIGINS[0]) - 28 * fm.DAY
            or t.max() < fm.epoch(ORIGINS[-1]) + 28 * fm.DAY):
        raise ValueError("invalid ratings, dimensions or coverage")
    # The original pairing stride 3953 is injective for these movie IDs.
    events = fm.first_pairs(data[:, [3, 0, 1]])
    if len(events) != n or np.any(np.diff(events[:, 0]) < 0):
        raise ValueError("duplicate pair or unordered first events")
    return events


def read_archive():
    if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() != SHA256:
        raise ValueError("archive checksum mismatch")
    with ZipFile(ARCHIVE) as z:
        with z.open("ml-100k/u.item") as f:
            genres = read_genres(f)
        with z.open("ml-100k/u.data") as f:
            return read_events(f), genres


def token(uid):
    return hashlib.sha256(f"ml-100k/user/{uid}".encode()).hexdigest()[:24]


def score(events, genres, origin):
    if np.any(np.diff(events[:, 0]) < 0):
        raise ValueError("unordered timeline")
    start = fm.epoch(origin)
    left, right = np.searchsorted(events[:, 0], [start, start + 28*fm.DAY])
    past = events[:left]
    lists = list(fm.choose(past, genres, start))
    prior = {(u, m) for _, u, m in past}
    recent = {u for t, u, _ in past if t >= start - 28*fm.DAY}
    hits = {(u, m): int((t-start)//fm.DAY) for t, u, m in events[left:right]}
    used = set()
    per_band = {lo: 0 for lo, _ in fm.BANDS}
    for band, mid, k, r in lists:
        per_band[band] += 1
        if (mid in used or per_band[band] > 100 or len(k) != 20 or len(r) != 20
                or len(set(k) | set(r)) != 40):
            raise ValueError("invalid selection")
        used.add(mid)
        key = ("ml100k", origin.isoformat(), int(mid))
        accounts, counts = [], [0]*4
        for side, people in enumerate((k, r)):
            for u in people:
                if u not in recent or (u, mid) in prior:
                    raise ValueError("ineligible account")
                day = hits.get((u, mid), -1)
                accounts.append((*key, "KR"[side], token(u), day))
                if day >= 0:
                    counts[2*(day//14)+side] += 1
        yield band, (*key, *counts), accounts


@lru_cache(None)
def heldout(k, r, tie):
    # On tied support counts the remaining R minus K difference is r minus k.
    q, gain, delta, oracle = fs.exact(k, r)
    mass = sum(px*py for x, px in fs.draw(20, 10, k)
               for y, py in fs.draw(20, 10, r) if x == y)
    shift = (tie-.5)*mass
    return q+shift, gain+shift*(r-k), delta, oracle


def summarize(rows):
    result = fm.summarize(rows)
    if not rows:
        return result
    dates = np.array([row[1] for row in rows])
    k0, r0, k1, r1 = np.array([row[3:] for row in rows]).T
    result["excess"] = result["transfer"] - result["shuffle_mean"]
    result["ties"] = {}
    for name, tie in TIES.items():
        action = (r0 > k0) + tie*(r0 == k0)
        late = float(action @ (r1-k1))
        q, gain, delta, oracle = np.array([
            heldout(int(k), int(r), tie) for k, r in zip(k0+k1, r0+r1)]).T
        matched = 0.
        singletons = 0
        for d in np.unique(dates):
            mask = dates == d
            size = mask.sum()
            if size == 1:
                singletons += 1
                continue
            matched += (q[mask].sum()-q[mask]) @ delta[mask] / (size-1)
        result["ties"][name] = dict(
            late_vs_K=late, late_vs_R=late-float((r1-k1).sum()),
            late_vs_best=late-max(0., float((r1-k1).sum())),
            held_vs_K=float(gain.sum()), held_vs_R=float((gain-delta).sum()),
            held_vs_best=float(gain.sum()-max(0., delta.sum())),
            held_vs_matched=None if singletons else float(gain.sum()-matched),
            held_oracle_gain=float(oracle.sum()-max(0., delta.sum())))
    return result


def decisions(s):
    primary = s["ties"]["K"]
    matched = primary["held_vs_matched"]
    if matched is None or primary["late_vs_best"] != s["follow_gain"]:
        raise ValueError("missing pooled donor or inconsistent late policy")
    return dict(P1=s["oracle_gain"] > 0, P2=s["excess"] > EPS,
                P3=s["follow_gain"] <= 0, P4=matched > EPS,
                P5=primary["held_vs_best"] <= EPS,
                temporal_advance=(s["oracle_gain"] > 0 and s["excess"] > EPS
                                  and s["follow_gain"] > 0 and s["both_differ"] > 0),
                held_advance=matched > EPS and primary["held_vs_best"] > EPS)


def main():
    events, genres = read_archive()
    if len({token(u) for u in np.unique(events[:, 1])}) != len(np.unique(events[:, 1])):
        raise ValueError("account token collision")
    records = [item for d in ORIGINS for item in score(events, genres, d)]
    if not records:
        raise ValueError("no markets")
    pooled = summarize([r for _, r, _ in records])
    report = dict(pooled=pooled, decisions=decisions(pooled),
                  bands={lo: summarize([r for b, r, _ in records if b == lo])
                         for lo, _ in fm.BANDS},
                  dates={str(d): summarize([r for _, r, _ in records if r[1] == str(d)])
                         for d in ORIGINS})
    output = json.dumps(report, indent=2, allow_nan=False)
    fm.OUT.mkdir(parents=True, exist_ok=True)
    with (fm.OUT / "ml100k.csv").open("w", newline="") as f, (
            fm.OUT / "ml100k_accounts.csv").open("w", newline="") as g:
        panel, accounts = csv.writer(f), csv.writer(g)
        panel.writerow(PANEL)
        accounts.writerow(DETAIL)
        for _, row, detail in records:
            panel.writerow(row)
            accounts.writerows(detail)
    print(output)


if __name__ == "__main__":
    main()
