"""57. Independent recorded outcomes. Intake only, no paired outcome scores.

G1 >=75 eligible in each fall and spring control and $7/day cohort.
G2 >=.90 valid prior histories and matching forecasts in all four cohorts.
G3 >=.95 have valid recorded attendance and no impossible nonmissing outcomes.
G4 >=75 spring threshold recipients with contract preference and forecast.
G5 >=95% of complete four-week histories agree with four weekly counts.
See results/six_attendance.md for masks and branch-specific stops.
"""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from scripts.six_panel import DATA,OUT

PIN="ffb99fa7cbb8d4ff8ef6f27db78c7d30a30226838dc9160a02bd8986ad0894ad"
FILE="Who_Chooses_Commitment_Replication/Data/cleaned_commitment_study_data.dta"
WEEKS=[f"previsits{i}" for i in range(1,9)]
DAYS=[f"days_{i}" for i in [0,1,2,3,5,7,12]]
PCT="percent_meet_commit12"
PREF="prefer80contingent_to_0"
HEADER=["wave","type_of_info","treatment","incentive","visits","past4","visits_100days",
        "avevisits_20wks","flag_exclude_exog","flag_low_wtp",PCT,PREF,*WEEKS,*DAYS]


def read():
    blob=(DATA/"commitment.zip").read_bytes()
    if sha256(blob).hexdigest()!=PIN:
        raise ValueError("archive digest")
    with ZipFile(BytesIO(blob)) as z:
        x=pd.read_stata(BytesIO(z.read(FILE)),columns=HEADER,convert_categoricals=False)
    if not set(x.wave.unique())<=set(["spring","fall","winter"]):
        raise ValueError("wave definition")
    return x


def eligible(df):
    return df.loc[(df.flag_exclude_exog==0)&(df.flag_low_wtp==0)].copy()


def group(df,w,arm):
    d=df.loc[df.wave==w]
    if arm=="threshold":
        return d.loc[d.treatment=="threshold80_12"]
    if arm=="0":
        return d.loc[(d.treatment=="control")&(d.incentive==0)]
    if arm=="7":
        return d.loc[(d.incentive==7)&~d.treatment.isin(["threshold80_12","control"])]
    raise ValueError(arm)


def valid(a,maxval,integer=True):
    v = a.ge(0)&a.le(maxval)
    return v&(a==np.floor(a)) if integer else v


def histories(d):
    return (valid(d.past4,28)&valid(d.visits_100days,100)&valid(d.avevisits_20wks,7,False)
            &valid(d[WEEKS],7).all(axis=1))


def coverage(d,arm):
    y=valid(d.visits,28)
    h=histories(d)
    if arm=="threshold":
        p=valid(d[PCT],100,False)&d[PREF].eq(1)
    else:
        p=valid(d[f"days_{arm}"],28,False)
    z=valid(d[WEEKS[:4]],7).all(axis=1)&valid(d.past4,28)
    same=d.past4.eq(d[WEEKS[:4]].sum(axis=1))
    return dict(n=len(d),prior=int(h.sum()),forecast=int(p.sum()),both=int((h&p).sum()),
                all_forecasts=int(valid(d[DAYS],28,False).all(axis=1).sum()),
                known=int(y.sum()),missing=int(d.visits.isna().sum()),
                impossible=int((~y&d.visits.notna()).sum()),
                past4=int(z.sum()),agrees=int((z&same).sum()),
                info={str(k):int(v) for k,v in d.type_of_info.value_counts(dropna=False).items()})


def check(df):
    x=eligible(df)
    frame={f"{w}_{a}":coverage(group(x,w,a),a) for w in ("fall","spring") for a in ("0","7")}
    t=group(x,"spring","threshold")
    th=coverage(t,"threshold")
    cohorts=list(frame.values())
    return dict(total=len(df),eligible=len(x),waves=x.wave.value_counts().to_dict(),
        zero_codes=x.loc[x.incentive==0,"treatment"].value_counts(dropna=False).to_dict(),
        seven_codes=x.loc[x.incentive==7,"treatment"].value_counts(dropna=False).to_dict(),
        control_mismatch=int(((x.treatment=="control")&~x.incentive.eq(0)).sum()),
        seven_overlap=int(((x.incentive==7)&x.treatment.isin(["threshold80_12","control"])).sum()),
        threshold=th,preference_valid=int(t[PREF].isin([0,1]).sum()),
        preferred=int(t[PREF].eq(1).sum()),cohorts=frame,
        G1=all(z["n"]>=75 for z in cohorts),
        G2=all(z["n"]>0 and z["both"]>=.90*z["n"] for z in cohorts),
        G3=all(z["n"]>0 and z["known"]>=.95*z["n"] and not z["impossible"] for z in cohorts),
        G4=th["forecast"]>=75,
        G5=all(z["past4"]>0 and z["agrees"]>=.95*z["past4"] for z in cohorts))


if __name__=="__main__":
    summary=check(read())
    (OUT/"gym_structure.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
