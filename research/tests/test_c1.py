import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from c1_learning_curves import History, Snapshot  # noqa: E402


CUTOFF = pd.Timestamp("2020-01-15")
CFG = {"recent_days": 7, "cf_days": 28}


def table(rows):
    data = pd.DataFrame(rows, columns=["u", "i", "t"])
    data["t"] = pd.to_datetime(data["t"])
    return data


def test_slices_use_repeat_top_20_cold_and_category_history():
    rows = [(1, 1, "2020-01-15"), (2, 22, "2020-01-15")]
    rows += [(user, item, "2020-01-15") for user in (2, 3) for item in range(1, 22)]
    snapshot = Snapshot(History(table(rows)), CUTOFF, CFG)
    targets = np.array([1, 2, 22, 40])
    categories = {1: "a", 2: "a", 22: "b", 40: "c"}

    warm = snapshot.for_user(1).slice_targets(targets, categories)
    assert warm["repeat"].tolist() == [1]
    assert warm["cf_nbr"].tolist() == [2]
    assert warm["strict_novel"].tolist() == [22, 40]
    assert warm["cold_user"].tolist() == []
    assert warm["category_novel"].tolist() == [22, 40]

    cold = snapshot.for_user(99).slice_targets(targets, categories)
    assert cold["repeat"].tolist() == cold["cf_nbr"].tolist() == []
    assert cold["strict_novel"].tolist() == cold["cold_user"].tolist() == targets.tolist()
    assert cold["category_novel"].tolist() == targets.tolist()


def test_top_20_ties_match_audit_item_order():
    item_order = np.random.default_rng(4).permutation(np.arange(2, 24))
    rows = [(1, 1, "2020-01-15"), (2, 1, "2020-01-15")]
    rows += [(2, item, "2020-01-15") for item in item_order]
    candidates = Snapshot(History(table(rows)), CUTOFF, CFG).for_user(1)
    expected = item_order[np.argsort(-np.ones(len(item_order)))[:20]]
    np.testing.assert_array_equal(candidates.co_items, expected)


def test_candidate_features_use_only_rows_at_or_before_cutoff():
    past = [(1, 1, "2020-01-05"), (1, 1, "2020-01-15"),
            (2, 1, "2020-01-08"), (2, 2, "2020-01-14")]
    future = [(1, 1, "2020-01-16"), (1, 2, "2020-01-16"),
              (2, 3, "2020-01-16"), (3, 1, "2020-01-16"), (3, 2, "2020-01-16")]
    cutoff_only = Snapshot(History(table(past)), CUTOFF, CFG).for_user(1, reference=True)
    full = Snapshot(History(table(future + past)), CUTOFF, CFG).for_user(1, reference=True)

    np.testing.assert_array_equal(full.items, [1, 2])
    np.testing.assert_array_equal(full.items, cutoff_only.items)
    np.testing.assert_array_equal(full.features, cutoff_only.features)
    np.testing.assert_array_equal(full.repeat_pop, cutoff_only.repeat_pop)
    np.testing.assert_array_equal(full.features, [
        [2, 0, 0, 3, 1, 2, 10],
        [0, np.nan, 1, 1, 1, 2, 1],
    ])
