"""Registration 20. F1 under 1% discordance, F2 under .1 perfect gain
per launch for both. F3 60% accuracy leaves tower <=0 and nearby >0.
"""
import numpy as np
import pandas as pd
from discovery_match import DATES,FOLDER,fit_models,evaluate,expanded


def compare(keep,offer):
    assert len(keep)==len(offer)
    return int((offer & ~keep).sum()),int((keep & ~offer).sum())


def analyze(t,i,models,prev):
    x=expanded(t,i)
    check=evaluate(x,models).set_index('product').sort_index()
    assert check.equals(prev.loc[check.index,check.columns])
    rows=[]
    for j,g in x.groupby('j'):
        order=g.sort_values(['aug','u'],ascending=[False,True])
        original=order[order.extension==0]
        addition=order[order.extension==1]
        base=original.iloc[80:100]
        assert len(base)==20
        for name,other in [('tower',addition.iloc[:20]),('nearby',original.iloc[100:120])]:
            assert set(base.u).isdisjoint(other.u)
            w,l=compare(base.label.to_numpy(bool),other.label.to_numpy(bool))
            assert w-l==other.label.sum()-base.label.sum()
            rows.append([t,j,name,w,l,int(w+l>0),int(w>0),int(base.label.sum()),int(other.label.sum())])
    return rows


if __name__=='__main__':
    prev=pd.read_csv(FOLDER/'comparison.csv').set_index('product')
    assert prev.aug_start.sum()==361
    models=fit_models()
    df=pd.DataFrame([r for i,t in enumerate(DATES,2) for r in analyze(t,i,models,prev)],
                    columns='date product source W L discordant gain_possible old offer'.split())
    assert len(df)==1456 and not df.duplicated(['source','product']).any()
    df.to_csv(FOLDER/'pairs.csv',index=False)
    print(df.drop(columns='product').groupby(['source','date']).sum().to_string())
    g=df.drop(columns=['date','product']).groupby('source').sum()
    g['freq']=(g.W+g.L)/(20*728)
    g['ceiling']=g.W/728
    g['breakeven']=g.L/(g.W+g.L)
    g['net60']=(3*g.W-2*g.L)/5
    print(g.to_string())
    print('F1',g.freq.max()<.01,'F2',g.ceiling.max()<.1,'F3',
          g.breakeven.notna().all() and g.net60['tower']<=0<g.net60['nearby'])
