from itertools import permutations

import numpy as np
import pandas as pd
import pytest

from scripts import audience_precision as ap


def fixture():
    return pd.DataFrame([
        [1, 10, "tower", 1, 1, 2, 2, 1, 1],
        [2, 11, "tower", 2, 0, 0, 2, 1, 1],
        [2, 12, "tower", 0, 1, 1, 0, 1, 0],
    ], columns="date product source W L old offer discordant gain_possible".split())


def test_accounting():
    frame = fixture()
    ap.validate(frame)
    with pytest.raises(ValueError):
        ap.validate(pd.concat([frame, frame]))
    with pytest.raises(ValueError):
        ap.validate(frame.assign(offer=0))


def test_date_matching():
    blocks = ap.draw_blocks(fixture(), np.random.default_rng(3), (12, 20))
    zero = blocks == 0
    assert (zero.any(-1) == zero.all(-1)).all()
    assert set(blocks.ravel()) == {-1, 0, 2}


def test_exact_shuffle_and_shared_mistakes():
    delta = np.array([3, -1, 0, 1])
    for correct, actions, gain in [(True, [1, 0, 1, 1], 4), (False, [0, 1, 1, 0], -1)]:
        expected = np.mean([delta @ order for order in permutations(actions)])
        np.testing.assert_allclose(ap.contrasts(delta, correct, True),
                                   [gain, gain - 3, gain - expected])


def test_simulation():
    rates = ap.simulate(fixture(), 100, np.random.default_rng(5), trials=140)
    assert len(rates) == 8
    for row in rates.values():
        assert 0 <= row[3] <= min(row[:3]) <= max(row) <= 1
    ties = ap.simulate(fixture().iloc[:1], 100, np.random.default_rng(2), trials=10)
    assert not np.any(list(ties.values()))
