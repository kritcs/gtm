"""Exploration T1, S1, S2 (results/sprint48.md).
Hold if low repeat-new >.05 on both, Stack own fraction >.75 and nonown MAP <2
respectively. Empty cells unscored. Usage: python scripts/sprint_ranks.py TG_RUN_ROOT
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd


def temporal(root, dataset):
    ref = None
    rows = {}
    for arm in ('A_scratch', 'B_jepa_ft'):
        for seed in range(5, 10):
            p = root / dataset / arm / f'seed{seed}'
            rr = np.load(p / 'rr_val.npy')
            with np.load(p / 'groups_val.npz') as f:
                groups = [f[k] for k in ('event_idx', 't', 'new', 'repeated', 'low_history')]
            groups.append(np.isfinite(rr))
            if ref is None:
                ref = groups
            assert all(np.array_equal(x, y) for x, y in zip(groups, ref))
            idx, _, new, rep, low, finite = groups
            assert len(np.unique(idx)) == len(idx) and np.array_equal(rep, ~new)
            assert np.all((rr[finite] > 0) & (rr[finite] <= 1))
            for name, mask in [('low', low), ('high', ~low)]:
                for typ, pair in [('new', new), ('repeat', rep)]:
                    a = rr[finite & mask & pair]
                    r = rows.setdefault(name+'_'+typ, {'events': len(a)})
                    r.setdefault(arm, []).append(float(a.mean()) if len(a) else None)
    for r in rows.values():
        if r['events']:
            r['means'] = [float(np.mean(r[k])) for k in ('A_scratch', 'B_jepa_ft')]
    if rows['low_repeat']['events'] and rows['low_new']['events']:
        ds = np.subtract(rows['low_repeat']['A_scratch'], rows['low_new']['A_scratch'])
        rows.update(differences=ds.tolist(), T1=bool(ds.mean() > .05))
    return rows


def ap(pred, target, k):
    hits = 0
    total = 0.
    for rank, x in enumerate(pred[:k], 1):
        if x in target:
            hits += 1
            total += hits / rank
    return total * 100 / min(k, len(target))


def bounds(pred, relevant, exclude, k):
    assert len(pred) == k == len(set(pred)) and relevant and not relevant & exclude
    kept = [x for x in pred if x not in exclude]
    # For the full benchmark allow even unavailable positives in the optimistic bound.
    return [ap(p, relevant, k) for p in (pred, kept, kept + sorted(relevant.difference(kept)))]


def stack():
    import idgnn_slices as old
    old.A.K = 100
    cfg = old.TASKS['rel-stack/user-post-comment']
    test, pos, _ = old.slice_labels(cfg)
    t = test.timestamp.max()
    users = set(test.UserId)
    posts = pd.read_parquet(old.DATA / 'rel-stack/db/posts.parquet',
                            columns=['Id','OwnerUserId','ParentId','CreationDate'])
    exists = set(posts.loc[posts.CreationDate <= t,'Id'])
    p = posts[(posts.CreationDate <= t) & posts.OwnerUserId.notna()]
    kids, threads, hist = defaultdict(set), defaultdict(set), defaultdict(set)
    for row in p[p.ParentId.notna()].itertuples():
        kids[int(row.ParentId)].add(row.Id)
    for row in p[p.OwnerUserId.isin(users)].itertuples():
        a = threads[row.OwnerUserId]
        a.add(row.Id)
        a.update(kids.get(row.Id, ()))
        if pd.notna(row.ParentId):
            a.add(int(row.ParentId))
            a.update(kids.get(int(row.ParentId), ()))
    c = pd.read_parquet(old.DATA / cfg['hist'])
    for row in c[(c.CreationDate <= t) & c.UserId.isin(users)].itertuples():
        hist[row.UserId].add(row.PostId)
    pdf = pd.read_csv('runs/idgnn_ext/user-post-comment.csv')
    pred = {x.UserId:json.loads(x.PostId)[:100] for x in pdf.itertuples()
            if pd.Timestamp(x.timestamp) == t}
    assert not test.UserId.duplicated().any()
    counts = defaultdict(lambda: [0,0,0,0])
    aps = defaultdict(list)
    for u, group in pos.groupby('u'):
        own, ranked = threads[u], pred[u]
        allpos = set(group.i)
        novel = set(group.loc[group.novel, 'i'])
        new = allpos - hist[u]
        for label, ys in [('all', allpos), ('new', new), ('novel', novel),
                          ('novel_nonown', novel-own), ('novel_nonown_existing', (novel-own)&exists),
                          ('new_nonown_existing', (new-own)&exists)]:
            hits = ys.intersection(ranked)
            counts[label] = [a+b for a,b in zip(counts[label],
                             (len(ys),len(ys & own),len(hits),len(hits & own)))]
            if not ys:
                continue
            remove = set() if label == 'all' else hist[u]
            if 'nonown' in label:
                remove = remove | own
            aps[label].append(bounds(ranked, ys, remove, 100))
    assert counts['all'][2:] == [269,245], counts
    out = {key:dict(counts=value, users=len(aps[key]),
                    map_bounds=np.mean(aps[key],axis=0).tolist() if aps[key] else None)
           for key,value in counts.items()}
    n = counts['novel']
    out['S1'] = n[3]/n[2]>.75 if n[2] else None
    out['S2'] = out['novel_nonown']['map_bounds'][0]<2 if aps['novel_nonown'] else None
    return out


if __name__ == '__main__':
    for dataset in ('tgbl-wiki-v2','tgbl-uci'):
        print(dataset, json.dumps(temporal(Path(sys.argv[1]),dataset)), flush=True)
    print('stack', json.dumps(stack()))
