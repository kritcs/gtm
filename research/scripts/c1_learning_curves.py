"""C1 learning curves on the three RelBench link tasks (round 5, Amendment 5).

Pre-registered in results/round5_preregistration.md, Amendment 5. K1 is expected
not to trigger: strict-novel MAP@12 x100 stays below 1.0 and roughly flat while
repeat MAP improves with more training users. On a given task, the gap closes
if mean strict-novel MAP is monotone from 10% to 30% to 100%, rises by at least
0.2, and reaches at least 1.5 times its 10% value. K1 triggers on at least two
of the three tasks. The runner reports measurements for Claude to score.
"""

from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.ensemble import HistGradientBoostingClassifier

import audit_relbench as audit
from audit_relbench_ext import TASKS as EXT_TASKS

TASKS = {
    "rel-hm": "rel-hm/user-item-purchase",
    "rel-avito": "rel-avito/user-ad-visit",
    "rel-stack": "rel-stack/post-post-related",
}
CONFIG = {**audit.TASKS, **EXT_TASKS}
SLICES = ("overall", "repeat", "cf_nbr", "strict_novel", "cold_user", "category_novel")
K = 12
DAY = pd.Timedelta(days=1).value
PADDING = -1
POOL_SEED = 20261205
DEFAULT_TRAIN_CAP = {"rel-hm": 20_000, "rel-avito": 200_000, "rel-stack": 200_000}
N_FEATURES = 7


@dataclass
class UserCandidates:
    items: np.ndarray
    features: np.ndarray
    repeats: np.ndarray
    co_items: np.ndarray
    activity: int
    repeat_pop: np.ndarray

    def slice_targets(self, targets, categories):
        """Apply the audit's repeat / cf-nbr / novel / cold-user definitions."""
        repeat = np.isin(targets, self.repeats)
        cf_nbr = ~repeat & np.isin(targets, self.co_items)
        rows = {
            "overall": targets,
            "repeat": targets[repeat],
            "cf_nbr": targets[cf_nbr],
            "strict_novel": targets[~repeat & ~cf_nbr],
            "cold_user": targets[:0] if self.activity else targets,
        }
        if categories is not None:
            seen = {categories[item] for item in self.repeats if item in categories}
            rows["category_novel"] = np.asarray(
                [item for item in targets if item in categories and categories[item] not in seen],
                dtype=targets.dtype,
            )
        return rows


class History:
    def __init__(self, table):
        # The three audit parquets are chronological. Retain source order even for
        # an unsorted input, since it affects the audit's tie handling.
        self.times = table["t"].to_numpy(dtype="datetime64[ns]").view(np.int64)
        self.users = table["u"].fillna(PADDING).to_numpy(dtype=np.int32)
        self.items = table["i"].fillna(PADDING).to_numpy(dtype=np.int32)
        self.source_order = None
        if not table["t"].is_monotonic_increasing:
            self.source_order = np.argsort(self.times, kind="stable")
            self.times = self.times[self.source_order]
            self.users = self.users[self.source_order]
            self.items = self.items[self.source_order]
        self.n_items = int(self.items.max(initial=PADDING)) + 1

        # First observed time is used only for candidates with history at the cutoff.
        self.first = np.full(self.n_items + 1, np.iinfo(np.int64).max, dtype=np.int64)
        np.minimum.at(self.first, self.items, self.times)

        known_user = np.flatnonzero(self.users >= 0)
        by_user = known_user[np.argsort(self.users[known_user], kind="stable")]
        self.user_items = self.items[by_user]
        self.user_times = self.times[by_user]
        self.user_offsets = np.r_[0, np.bincount(self.users[by_user]).cumsum()]

    def past(self, user, cutoff):
        if user < 0 or user + 1 >= len(self.user_offsets):
            return self.items[:0], self.times[:0]
        start, stop = self.user_offsets[user:user + 2]
        stop = start + np.searchsorted(self.user_times[start:stop], cutoff, side="right")
        return self.user_items[start:stop], self.user_times[start:stop]

    def in_source_order(self, start, stop):
        users, items = self.users[start:stop], self.items[start:stop]
        if self.source_order is not None:
            order = np.argsort(self.source_order[start:stop])
            users, items = users[order], items[order]
        return users, items


