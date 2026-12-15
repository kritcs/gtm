import json

import numpy as np
import pytest

from scripts import belief_uncertainty as bu


def example(tmp_path):
    path = tmp_path / 'synthetic.csv'
    path.write_text('u,i,T,y,p,a,delta\n'
                    '01,2,1,1,0.5,0.8,-999\n'
                    '01,10,1,0,0.5,0.2,-999\n'
                    '01,NA,2,1,0.8,0.2,-999\n'
                    '01,01,2,0,0.2,0.8,-999\n'
                    '1,1,2,1,0.1,0.2,-999\n')
    return bu.read_predictions(path)


def test_independent_scores_and_blocks(tmp_path):
    x = example(tmp_path)
    r = bu.report(x, draws=1000)
    json.dumps(r, allow_nan=False)
    assert r == bu.report(x.iloc[::-1], draws=1000)
    d = r['pooled']
    assert d['rows'] == 5 and d['hits'] == 3
    assert d['decisions'] == d['changed'] == 2
    assert d['base'] == d['rich'] == d['gained'] == d['lost'] == 1
    assert d['top_per_1000'] == 0
    assert d['log_per_1000'] == pytest.approx(200*(2*np.log(1.6)+2*np.log(.25)+np.log(2)))
    user, month = (r['stability'][k] for k in ('user', 'month'))
    assert user['concentration']['nonzero'] == dict(blocks=1, maximum=2)
    assert month['concentration']['nonzero'] == dict(blocks=2, maximum=1)
    assert user['top_per_1000']['percentiles'] == [0, 0]
    assert 0 < user['top_per_1000']['undefined'] < 1000
    assert month['top_per_1000'] == dict(percentiles=[-1000, 1000], undefined=0)
    assert r['holds'] == dict(U1=True, U2=True)


def test_pooled_ratios_and_unavailable(tmp_path):
    x = example(tmp_path)
    singleton = bu.report(x.tail(1), draws=10)
    assert singleton['holds'] == dict(U1=False, U2=None)
    assert singleton['pooled']['top_per_1000'] is None
    # A repeated user contributes both months. A second user contributes one.
    x.loc[4] = ['1', '1', 2, 0, .5, .5]
    x.loc[5] = ['1', '2', 2, 1, .5, .8]
    assert bu.report(x, draws=10)['pooled']['top_per_1000'] == pytest.approx(1000/3)


def test_invalid_inputs(tmp_path):
    x = example(tmp_path)
    for bad in (x.assign(y=2), x.assign(a=np.nan), x.assign(p=1), x.assign(i='same')):
        with pytest.raises(ValueError):
            bu.decisions(bad)
