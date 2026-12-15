"""Registration 19. At n=20 E4 actionable switches <5%, E5 rule gain
<.01, E6 count-only ceiling gain <.05 per product for both refits.
"""
import math
import numpy as np
import pandas as pd
from discovery_match import FOLDER, fit_models, expanded, evaluate, DATES
from sprint_products import context, roster


def support(m,e,l,k):
    assert 0<=k<=m and 0<=e<=m and 0<=l<=m-e
    for x in range(max(0,k-(m-e)),min(k,e)+1):
        p=math.comb(e,x)*math.comb(m-e,k-x)/math.comb(m,k)
        yield x,p,l*(1-(k-x)/(m-e)) if m>e else 0.


def policy(m,extra,removed,budget):
    k=min(m,budget//2)
    ans=np.zeros(5)
    for x,p,u in support(m,*extra,k):
        for y,q,v in support(m,*removed,k):
            delta=u-v
            ans+=p*q*np.array([2*k,x>y and k<m,delta,delta*(x>y),max(delta,0)])
    assert np.isclose(ans[0],2*k)
    return ans


def analyze(t,i,models,prev):
    x=expanded(t,i)
    check=evaluate(x,models).set_index('product').sort_index()
    assert check.equals(prev.loc[check.index,check.columns])
    db=context(t)
    db.register('dev',roster(db)[['j']])
    first=db.execute("""SELECT j,u,min(d) day0 FROM tx JOIN styles ON i=article_id
        SEMI JOIN dev USING(j) SEMI JOIN active USING(u) ANTI JOIN early USING(j,u)
        WHERE d>=0 AND d<28 GROUP BY j,u""").df()
    db.close()
    x=x.merge(first,on=['j','u'],how='left',validate='one_to_one')
    assert np.array_equal(x.label,x.day0.notna())
    rows=[]
    for j,g in x.groupby('j'):
        for name in ['aug','aware']:
            order=g.sort_values([name,'u'],ascending=[False,True])
            after=order.index[:100]
            before=order[order.extension==0].index[:100]
            entrants=after.difference(before)
            displaced=before.difference(after)
            m=len(entrants)
            assert m==len(displaced)==check.loc[j,name+'_entrants']
            def counts(indices):
                d=g.loc[indices,'day0']
                return int((d<7).sum()),int((d>=7).sum())
            a,b=counts(entrants),counts(displaced)
            assert sum(a)==check.loc[j,name+'_in'] and sum(b)==check.loc[j,name+'_lost']
            for n in [0,5,20]:
                rows.append([t,j,name,n,*a,*b,*policy(m,a,b,n)])
    return rows


if __name__=='__main__':
    models=fit_models()
    prev=pd.read_csv(FOLDER/'comparison.csv').set_index('product')
    df=pd.DataFrame([row for i,t in enumerate(DATES,2) for row in analyze(t,i,models,prev)],
          columns='date j model n early_in late_in early_out late_out cost switch always rule ceiling'.split())
    assert len(df)==728*6 and not df.duplicated(['j','model','n']).any()
    df.to_csv(FOLDER/'delay.csv',index=False)
    print(df.groupby(['date','model','n']).sum(numeric_only=True).drop(columns='j').to_string())
    s=df.groupby(['model','n']).sum(numeric_only=True).drop(columns='j')
    s['gain']=(s.rule-s.always.clip(lower=0))/728
    s['limit']=(s.ceiling-s.always.clip(lower=0))/728
    print(s.to_string())
    v=s.xs(20,level='n')
    print('E4',v.switch.max()/728<.05,'E5',v.gain.max()<.01,'E6',v.limit.max()<.05)