def co_item_neighbors(users, items, n_items):
    """Build the audit's top-20 lists using the same factorization and sparse product."""
    pairs = pd.DataFrame({"u": users, "i": items})
    pairs = pairs[pairs["u"] >= 0].drop_duplicates()
    degree = pairs.groupby("u").size()
    pairs = pairs[pairs["u"].map(degree) <= 200]
    user_idx, user_ids = pd.factorize(pairs["u"])
    item_idx, item_ids = pd.factorize(pairs["i"])
    shape = len(user_ids), len(item_ids)
    interactions = sp.csr_matrix((np.ones(len(pairs), dtype=np.int32), (user_idx, item_idx)), shape=shape)
    transpose = interactions.T.tocsr()
    row_for_item = np.full(n_items + 1, PADDING, dtype=np.int32)
    row_for_item[item_ids] = np.arange(shape[1], dtype=np.int32)
    neighbors = np.full((shape[1], audit.TOPN_CF), PADDING, dtype=np.int32)
    scores = np.zeros_like(neighbors)

    # Compute item rows in blocks to avoid materializing the full item-by-item graph.
    for start in range(0, shape[1], 2048):
        block = (transpose[start:start + 2048] @ interactions).tocsr()
        # The audit's CSC product converts to CSR with sorted column indices.
        # Match that order before ranking so ties at the top-20 boundary agree.
        block.sort_indices()
        for local_row, (lo, hi) in enumerate(zip(block.indptr[:-1], block.indptr[1:])):
            row = start + local_row
            indices = block.indices[lo:hi]
            off_diag = indices != row
            counts = block.data[lo:hi][off_diag]
            if counts.size:
                top = np.argsort(-counts)[:audit.TOPN_CF]
                neighbors[row, :len(top)] = item_ids[indices[off_diag][top]]
                scores[row, :len(top)] = counts[top]
    return row_for_item, neighbors, scores


class Snapshot:
    def __init__(self, history, cutoff, cfg):
        self.history = history
        self.cutoff = pd.Timestamp(cutoff).value
        stop = np.searchsorted(history.times, self.cutoff, side="right")
        recent = np.searchsorted(history.times, self.cutoff - cfg["recent_days"] * DAY, side="right")
        week = np.searchsorted(history.times, self.cutoff - 7 * DAY, side="right")
        cf = np.searchsorted(history.times, self.cutoff - cfg["cf_days"] * DAY, side="right")

        self.global_counts = self.count_items(history.items[:stop])
        self.week_counts = self.count_items(history.items[week:stop])
        _, recent_items = history.in_source_order(recent, stop)
        self.recent = audit.top_items(pd.Series(recent_items[recent_items >= 0]), 100)
        self.row_for_item, self.neighbors, self.co_counts = co_item_neighbors(
            *history.in_source_order(cf, stop), history.n_items
        )

    def count_items(self, items):
        return np.bincount(items[items >= 0], minlength=self.history.n_items)

    def for_user(self, user, *, reference=False):
        items, times = self.history.past(user, self.cutoff)
        repeats, latest, counts = np.unique(items[::-1], return_index=True, return_counts=True)
        valid = repeats >= 0
        repeats, counts, last_times = repeats[valid], counts[valid], times[::-1][latest[valid]]

        rows = self.row_for_item[repeats]
        rows = rows[rows >= 0]
        co_items = self.neighbors[rows].ravel()
        co_counts = self.co_counts[rows].ravel()
        valid = co_items >= 0
        co_items, co_counts = co_items[valid], co_counts[valid]
        candidates = np.unique(np.concatenate((repeats, co_items, self.recent)))
        positions = np.searchsorted(candidates, repeats)

        features = np.zeros((len(candidates), N_FEATURES), dtype=np.float32)
        features[positions, 0] = counts
        features[:, 1] = np.nan
        features[positions, 1] = (self.cutoff - last_times) / DAY
        np.maximum.at(features[:, 2], np.searchsorted(candidates, co_items), co_counts)
        features[:, 3] = self.global_counts[candidates]
        features[:, 4] = self.week_counts[candidates]
        features[:, 5] = len(items)
        features[:, 6] = (self.cutoff - self.history.first[candidates]) / DAY

        repeat_pop = None
        if reference:
            # Audit order: last interaction descending, count descending, then item ID.
            ranked_repeats = repeats[np.lexsort((repeats, -counts, -last_times))]
            popular = self.recent[~np.isin(self.recent, repeats)]
            repeat_pop = pad_top(np.concatenate((ranked_repeats[:K], popular[:K])))
        return UserCandidates(candidates, features, repeats, co_items, len(items), repeat_pop)


