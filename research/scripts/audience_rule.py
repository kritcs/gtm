"""Audience choice, reused H&M development launches only. Predictions before scoring.
A1 expect failure of the planning filter: require min(G,H)>=N/100,
7*(G+H)>10*max(G,H), and both signs within each of >=2 dates to pass.
A1 holds if the filter fails.
A2 expect the type list to beat the wrong-type list in total on exact
department matches (strict). A3 expect the automatic selector to fail
to exceed both fixed lists (A3 holds for tie or worse). Stop on 728 or 361/357 mismatch.
See results/audience_sprint.md for design. Run from research after registration:
OMP_NUM_THREADS=2 .venv/bin/python scripts/audience_rule.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from discovery_match import DEST, DATES, FEATURES, TRAIN, expanded, make_pool, outcomes, pool_features


def donors(specs):
    """Same origin. Prefer same department, then similar early support."""
    assert specs.j.is_unique and not specs[['dep','typ']].isna().any().any()
    rows = []
    for s in specs.itertuples():
        other = specs.loc[specs.typ != s.typ].copy()
        assert len(other)
        other['outside'] = other.dep != s.dep
        other['gap'] = (other.buyers - s.buyers).abs()
        z = other.sort_values(['outside','gap','j']).iloc[0]
        rows.append((s.j, z.j, z.typ, int(not z.outside)))
    return pd.DataFrame(rows, columns=['j','donor','wrong_type','matched']).merge(
        specs, on='j', validate='one_to_one')


def development_pool(date, k):
    """As in discovery_match.expanded, with donor purchases from the same history."""
    db, r = make_pool(date)
    with np.load(DEST/f'local{k}.npz') as ids, np.load(DEST/f'out{k}.npz') as pack:
        u, j, ix = ids['u'], ids['j'], pack['extra']
        assert np.array_equal(j, r.j)
        assert np.array_equal(u, db.execute('SELECT u FROM prof ORDER BY u').fetchnumpy()['u'])
        assert ix.shape == (len(j),500) and ix.min() >= 0 and ix.max() < len(u)
    extension = pd.DataFrame(dict(j=np.repeat(j,500), u=u[ix.ravel()], extension=1))
    db.register('addition', extension)
    db.execute('INSERT INTO pool SELECT j,u FROM addition')
    assert db.execute('SELECT count(*) FROM pool JOIN early USING(j,u)').fetchone()[0] == 0
    x = pool_features(db).merge(extension, on=['j','u'], how='left', validate='one_to_one')
    x['extension'] = x.extension.fillna(0).astype('int8')
    assert x.groupby('j').extension.sum().eq(500).all()
    pairs = donors(db.execute('SELECT j,dep,typ,buyers FROM specs ORDER BY j').df())
    db.register('swaps', pairs)
    wrong = db.execute("""SELECT j,pool.u,coalesce(q,0) AS wrong_qty
        FROM pool JOIN swaps USING(j)
        LEFT JOIN by_typ b ON b.u=pool.u AND b.typ=wrong_type
        ORDER BY j,pool.u""").df()
    assert wrong[['j','u']].equals(x[['j','u']])
    x['wrong_qty'] = wrong.wrong_qty
    return db, r, x, pairs.set_index('j')


def refit(batches):
    # Same matrix layout and hyperparameters as the plain discovery_match fit.
    a = np.vstack([b[0] for b in batches])
    y = np.concatenate([b[1] for b in batches])
    return [HistGradientBoostingClassifier(
        learning_rate=.08, max_leaf_nodes=7, min_samples_leaf=200, max_iter=60,
        l2_regularization=10, max_bins=64, early_stopping=False, random_state=seed
    ).fit(a[:,:len(FEATURES)],y) for seed in (17,29,43)]


def choose(g):
    """Positional indices. Always remove all 100 incumbents from consideration."""
    u, p = g.u.to_numpy(), g.score.to_numpy()
    ext = g.extension.to_numpy(bool)
    assert g.u.is_unique and np.isfinite(p).all()
    order = np.lexsort((u,-p))
    base = order[~ext[order]][:100]
    eligible = np.ones(len(g),bool)
    eligible[base] = False
    assert len(base) == 100 and (eligible & ~ext).sum() >= 20

    def preference(q):
        return np.where(q >= 2, q/(g.qty.to_numpy()+20), 0.)

    def offer(pref, mask):
        rank = np.lexsort((u,-p,-pref))
        return rank[mask[rank]][:20]

    pref = preference(g.type_qty.to_numpy())
    alt = offer(pref, eligible)
    ctrl = offer(preference(g.wrong_qty.to_numpy()), eligible)
    orig = offer(pref, eligible & ~ext)
    for idx in (alt, ctrl, orig):
        assert len(np.unique(np.r_[base,idx])) == 120
    # Include every ranker feature, refit score, source, support and preference.
    a = np.column_stack([g[FEATURES], p, ext, pref, pref > 0])
    outgoing = base[80:]
    features = np.r_[a[outgoing].mean(0), a[alt].mean(0)]
    return (base, order[:100], alt, ctrl, orig), features


def plans(x, models):
    assert x.index.equals(pd.RangeIndex(len(x)))
    a = x[FEATURES].to_numpy(dtype='float32')
    x['score'] = np.mean([m.predict_proba(a)[:,1] for m in models], axis=0)
    rows, features = [], []
    for j,g in x.groupby('j'):
        lists, f = choose(g)
        rows.append((j, *(g.index.to_numpy()[idx] for idx in lists)))
        features.append(f)
    return rows, np.array(features)


def accounting(plan, y, ext, prediction):
    j, base, full, alt, ctrl, orig = plan
    old = int(y[base].sum())
    lost = int(y[base[80:]].sum())
    entering = int(y[alt].sum())
    alternative = old + entering - lost
    return dict(product=j, old=old, expanded=y[full].sum(), alternative=alternative,
                control=old-lost+y[ctrl].sum(), original_only=old-lost+y[orig].sum(),
                changed=len(alt), entering=entering, lost=lost,
                extension_slots=ext[alt].sum(), extension_hits=(ext[alt]&y[alt]).sum(),
                auto_switch=int(prediction>0), predicted_gain=prediction,
                auto=alternative if prediction>0 else old)


def train():
    dec, jan = TRAIN
    assert pd.Timestamp(dec)+pd.Timedelta(days=28) <= pd.Timestamp(jan)
    assert pd.Timestamp(jan)+pd.Timedelta(days=28) <= min(map(pd.Timestamp,DATES))
    batches, seen = [], set()
    for k,date in enumerate(TRAIN):
        x = expanded(date,k)
        assert not seen.intersection(x.j)
        seen.update(x.j)
        y = x.pop('label').to_numpy(bool)
        if k == 1:
            x['wrong_qty'] = x.type_qty  # no placebo required for training
            rows, f = plans(x, refit(batches))
            d = [int(y[alt].sum())-int(y[base[80:]].sum()) for _,base,_,alt,_,_ in rows]
            selector = make_pipeline(StandardScaler(), Ridge(alpha=len(rows))).fit(f,d)
        batches.append((x[FEATURES+['extension','depth']].to_numpy(dtype='float32'),y))
        del x
    return refit(batches), selector, seen


def card_features(date, rows, f, pairs):
    cards = pairs.loc[[row[0] for row in rows],['typ','dep','buyers']].copy()
    cards.index.name = 'product'
    cards = cards.rename(columns={'typ':'type','dep':'department'}).reset_index()
    cards['date'] = date
    for name, block in zip(('outgoing','alt'), np.hsplit(f,2)):
        for feature in ('qty','type_qty','type_frac','last_day'):
            cards[name+'_'+feature] = block[:,FEATURES.index(feature)]
    return cards


def main():
    models, selector, seen = train()
    frames, cards = [], []
    dest = Path('runs/next/audience.csv')
    dest.parent.mkdir(exist_ok=True,parents=True)
    for k,date in enumerate(DATES,2):
        db,r,x,pairs = development_pool(date,k)
        assert not seen.intersection(r.j)
        seen.update(r.j)
        rows, f = plans(x,models)
        pred = selector.predict(f)
        assert np.isfinite(pred).all()
        # All lists and automatic predictions frozen for this origin.
        cards.append(card_features(date,rows,f,pairs))
        pd.concat(cards,ignore_index=True).to_csv(dest.with_name('card_features.csv'),index=False)
        truth = outcomes(db,r)
        db.close()
        y = pd.MultiIndex.from_frame(x[['j','u']]).isin(pd.MultiIndex.from_frame(truth[['j','u']]))
        ext = x.extension.to_numpy(bool)
        frame = pd.DataFrame([accounting(row,y,ext,p) for row,p in zip(rows,pred,strict=True)])
        frame['old_support'] = 20*f[:,f.shape[1]//2-1]
        frame['offer_support'] = 20*f[:,-1]
        frame['old_preference'] = f[:,f.shape[1]//2-2]
        frame['offer_preference'] = f[:,-2]
        frames.append(frame.join(pairs,on='product',validate='one_to_one').assign(date=date))
        del x
    df = pd.concat(frames,ignore_index=True)
    print(df.groupby('date')[['old','expanded','alternative','control','auto','original_only']].sum())
    assert len(df)==728 and df['product'].is_unique
    assert (df.old.sum(), df.expanded.sum()) == (361,357)
    df.to_csv(dest,index=False)
    d = df.alternative-df.old
    gain, harm = d.clip(lower=0).sum(), -d.clip(upper=0).sum()
    both = d.groupby(df.date).apply(lambda a: a.min()<0<a.max()).sum()
    exact = df[df.matched==1]
    print('G H dates',gain,harm,both,'matched',len(exact))
    print('A1_gate_pass',min(gain,harm)>=len(df)/100 and 7*(gain+harm)>10*max(gain,harm) and both>=2,
          'A2',exact.alternative.sum()>exact.control.sum(),
          'A3_auto_win',df.auto.sum()>max(df.old.sum(),df.alternative.sum()))


if __name__=='__main__':
    main()
