"""Synthetic archive intake check."""
import numpy as np
import pandas as pd
from scripts.six_gym import check, group, eligible, DAYS, WEEKS, PREF, PCT


def synthetic():
    data=[]
    for w in ["fall","spring"]:
        for a in [0,7,80]:
            data.extend([dict(wave=w,incentive=a,treatment={0:"control",7:"piece",80:"threshold80_12"}[a],
                  visits=7,past4=4,visits_100days=14,avevisits_20wks=1,
                  flag_low_wtp=0,flag_exclude_exog=0,type_of_info="a",
                  **{PCT:25,PREF:1},**dict.fromkeys(DAYS,9),**dict.fromkeys(WEEKS,1)) for i in range(80)])
    return pd.DataFrame(data)


def test_structure():
    df=synthetic()
    assert all(check(df)[f"G{i}"] for i in range(1,6))
    df.loc[0,"visits"]=29
    df.loc[1:6,"past4"]=5
    v=check(df)
    assert not v["G3"] and not v["G5"]


def test_pre_assignment_and_followup():
    df=synthetic()
    df.loc[:5,"flag_low_wtp"]=1
    df.loc[7,"visits"]=np.nan
    assert len(group(eligible(df),"fall","0"))==74
    assert not check(df)["G1"]
    assert check(df)["cohorts"]["fall_0"]["missing"]==1
