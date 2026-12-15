from hashlib import sha256

import numpy as np
import pandas as pd
import pytest
from scipy.special import expit, logit

from scripts.six_exchange import match


def group(mean, risk, prior=0):
    return pd.DataFrame(dict(u=np.arange(len(mean)), prior=prior,
                             enthusiasm=mean, base=expit(risk)))


def test_global_greedy_and_normalized_max():
    # The center has three possible partners. The best shares neither axis
    # exactly but differs by .5 calipers on both, versus .6 on either alone.
    df = group([.5, .55, .44, .5], [0, .15, 0, -.18])
    np.testing.assert_array_equal(match(df), [1, 0, 3, 2])
    # Taking the shortest edge strands both outer points.
    df = group([0, .09, .10, .19], 0)
    np.testing.assert_array_equal(match(df), [0, 2, 1, 3])


def test_exact_prior_inclusive_bounds_and_isolates():
    df = group([.2, .3, .2, .300001, .6, .6], [0, .30, 0, 0, 0, .300001],
               [0, 0, 1, 1, 0, 0])
    np.testing.assert_array_equal(match(df), [1, 0, 2, 3, 4, 5])
    for n in (0, 1):
        np.testing.assert_array_equal(match(df.iloc[:n]), np.arange(n))


def test_ties_use_numeric_id_digest_and_ignore_index_and_extras():
    df = group([.3] * 5, 0)
    df.index = ['a', 'a', 'b', 'x', 'c']
    df["u"] = [12345, 12, -90, 100, 27]
    before = df.copy()
    p = match(df)
    pd.testing.assert_frame_equal(before, df)
    order = sorted(range(5), key=lambda i: sha256(str(df.u.iloc[i]).encode()).digest())
    np.testing.assert_array_equal(p[order], np.array(order)[[1, 0, 3, 2, 4]])
    np.testing.assert_array_equal(match(df.assign(y=range(5), forecast=range(5))), p)


def test_random_permutation_equivariance_and_calipers():
    rng = np.random.default_rng(130)
    n = 1000
    df = group(rng.random(n), rng.normal(size=n), rng.integers(2, size=n))
    p = match(df)
    assert np.issubdtype(p.dtype, np.integer)
    np.testing.assert_array_equal(np.sort(p), np.arange(n))
    np.testing.assert_array_equal(p[p], np.arange(n))
    assert (p != np.arange(n)).any()
    np.testing.assert_array_equal(df.prior.to_numpy()[p], df.prior)
    for x, limit in [(logit(df.base.to_numpy()), .30), (df.enthusiasm.to_numpy(), .10)]:
        assert np.max(abs(x[p] - x)) <= limit
    order = rng.permutation(n)
    np.testing.assert_array_equal(order[match(df.iloc[order])], p[order])


@pytest.mark.parametrize("column,value", [("u", 1), ("prior", 2), ("base", np.nan),
                                          ("enthusiasm", 1.1)])
def test_reject_invalid_inputs(column, value):
    df = group([.3, .3], 0)
    df.loc[0, column] = value
    with pytest.raises(ValueError):
        match(df)
