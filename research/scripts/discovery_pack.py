"""D1–4, results/discovery_sprint.md. Frozen development input preparation.
D1 learned extension beats both 404 and 341, D2 direct ranking >341, D3
common scorer improves, D4 retains >10% incremental hits. No GPU labels on eval.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sprint_transfer import make_pool, TRAIN, DATES
from sprint_products import outcomes

DEST = Path('runs/sprint/d16')


def pack(date, idx, *, train_dates=TRAIN, dest=DEST):
    db, frame = make_pool(date)
    profile = db.execute("""SELECT u,qty,last_day,active_days,items,online,avg_price,recent
                            FROM prof ORDER BY u""").df()
    spec = db.execute("""SELECT j,dep,typ,col,buyers,debut,latest,target_price,target_online,buyer_avg
                          FROM specs ORDER BY j""").df()
    assert spec.j.to_list()==frame.j.to_list()
    hist = db.execute("""SELECT u,dep,typ,col,count(*) cnt FROM hist
                         GROUP BY u,dep,typ,col ORDER BY u,dep,typ,col""").df()
    # Local indices only. No customer IDs, free text or test outcomes exported.
    users = profile.u.to_numpy()
    js = spec.j.to_numpy()
    def pairs(table):
        frame = db.execute(f'SELECT j,u FROM {table} SEMI JOIN specs USING(j) ORDER BY j,u').df()
        return np.stack((np.searchsorted(js,frame.j),np.searchsorted(users,frame.u))).astype('int32')
    early = pairs('early')
    pool = pairs('pool')
    assert np.array_equal(np.bincount(early[0]),spec.buyers.to_numpy())
    def codes(frame):
        v = frame[['dep','typ','col']].fillna(-1).to_numpy(dtype='int64')
        return (v % 256).astype('uint8')
    def usercols(a):
        return np.column_stack([np.log1p(a.qty),a.last_day/60,np.log1p(a.active_days),
                  np.log1p(a['items']),a.online,np.log1p(a.avg_price*100),np.log1p(a.recent)]).astype('float32')
    target = np.column_stack([np.log1p(spec.buyers),spec.debut/30,spec.latest/7,
                 np.log1p(spec.target_price*100),spec.target_online,np.log1p(spec.buyer_avg)]).astype('float32')
    packet = dict(user=usercols(profile),prod=target,cat=codes(spec),bag=codes(hist),
                  row=np.searchsorted(users,hist.u).astype('int32'),cnt=hist.cnt.to_numpy(dtype='int32'),
                  early=early,pool=pool)
    assert np.isfinite(packet['user']).all() and np.isfinite(target).all()
    if date in train_dates:
        y = outcomes(db,frame).sort_values(['j','u'])
        packet['label'] = np.stack([np.searchsorted(js,y.j),np.searchsorted(users,y.u)]).astype('int32')
    np.savez_compressed(dest/f'p{idx}.npz',**packet)
    np.savez(dest/f'local{idx}.npz',u=users,j=js)
    print(date,len(js),len(users),pool.shape[1],packet['label'].shape[1] if 'label' in packet else 'unlabelled')
    db.close()


if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    for i,t in enumerate(TRAIN+list(DATES)):
        pack(t,i)