def pad_top(items):
    prediction = np.full(K, PADDING, dtype=np.int64)
    items = items[:K]
    prediction[:len(items)] = items
    return prediction


def read_split(cfg, split):
    path = (audit.DATA / cfg["test"]).with_name(f"{split}.parquet")
    table = pd.read_parquet(path, columns=["timestamp", cfg["tu"], cfg["ti"]])
    table.columns = ["timestamp", "user", "targets"]
    # Match the audit's test selection and remove rows without positives.
    if split == "test":
        table = table[table["timestamp"] == table["timestamp"].max()]
    table = table[table["targets"].map(lambda items: items is not None and len(items) > 0)]
    return table.reset_index(drop=True)


def read_history(cfg):
    columns = [cfg["u"], cfg["i"], cfg["t"]]
    table = pd.read_parquet(audit.DATA / cfg["hist"], columns=columns)[columns]
    table.columns = ["u", "i", "t"]
    return History(table)


def read_categories(task):
    if task != "rel-hm":
        return None
    article = pd.read_parquet(
        audit.DATA / "rel-hm/db/article.parquet", columns=["article_id", "product_type_no"]
    )
    return article.dropna().set_index("article_id")["product_type_no"].to_dict()


def supervised_candidates(history, table, cfg, split):
    features, labels, users = [], [], []
    cutoffs = table.groupby("timestamp", sort=True)
    for index, (cutoff, rows) in enumerate(cutoffs, start=1):
        snapshot = Snapshot(history, cutoff, cfg)
        for row in rows.itertuples(index=False):
            candidates = snapshot.for_user(row.user)
            features.append(candidates.features)
            labels.append(np.isin(candidates.items, row.targets))
            users.append(np.full(len(candidates.items), row.user, dtype=np.int32))
        if index % 10 == 0 or index == len(cutoffs):
            print(f"{split}: prepared {index}/{len(cutoffs)} cutoffs", flush=True)
        del snapshot
    return np.concatenate(features), np.concatenate(labels), np.concatenate(users)


@dataclass
class Evaluation:
    features: np.ndarray
    items: np.ndarray
    offsets: np.ndarray
    reference: np.ndarray
    slices: dict

    def rank(self, model):
        if len(self.features):
            scores = model.predict_proba(self.features)[:, 1]
        else:
            scores = np.empty(0)
        return np.stack([
            pad_top(self.items[lo:hi][np.argsort(-scores[lo:hi], kind="stable")])
            for lo, hi in zip(self.offsets[:-1], self.offsets[1:])
        ])


def prepare_evaluation(history, table, cfg, categories):
    snapshot = Snapshot(history, table["timestamp"].max(), cfg)
    features, items, repeats, lengths = [], [], [], []
    slices = {name: dict(rows=[], targets=[], hits=0) for name in SLICES}
    for index, row in enumerate(table.itertuples(index=False)):
        candidates = snapshot.for_user(row.user, reference=True)
        targets = np.asarray(row.targets, dtype=np.int64)
        features.append(candidates.features)
        items.append(candidates.items)
        lengths.append(len(candidates.items))
        repeats.append(candidates.repeat_pop)
        for name, positives in candidates.slice_targets(targets, categories).items():
            if len(positives):
                slices[name]["rows"].append(index)
                slices[name]["targets"].append(positives)
                slices[name]["hits"] += int(np.isin(positives, candidates.items).sum())
    return Evaluation(np.concatenate(features), np.concatenate(items), np.r_[0, np.cumsum(lengths)],
                      np.stack(repeats), slices)


def score(predictions, evaluation, task, fraction, seed, model, categories):
    assert audit.K == K
    rows = []
    for name, data in evaluation.slices.items():
        applicable = name != "category_novel" or categories is not None
        n_users = len(data["rows"])
        n_positives = sum(map(len, data["targets"]))
        rows.append(dict(
            task=task, fraction=fraction, seed=seed, model=model, slice=name,
            map_at_12_x100=audit.relbench_map(predictions[data["rows"]], data["targets"]) if n_users else None,
            users=n_users if applicable else None,
            positives=n_positives if applicable else None,
            candidate_hits=data["hits"] if applicable else None,
            candidate_recall=data["hits"] / n_positives if n_positives else None,
        ))
    return rows


