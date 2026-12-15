"""Independent replay of registration 40 and optional downstream incidence.

Prediction: eligible pair, person and film counts agree exactly at each origin.
After separate outcome registration (--labels only), expect exact agreement on
incidences and the sorted row digest too. Stop on any discrepancy. Never use
--labels for the registration 40 screen. No fitting or row exports.
"""
import argparse
import csv
import hashlib
import io
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo


ARCHIVE = Path("data/field/ml_belief_2024.zip")
PIN = "14fe5dcc8b13e80142e55620de2018545bc14e6c12e862c2a82c2ba87d299cf0"
BELIEFS = "belief_data.csv"
RATINGS = "user_rating_history.csv"
HEADERS = {
    BELIEFS: ("userId,movieId,isSeen,watchDate,userElicitRating,userPredictRating,"
              "userCertainty,tstamp,movie_idx,source,systemPredictRating"),
    RATINGS: "userId,movieId,rating,tstamp",
}
CENTRAL = ZoneInfo("America/Chicago")
DAY = timedelta(days=1)
ORIGINS = tuple(datetime(2023 + m // 12, m % 12 + 1, 1) for m in range(3, 16))
STARS = {Decimal(k) / 2 for k in range(1, 11)}
CERTAINTIES = set(range(1, 6))


def valid(value, allowed):
    try:
        number = Decimal(value)
    except InvalidOperation:
        return False
    return number.is_finite() and number in allowed


def stamp(value):
    dt = datetime.fromisoformat(value)
    if str(dt) != value or dt.tzinfo is not None:
        raise ValueError("Expected naive timestamp at second precision")
    return dt


def rating_time(value):
    """UTC as naive time, standard side of fold and first valid time after gap."""
    wall = stamp(value)
    early = wall.replace(tzinfo=CENTRAL)
    late = early.replace(fold=1)
    if late.utcoffset() > early.utcoffset():
        # Chicago spring transition skips the entire 02 hour.
        late = late.replace(hour=3, minute=0, second=0)
    return late.astimezone(timezone.utc).replace(tzinfo=None)


def rows(archive, name):
    member, = [m for m in archive.infolist() if Path(m.filename).name == name]
    with archive.open(member) as raw, io.TextIOWrapper(raw, encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = HEADERS[name].split(",")
        if next(reader) != header:
            raise ValueError(f"Unexpected header in {name}")
        for row in reader:
            if len(row) != len(header) or not row[0] or not row[1]:
                raise ValueError(f"Invalid record in {name} at line {reader.line_num}")
            yield row


def roster(archive):
    first = {}
    tied = set()
    for user, film, seen, _, _, stars, certainty, time, *_ in rows(archive, BELIEFS):
        if seen not in {"0", "1", "-1"}:
            raise ValueError("Unexpected isSeen code")
        if seen != "0" or not valid(stars, STARS) or not valid(certainty, CERTAINTIES):
            continue
        key = user, film
        when = stamp(time)
        if key not in first or when < first[key]:
            first[key] = when
            tied.discard(key)
        elif when == first[key]:
            tied.add(key)

    eligible = {}
    for key, when in first.items():
        origin = (when.replace(day=1, hour=0, minute=0, second=0) + 31 * DAY).replace(day=1)
        if origin in ORIGINS and key not in tied and when <= origin - DAY:
            eligible[key] = origin
    # A separate pass handles unordered input without indexing all seen films.
    for user, film, seen, _, _, _, _, time, *_ in rows(archive, BELIEFS):
        key = user, film
        if seen == "1" and key in eligible and stamp(time) <= eligible[key]:
            del eligible[key]
    return eligible


def verify(archive, labels=False):
    eligible = roster(archive)
    hits = set()
    for user, film, rating, time in rows(archive, RATINGS):
        key = user, film
        if key not in eligible or not valid(rating, STARS):
            continue
        origin = eligible[key]
        when = rating_time(time)
        if when <= origin:
            del eligible[key]
        elif labels and when <= origin + 28 * DAY:
            hits.add(key)

    grouped = {origin.date().isoformat(): [] for origin in ORIGINS}
    for key, origin in eligible.items():
        grouped[origin.date().isoformat()].append(key)
    counts = {}
    records = []
    for date, keys in grouped.items():
        counts[date] = dict(n=len(keys), users=len({u for u, _ in keys}),
                            films=len({f for _, f in keys}))
        if labels:
            counts[date]["hits"] = sum(key in hits for key in keys)
            records.extend((date, u, f, int((u, f) in hits)) for u, f in keys)
    result = {"origins": counts}
    if labels:
        payload = json.dumps(sorted(records), separators=(",", ":"), ensure_ascii=True)
        result["sha256"] = hashlib.sha256(payload.encode("utf8")).hexdigest()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--labels", action="store_true", help="requires separate outcome registration")
    args = parser.parse_args()
    with ARCHIVE.open("rb") as source:
        digest = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
        if digest.hexdigest() != PIN:
            raise ValueError("Original archive digest mismatch")
        with ZipFile(source) as archive:
            print(json.dumps(verify(archive, args.labels), indent=2))
