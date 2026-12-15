"""H1. In saved H&M lists, predict all 13 nonrepeat hits have item ID <100
and occur when fewer than 12 distinct past purchases exist. Fail if either
criterion fails on any hit. H2: same users' masked popularity beats compacted
ID-GNN for first-time purchase MAP. Descriptive, see results/sprint48.md.
"""
import json
import duckdb
import numpy as np
import pandas as pd
from sprint_ranks import ap, bounds

def run():
    db = duckdb.connect(config={'threads':2,'memory_limit':'650MB','temp_directory':'runs/sprint/tmp'})
    pred = pd.read_csv('runs/idgnn_hm/test_pred.csv',parse_dates=['timestamp'])
    truth = pd.read_parquet('data/relbench/rel-hm/tasks/user-item-purchase/test.parquet')
    t = truth.timestamp.max()
    p = pred[pred.timestamp==t].set_index('customer_id').article_id.map(json.loads)
    y = truth[truth.timestamp==t].set_index('customer_id').article_id
    assert p.index.is_unique and y.index.is_unique and set(y.index)<=set(p.index)
    db.register('queries',y.reset_index()[['customer_id']])
    db.execute("CREATE VIEW sales AS SELECT * FROM 'data/relbench/rel-hm/db/transactions.parquet'")
    h = db.execute("""SELECT s.customer_id, list(distinct s.article_id)
                 FROM sales s SEMI JOIN queries USING (customer_id)
                 WHERE t_dat <= ? GROUP BY 1""",[t]).fetchall()
    past = {u:set(xs) for u,xs in h}
    pop = [x[0] for x in db.execute("""SELECT article_id FROM sales WHERE t_dat <= ?
           AND t_dat > ? GROUP BY 1 ORDER BY count(*) DESC, 1""",[t,t-pd.Timedelta(days=7)]).fetchall()]
    surprises, scores, ids, counts = [],[],[],[0,0,0]
    for u,items in y.items():
        if not len(items):
            continue
        seen = past.get(u,set())
        new = set(items)-seen
        r = p.at[u][:12]
        counts[0] += len(items)
        counts[1] += len(new)
        counts[2] += len(set(items)&set(r))
        ids.extend(x for x in r if x not in seen)
        for x in new.intersection(r):
            surprises.append((x, len(seen), r.index(x)+1))
        if new:
            popular = [x for x in pop[:len(seen)+12] if x not in seen]
            scores.append(bounds(r,new,seen,12)+[ap(popular,new,12)])
    print('positives, first, hits', counts, 'first users',len(scores))
    print('nonrepeat hit tuples (article ID, history size, rank)',sorted(surprises))
    print('unseen slots',len(ids),'fraction <100',np.mean(np.array(ids)<100))
    means = np.mean(scores,axis=0)
    print('first MAP raw / compact / optimistic / masked pop',means)
    print('H1',len(surprises)==13 and all(i<100 and n<12 for i,n,_ in surprises),'H2',means[3]>means[1])

if __name__=='__main__':
    run()
