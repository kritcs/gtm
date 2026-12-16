"""66. Expect four complete archive joins (A1), valid ballots (A2), time
separation (A3), >=500 complete early records and >=100 later respondents
per game (A4). All gates required as defined in results/early_trust.md.
No comparison of forecasts with results. Only anonymous counts leave memory.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path("runs/early")
INDEX = {
    "elo": ("20230427025725", "nfl_elo.csv",
            "8f6831ac223de245b612044601bc369a6b222a808cb55e737939504118525733"),
    "panel2018": ("20250222221501", "2018/raw_user_forecasts.csv",
                  "f4a6e2add22bf90316ce7a4b6c3e82e962aba5bddf852c18120f318a57a2903c"),
    "panel2019": ("20250104174209", "2019/raw_user_forecasts.csv",
                  "a5d78ab7015c24c6214c117a4bc6c810920768c95ecc20fd7e881f5f0de69b8c"),
    "panel2021": ("20250104165019", "2021/raw_user_forecasts.csv",
                  "62b38b9cd7c31a76e28bef0a94f2b00bfa393d4b633ccfea69a7cbf07cf94140"),
    "panel2022": ("20250126215317", "2022/raw_user_forecasts.csv",
                  "9e2ab23b4a157e8849614d972dd41d4af3761a72611068eb08beff1f57ebc573"),
}
YEARS = (2018, 2019, 2021, 2022)
KEY = ["team1", "team2"]


def source(name):
    t, part, sha = INDEX[name]
    file = ROOT / (name + ".csv")
    url = f"https://web.archive.org/web/{t}id_/https://projects.fivethirtyeight.com/nfl-api/{part}"
    if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Need {file} from {url} with SHA256 {sha}")
    return file


def read(year):
    schedule = pd.read_csv(source("elo"), keep_default_na=False, low_memory=False)
    schedule = schedule[(schedule.season == year) & (schedule.playoff == "")].copy()
    schedule["date"] = pd.to_datetime(schedule.date, format="%Y-%m-%d")
    schedule["week"] = (schedule.date - schedule.date.min()).dt.days // 7 + 1
    schedule = schedule.loc[schedule.week.between(1, 16)]
    for field in ("score1", "score2", "elo_prob1", "qbelo_prob1"):
        schedule[field] = pd.to_numeric(schedule[field], errors="raise")
        if not np.isfinite(schedule[field]).all():
            raise ValueError(field)
    schedule["y"] = (1 + np.sign(schedule.score1 - schedule.score2)) / 2
    panel = pd.read_csv(source(f"panel{year}"), dtype={"user_id": str}, keep_default_na=False)
    panel = panel[panel.week.between(1, 16)].copy()
    return schedule, panel


def gate(schedule, panel):
    s = schedule.sort_values(["date", *KEY]).reset_index(drop=True)
    s["fixture"] = s.index
    keys = ["week", *KEY]
    pair = panel[keys].drop_duplicates().merge(s[keys], how="outer", on=keys, indicator=True)
    if s.duplicated(keys).any() or not (pair._merge == "both").all():
        raise ValueError(f"A1 schedule mismatch {pair._merge.value_counts().to_dict()}")
    p = panel.merge(s[keys + ["fixture", "y"]], on=keys, validate="m:1")
    bad_labels = int((p.game_outcome != p.y).sum())
    bad_elo = int((~s[["elo_prob1", "qbelo_prob1"]].apply(lambda a: a.between(0, 1))).any(axis=1).sum())
    duplicates = int(p.duplicated(["fixture", "user_id"]).sum())
    bad_answers = int((~p.user_prob.between(0, 1) | p.user_id.str.strip().eq("")).sum())
    early = p[p.fixture < 20].groupby("user_id").fixture.nunique()
    roster = early[early == 20].index
    future = s.loc[s.week.between(6, 16)]
    later = p[(p.week >= 6) & p.user_id.isin(roster)]
    counts = later.groupby("fixture").user_id.nunique().reindex(future.fixture, fill_value=0)
    gap = int((future.date.min() - s.iloc[19].date).days)
    stats = dict(games=len(s), ballots=len(p), early_people=len(early), eligible=len(roster),
                 returning=later.user_id.nunique(), later_games=len(future), later_ballots=len(later),
                 min_active=int(counts.min()), support_end=str(s.iloc[19].date.date()),
                 first_test=str(future.date.min().date()), days=gap, duplicates=duplicates,
                 invalid=bad_answers, wrong_labels=bad_labels, bad_elo=bad_elo,
                 early_draws=int(s.iloc[:20].y.eq(.5).sum()), later_draws=int(future.y.eq(.5).sum()),
                 half=int(later.user_prob.eq(.5).sum()))
    stats["gates"] = [not (bad_labels or bad_elo), not (duplicates or bad_answers),
                      bool(s.iloc[19].week <= 4 and gap >= 8 and future.week.nunique() == 11),
                      len(roster) >= 500 and stats["min_active"] >= 100]
    return stats, s, p.loc[p.user_id.isin(roster), ["user_id", "fixture", "user_prob"]]


if __name__ == "__main__":
    for y in YEARS:
        try:
            print(y, json.dumps(gate(*read(y))[0]))
        except ValueError as e:
            print(y, "STOP", e)
