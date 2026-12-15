import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audience_rule as ar


def test_matching():
    s = pd.DataFrame(dict(j=[5,1,3,4,8],dep=[1,1,1,1,2],typ=[1,1,2,3,4],buyers=[10,10,15,5,10]))
    m = ar.donors(s).set_index('j')
    assert m.loc[5,'donor']==3
    assert m.loc[8,'donor']==1 and m.loc[8,'matched']==0
    assert (m.typ!=m.wrong_type).all()


def test_membership_and_accounting():
    g = pd.DataFrame(0,index=np.arange(150),columns=ar.FEATURES)
    g['qty'] = 20
    g['score'] = 1.
    g['u'] = np.arange(len(g))
    g['extension'] = g.u>=130
    g.loc[130:,'type_qty'] = 2
    g.loc[120:129,'type_qty'] = 1
    g.loc[129,'score'] = .5
    g['wrong_qty'] = (g.u>=110)*2
    g.loc[149,'qty'] = 100
    g.loc[149,'type_qty'] = 4
    g = g.sample(frac=1,random_state=9)
    ids, f = ar.choose(g)
    base,full,alt,ctrl,orig = [g.u.to_numpy()[i] for i in ids]
    assert np.array_equal(base,np.arange(100)) and np.array_equal(base,full)
    assert np.array_equal(alt,np.arange(130,150)) and f[-1]==1
    assert np.array_equal(orig,np.arange(100,120))
    assert np.array_equal(ctrl,np.r_[110:129,130])
    y = g.u.isin([1,82,130,149]).to_numpy()
    for pred,expected in [(0,2),(-1,2),(1,3)]:
        r = ar.accounting((10,*ids),y,g.extension.to_numpy(),pred)
        assert (r['auto'],r['lost'],r['entering'],r['extension_slots'])==(expected,1,2,20)
        assert (r['old'],r['alternative'],r['control'],r['original_only'])==(2,3,2,1)


def test_donor_counts(tmp_path,monkeypatch):
    db = duckdb.connect()
    db.execute("""CREATE TABLE prof AS SELECT i AS u FROM range(501) t(i);
        CREATE TABLE specs AS SELECT * FROM (VALUES (1,5,1,7),(2,5,2,7)) t(j,dep,typ,buyers);
        CREATE TABLE pool AS SELECT j, 500::BIGINT AS u FROM specs;
        CREATE TABLE early AS SELECT j, 999 AS u FROM specs;
        CREATE TABLE by_typ AS SELECT 2 AS typ, 3 AS u, 5 AS q""")
    r = db.execute('SELECT j FROM specs ORDER BY j').df()
    monkeypatch.setattr(ar,'make_pool',lambda date:(db,r))
    monkeypatch.setattr(ar,'pool_features',lambda d:d.execute('SELECT * FROM pool ORDER BY j,u').df())
    monkeypatch.setattr(ar,'DEST',tmp_path)
    np.savez(tmp_path/'local2.npz',j=r.j,u=np.arange(501))
    np.savez(tmp_path/'out2.npz',extra=np.tile(np.arange(500),(2,1)))
    _,_,x,_ = ar.development_pool('synthetic',2)
    assert x.wrong_qty.sum()==5 and x.loc[3,'wrong_qty']==5
    db.close()


def test_card_feature_order():
    pairs = pd.DataFrame(dict(typ=[4,5],dep=[2,1],buyers=[8,9],donor=[1,2]),index=[11,22])
    f = np.arange(4*(len(ar.FEATURES)+4)).reshape(2,-1)
    c = ar.card_features('synthetic',[(22,),(11,)],f,pairs)
    assert c['product'].tolist()==[22,11] and c['type'].tolist()==[5,4]
    assert c.outgoing_qty.tolist()==f[:,0].tolist()
    assert c.alt_type_frac.tolist()==f[:,f.shape[1]//2+ar.FEATURES.index('type_frac')].tolist()
    assert len(c.columns)==13 and 'donor' not in c
