"""Synthetic column ordering and coverage gate only."""
import numpy as np
import pandas as pd
import pytest
from scripts.six_wide import augmentation, coverage, demog
from scripts.six_purchase import history


def test_history_is_append_only():
    df = pd.DataFrame(dict(u=[11,12], wave=[201912,202004], age=[3,4],
                           **{f"b{i}":[1,0] for i in range(9)}))
    x = np.arange(32).reshape(2,16)
    fn = augmentation(df, x)
    assert np.array_equal(np.c_[history(df), x], history(fn(df)))
    with pytest.raises(ValueError):
        fn(df.iloc[::-1])


def test_coverage():
    d = dict(rows=100, with_prior=100, valid_growth=75,
             valid={k:70 for k in demog.CORE})
    assert coverage(d)
    d["valid"][demog.CORE[0]] = 69
    assert not coverage(d)
