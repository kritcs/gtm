import pandas as pd
import pytest
from scripts.bundle_ceiling import screen, validate


def sample():
    return pd.DataFrame([(t, 3*t+i, 'demo', *row) for t in range(3)
                         for i, row in enumerate([(1, 3, 3, 1, 1),
                                                  (1, 0, 0, 1, 0),
                                                  (1, 1, 1, 1, 0)])],
                        columns='date product source old offer W L auto'.split())


def test_grouped_accounting():
    r = screen(sample())
    assert (r['G'], r['H'], r['perfect_vs_best']) == (6, 3, 3)
    assert r['individual']['perfect_vs_best'] == 9
    assert r['oracle_hits_sacrificed'] == 6 and r['answers_saved'] == 171
    assert r['passes'] and r['symmetric_vs_best'][70] == .3
    assert r['largest_errors70_vs_best'] == pytest.approx(-.6)
    assert r['shared_date_error70_prob_nonpositive'] == pytest.approx(1-.7**3)
    assert r['auto']['random_vs_best'] == -2
    assert r['auto']['perfect_vs_auto'] == 0
    assert r['asymmetric'][0]['gain_vs_random'] == 0
    assert r['asymmetric'][4]['gain_vs_best'] == 0
    assert r == screen(sample().iloc[::-1])


def test_ties_only():
    df = sample().drop(columns=['W', 'L', 'auto'])
    r = screen(df.assign(offer=df.old))
    assert not r['passes'] and r['break_even'] is None
    assert 'individual' not in r and r['shared_date_error70_prob_nonpositive'] == pytest.approx(1)
    assert r['bootstrap95_per100']['perfect_vs_best'] == [0., 0.]


def test_invalid():
    df = sample()
    for bad in [df.assign(W=0), df.assign(old=1.5), df.assign(auto=2),
                pd.concat([df, df]), df.drop(columns='L')]:
        with pytest.raises(ValueError):
            validate(bad, 20)
