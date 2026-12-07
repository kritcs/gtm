import json

import numpy as np
import pandas as pd
import pytest
from scipy.special import expit
from threadpoolctl import threadpool_limits

from scripts import round5_tierC1 as c1
from scripts import round5_tierC1x as c1x


def test_tier_c1_draw_reproduces_bit_for_bit():
    trial = c1.ROOT / "data/relbench/rel-trial"
    required = [trial / "db" / f"{name}.parquet" for name in (
        "studies", "designs", "sponsors_studies", "conditions_studies", "interventions_studies",
        "facilities_studies", "eligibilities", "sponsors", "conditions", "interventions",
    )]
    required += [trial / "tasks/study-outcome" / f"{split}.parquet" for split in ("train", "test")]
    if not all(path.is_file() for path in required):
        pytest.skip("Bit-for-bit replay requires the local RelBench Trial cache")
    archived = json.loads((c1.ROOT / "results/round5_tierC1_trial.json").read_text())
    expected = [row for row in archived["rows"] if row["label_draw"] == 0]
    with threadpool_limits(limits=2):
        replay = c1.run("trial", label_draws=(0,))
    assert len(expected) == 1200
    assert json.dumps(replay["rows"], sort_keys=True) == json.dumps(expected, sort_keys=True)
    assert replay["metadata"] == archived["metadata"]


def test_pool_standardisation_uses_all_encoded_features_without_labels():
    encoded = np.column_stack((np.arange(201), np.full(201, 0.1), np.r_[np.zeros(200), 1]))
    H, audit = c1x.pool_features(encoded)
    np.testing.assert_array_equal(H[:, 0], (encoded[:, 0] - 100) / encoded[:, 0].std())
    np.testing.assert_allclose(H[-1, 1], 10)
    assert audit["dropped"] == [False, True, False]
    assert audit["n_clipped"] == [0, 0, 1]
    assert audit["max_abs"][2] > 10


def test_past_training_features_and_labels_come_from_training_rows_only(monkeypatch):
    train = pd.DataFrame({"group": ["a", "a", "b", "b"], "x": [0.0, 2.0, 4.0, 6.0], "y": [0, 0, 1, 1]})
    test = pd.DataFrame({"group": ["a", "TEST"], "x": [100.0, 200.0], "y": [0, 1]})
    monkeypatch.setattr(c1, "load_marketing", lambda _: (train, test, (), ("group",), ("x",), {}, {}))
    H, *_, metadata, full = c1.prepare("bank", training_rows=lambda n: slice(None))
    _, *_, sample = c1.prepare("bank", training_rows=lambda n: [0, 2])
    test["y"] = 1 - test["y"]
    test["x"] = -test["x"]
    _, *_, changed = c1.prepare("bank", training_rows=lambda n: slice(None))
    assert metadata["retained_columns"] == ["x", "group=a", "group=b", "group=<other>"]
    np.testing.assert_array_equal(full.H[:, 0], (train["x"].to_numpy() - 3) / np.sqrt(5))
    np.testing.assert_array_equal(full.y, train["y"])
    np.testing.assert_array_equal(sample.H, full.H[[0, 2]])
    np.testing.assert_array_equal(sample.y, full.y[[0, 2]])
    np.testing.assert_array_equal(changed.H, full.H)
    np.testing.assert_array_equal(changed.y, full.y)
    np.testing.assert_array_equal(full.raw_test[:, 0], [100.0, 200.0])
    np.testing.assert_array_equal(H[:, -1], [0.0, 1.0])


def test_calibrated_pseudo_labels_have_registered_target_and_total_weight():
    H = np.arange(15, dtype=float).reshape(5, 3)
    base = c1.label_model(H, -2.0)[0][1]
    expert = np.linspace(-1, 1, len(H))
    variants = c1x.calibrated_pl(base, expert, -2.0)
    assert variants["PL-cal"][0][1].pl[1] == 1
    for total in (10, 100, 1000):
        targets, weight = variants[f"PL-cal-{total}"][0][1].pl
        np.testing.assert_array_equal(targets, expit(-2.0 + expert))
        assert np.isscalar(weight)
        assert weight * len(H) == pytest.approx(total)
