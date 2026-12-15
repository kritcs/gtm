"""Synthetic tests for outcome-blind belief pair selection."""
import numpy as np
import pandas as pd
import pytest
from scipy.special import expit

from scripts.belief_swaps import pairs


def frame(**changes):
    values = dict(u='x', i=['a', 'b'], T=200, t=100, exposed=True, source=1,
                  system=3., stars=[3., 4.], sure=2., p=.5)
    return pd.DataFrame({**values, **changes})


def test_ties_permutation_and_positions():
    df = frame(i=['2', '10', '3', '1'], stars=[3., 3., 4., 4.])
    df.index = [40, 40, 50, 60]
    for seed in range(8):
        shuffled = df.sample(frac=1, random_state=seed)
        selected = pairs(shuffled, 'user')
        assert shuffled.i.to_numpy()[selected].tolist() == [['1', '10'], ['2', '3']]
        assert len(np.unique(selected)) == 4


def test_closest_first_even_when_it_costs_a_pair():
    df = frame(i=list('abcd'), stars=[1., 2., 3., 4.], p=expit([0., .4, .45, .85]))
    assert pairs(df, 'user').tolist() == [[1, 2]]


@pytest.mark.parametrize('mode', ['user', 'movie', 'slate'])
def test_exact_keys(mode):
    ids = dict(u=['x', 'y'], i='a') if mode == 'movie' else {}
    assert pairs(frame(**ids), mode).tolist() == [[0, 1]]
    for column in ['source', 'T', 'exposed', 't']:
        df = frame(**ids, **{column: [True, False] if column == 'exposed' else [1, 2]})
        assert len(pairs(df, mode)) == int(column == 't' and mode != 'slate')
    other = frame() if mode == 'movie' else frame(u=['x', 'y'])
    assert not len(pairs(other, mode))


@pytest.mark.parametrize('changes, expected', [
    (dict(system=[3., 3.5]), 1), (dict(system=[3., 3.5001]), 0),
    (dict(system=[np.nan, np.nan]), 1), (dict(system=[np.nan, 3.]), 0),
    (dict(stars=3.), 0), (dict(stars=3., sure=[1., 2.]), 1),
    (dict(p=expit([0., .5])), 1), (dict(p=expit([0., .50001])), 0),
])
def test_cutoffs_and_reports(changes, expected):
    result = pairs(frame(**changes), 'user')
    assert result.shape == (expected, 2)
    assert np.issubdtype(result.dtype, np.integer)


def test_empty_and_invalid_inputs():
    assert pairs(frame().iloc[:0], 'user').shape == (0, 2)
    with pytest.raises(ValueError):
        pairs(frame(), 'other')
    with pytest.raises(ValueError):
        pairs(frame(i='a'), 'movie')
    with pytest.raises(ValueError):
        pairs(frame(p=1.), 'user')