def sample_users(users, cap, seed):
    if len(users) <= cap:
        return users
    return np.random.default_rng(seed).choice(users, size=cap, replace=False)


def run(task, fractions, seeds, max_eval_users):
    started = time.perf_counter()
    name = TASKS[task]
    cfg = CONFIG[name]
    history = read_history(cfg)
    train, val, test = (read_split(cfg, split) for split in ("train", "val", "test"))
    train_users = np.sort(train["user"].unique())
    test_users = np.sort(test["user"].unique())
    train_pool = sample_users(train_users, DEFAULT_TRAIN_CAP[task], POOL_SEED)
    evaluation_users = sample_users(test_users, max_eval_users, POOL_SEED)
    train = train[train["user"].isin(train_pool)]
    test = test[test["user"].isin(evaluation_users)]
    val_user_count = val["user"].nunique()
    assert train["timestamp"].max() < val["timestamp"].min()
    assert val["timestamp"].max() < test["timestamp"].min()
    categories = read_categories(task)

    test_data = prepare_evaluation(history, test, cfg, categories)
    print(f"{name}: {len(train_pool):,}/{len(train_users):,} training users, "
          f"{val_user_count:,} validation users, {len(evaluation_users):,}/{len(test_users):,} test users",
          flush=True)
    val_x, val_y, val_candidate_users = supervised_candidates(history, val, cfg, "val")
    del val_candidate_users
    train_x, train_y, candidate_users = supervised_candidates(history, train, cfg, "train")
    print(f"candidate rows: {len(train_y):,} train, {len(val_y):,} val, {len(test_data.items):,} test", flush=True)
    del history, train, val, test

    rows, runs = [], []
    for fraction in fractions:
        for seed in range(1 if fraction == 1.0 else seeds):
            fit_started = time.perf_counter()
            if fraction == 1.0:
                x, y = train_x, train_y
                n_users = len(train_pool)
            else:
                fit_users = sample_users(train_pool, max(1, round(len(train_pool) * fraction)), seed)
                selected = np.isin(candidate_users, fit_users)
                x, y = train_x[selected], train_y[selected]
                n_users = len(fit_users)
            learner = HistGradientBoostingClassifier(max_iter=200, early_stopping=True, random_state=seed)
            learner.fit(x, y, X_val=val_x, y_val=val_y)
            pred = test_data.rank(learner)
            rows.extend(score(pred, test_data, name, fraction, seed, "hgb", categories))
            rows.extend(score(test_data.reference, test_data, name, fraction, seed,
                              "repeat_then_recent_pop", categories))
            seconds = time.perf_counter() - fit_started
            runs.append(dict(fraction=fraction, seed=seed, users=n_users, candidate_rows=len(y),
                             iterations=int(learner.n_iter_), seconds=round(seconds, 2)))
            print(f"{fraction:.0%} seed {seed}: {n_users:,} users, {learner.n_iter_} iterations, {seconds:.1f}s",
                  flush=True)
            del x, y, learner

    memory = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return dict(
        task=name,
        training_users_available=len(train_users), training_users_in_pool=len(train_pool),
        validation_users=int(val_user_count), test_users_available=len(test_users), test_users=len(evaluation_users),
        max_train_users=DEFAULT_TRAIN_CAP[task], max_eval_users=max_eval_users,
        seconds=round(time.perf_counter() - started, 2),
        peak_rss_bytes=memory if sys.platform == "darwin" else memory * 1024,
        runs=runs, rows=rows,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=TASKS, required=True)
    parser.add_argument("--fractions", nargs="+", type=float, default=[0.1, 0.3, 1.0])
    parser.add_argument("--seeds", type=int, default=3)
    parser.add_argument("--max-eval-users", type=int, default=20_000)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if (args.seeds < 1 or args.max_eval_users < 1 or len(set(args.fractions)) != len(args.fractions)
            or any(not 0 < f <= 1 for f in args.fractions)):
        parser.error("seeds and max-eval-users must be positive and fractions must be distinct in (0, 1]")
    out = args.out.with_suffix(".json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(run(args.task, args.fractions, args.seeds, args.max_eval_users), indent=2) + "\n")
    print(f"Wrote {out}", flush=True)


if __name__ == "__main__":
    main()
