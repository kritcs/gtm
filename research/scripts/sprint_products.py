"""P1: at least 200 early H&M product codes, >=25% nonempty, macro
perfect >1 hit/list. P2: mean 100*prevalence <.1. Reused data, sprint48.md.
Usage: python scripts/sprint_products.py
"""
import hashlib
import duckdb
import numpy as np

T = '2020-06-01'


def context(t=T):
    con = duckdb.connect(config={'threads':2,'memory_limit':'600MB','temp_directory':'runs/sprint/tmp'})
    con.execute("CREATE VIEW styles AS SELECT article_id, product_code j, product_type_no typ, department_no dep, colour_group_code col FROM 'data/relbench/rel-hm/db/article.parquet'")
    assert con.execute('SELECT count(*)=count(distinct article_id) AND count(*)=count(j) FROM styles').fetchall()[0][0]
    con.execute(f"""CREATE VIEW tx AS SELECT t_dat::DATE - DATE '{t}' d,
        customer_id u, article_id i, price, sales_channel_id channel
        FROM 'data/relbench/rel-hm/db/transactions.parquet' WHERE t_dat < DATE '{t}'+28""")
    con.execute("""CREATE TEMP TABLE runway AS SELECT j,min(d) debut, max(d) latest
        FROM tx JOIN styles ON i=article_id WHERE d<0 GROUP BY 1
        HAVING debut>=-30 AND latest>=-7""")
    con.execute("""CREATE TEMP TABLE early AS SELECT DISTINCT j, u FROM tx JOIN styles ON i=article_id
        SEMI JOIN runway USING(j) WHERE d>=-30 AND d<0""")
    con.execute("""CREATE TEMP TABLE active AS SELECT u,count(*) qty, max(d) last_day FROM tx
        WHERE d>=-60 AND d<0 GROUP BY 1""")
    con.execute("""CREATE TEMP TABLE targets AS SELECT j,count(*) buyers FROM early
        GROUP BY 1 HAVING buyers BETWEEN 5 AND 50""")
    return con


def development(x):
    return hashlib.sha256(str(int(x)).encode()).digest()[0] % 2 == 0


def roster(con):
    return con.execute('SELECT j,buyers,debut,latest FROM targets JOIN runway USING(j) ORDER BY j').df().loc[lambda x:x.j.map(development)].copy()


def outcomes(con, frame):
    con.register('devtargets',frame[['j']])
    return con.execute("""SELECT DISTINCT j,u FROM tx JOIN styles ON i=article_id
        SEMI JOIN devtargets USING(j) SEMI JOIN active USING(u)
        ANTI JOIN early USING (j,u) WHERE d>=0 AND d<28""").df()


def run():
    con = context()
    frame = roster(con)
    n = con.execute('SELECT count(*) FROM active').fetchall()[0][0]
    print('observed history',con.execute('SELECT min(d),max(d),count(distinct d) FROM tx WHERE d<0').fetchall()[0])
    print('outcome dates',con.execute('SELECT count(distinct d) FROM tx WHERE d>=0').fetchall()[0])
    if len(frame)==0:
        print('P1 fail no products')
        return
    y = outcomes(con,frame)
    count = frame.j.map(y.j.value_counts()).fillna(0).to_numpy()
    risk = n-frame.buyers.to_numpy()
    assert risk.min()>=100
    rnd = (100*count/risk).mean()
    print('active products events nonempty oracle random',n,len(frame),len(y),(count>0).sum(),count.clip(max=100).mean(),rnd)
    print('quantiles',np.quantile(count,[0,.5,.75,.9,.95,.99,1]))
    print('P1',len(frame)>=200 and (count>0).mean()>=.25 and count.clip(max=100).mean()>1,'P2',rnd<.1)

if __name__=='__main__':
    run()
