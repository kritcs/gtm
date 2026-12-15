from scripts.sprint_registry import clean, first, T, STOP
from scripts.sprint_ranks import bounds


def test_label():
    h, pos = first([(T-1,['old'],['dev']), (T,['dev','old','a'],['b','c']),
                    (T,['b'],[]), (STOP-1,['c'],[])])
    assert h == {'old':True, 'dev':False}
    assert pos == {'a','b'}
    assert clean({'pubtime':'2025-09-29T00:00:00Z'}) == ()
    assert clean({'pubtime':'2025-06-30T23:59:59Z','deps':[
        {'name':'a','package':'b','kind':'dev'}, {'name':'b','kind':'normal'}]}) == (T-1,['b'],[])


def test_bounds():
    assert bounds([1,2,3], {2,4}, {1,3}, 3) == [25,50,100]
    assert bounds([1,2,3], {4}, set(), 3) == [0,0,0]


def test_dev_outcomes_exclude_prior_and_inactive():
    import duckdb
    import pandas as pd
    from scripts.sprint_products import outcomes
    db = duckdb.connect(config={'threads': 2})
    db.execute('CREATE TABLE tx AS SELECT * FROM (VALUES (1,2,0),(1,3,0),(1,4,27),(1,5,28),(2,4,1)) v(i,u,d)')
    db.execute('CREATE TABLE styles AS SELECT * FROM (VALUES (1,10),(2,11)) v(article_id,j)')
    db.execute('CREATE TABLE early AS SELECT 10 AS j,2 AS u')
    db.execute('CREATE TABLE active AS SELECT * FROM (VALUES (2),(4),(5)) v(u)')
    assert outcomes(db, pd.DataFrame({'j':[10]})).values.tolist() == [[10,4]]
    db.close()


def test_repeat_mask_with_timestamps_ties_and_padding():
    import numpy as np
    from scripts.sprint_neural import first_times, masked_rows
    times = first_times([1,1,1,1],[5,6,7,6],[2,3,4,5])
    result = masked_rows([1],np.array([[7,5,6,8,9]]),[4],np.array([[2.,3.,2.,2.,np.nan]]),
                         np.array([[True,True,True,False]]),times)
    assert result==[(1/3,1/1.5,.5,1.5,1)]


def test_tg_fixture(tmp_path):
    """Optional integration check with the separately supplied TG-JEPA package."""
    import os
    from pathlib import Path
    import pytest
    from scripts.sprint_neural import run, compare
    src = os.environ.get('TG_SOURCE')
    if not src:
        pytest.skip('requires TG_SOURCE and the CS224W package on PYTHONPATH')
    for arm in ['scratch','counts']:
        run(Path(src),tmp_path/arm,arm,fixture=True)
    compare(tmp_path)


def test_tg_fixed(tmp_path):
    import os
    import json
    from pathlib import Path
    import pytest
    from scripts.sprint_neural import run
    src = os.environ.get('TG_SOURCE')
    if not src:
        pytest.skip('needs original TG source')
    run(Path(src),tmp_path/'counts','counts',fixture=True,fixed_epoch=2)
    log=json.loads((tmp_path/'counts'/'metrics.json').read_text())
    assert log['epochs_run']==log['val']['fixed_epoch']==2
    assert log['test']=={'skipped':True}
