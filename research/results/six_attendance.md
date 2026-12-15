# A second measurement system for action forecasts

## Registration 57 · Feasibility, before inspecting participant records

**Source.** Carrera, Royer, Stehr, Sydnor and Taubinsky, [Who Chooses Commitment? Evidence and Welfare Implications](https://www.nber.org/system/files/working_papers/w26161/w26161.pdf#page=18), §§3–4 and Appendix Table A1. [Public replication package v1](https://zenodo.org/records/5173081) · [archive](https://zenodo.org/records/5173081/files/Who_Chooses_Commitment_Replication.zip?download=1). The archive README declares CC0 for cleaned data and a modified BSD license for code. The record also lists CC BY 4.0. We attribute the work here and redistribute no observations or original code. Only the participant-level cleaned Stata file is used. No daily file join, raw scans or external identifications. Store privately as data/six/commitment.zip. Listing MD5 `92845f0f1f09893fc2e4fd41192bf439`, local SHA-256 `ffb99fa7cbb8d4ff8ef6f27db78c7d30a30226838dc9160a02bd8986ad0894ad`. Before this registration reviewed the paper, archive documentation, study instrument, analysis code, file listing, Stata variable names and labels only.

**Why a second setting.** A participant forecasts attendance over four weeks for several per-day payment schedules before the actual assignment is revealed. Membership card arrivals produce an outcome recorded separately from the answer. The paper already compares expected and actual visits and studies information and incentives. Our narrower question is whether the forecast that matches the realized contract adds value beyond a strong history and the other hypothetical forecasts in a later wave. The preexisting member, reward, behavior, measurement process and scale differ from the household survey. This tests neither customer acquisition nor a founder's private information.

**Evidence and gaps.** Questionnaire QID105 asks for a realistic guess and the authors interpret it as the no-incentive baseline. It does not explicitly mention the control's fixed payment. QID411 and the active slider label refer to the $7 daily offer. The incentive is announced after forecasting and starts the following Monday. Fall 2015's four-week follow-ups precede spring 2016 wave 3, whose instrument reports earlier forecast errors and excludes repeat participation. Winter wave 2 will not enter learning or test scores. No independent per-answer receipt, cross-wave person key or full public tracking reconciliation is available. The spring condition adds checkout after ten minutes for incentive credit. Recorded arrivals may differ from paid days or exercise time. The information intervention changed from a historical graph to an enhanced prompt. The earlier paper's published results make this a retrospective comparison. No contemporaneous model deployment or causal interpretation.

**Frozen intake.** Apply the authors' two exclusions, retaining flag_low_wtp and flag_exclude_exog both zero. Check labels for numeric incentive 0 and 7 and their correspondence with treatment strings. Use control plus numeric 0 and a non-control, non-threshold numeric 7 separately. Require numeric 0 and the control label to match before interpreting the control, and clear evidence of a $7 per-day arm. Do not turn missing incentive into zero. Validate source fields against the printed variable labels, including the full field name visits_100days. Count missingness and ranges only. Report numbers receiving each information code. No forecast-outcome associations, performance comparisons, quota lists or effects.

For each of four cells (fall, spring crossed with control and $7 per day) require recorded outcome visits and past4 each integer 0–28 when valid, eight weekly counts previsits1–8 integer 0–7, visits_100days integer 0–100, avevisits_20wks in [0,7], matching days_0 or days_7 in [0,28]. Also count complete forecasts for 0,1,2,3,5,7,12 dollars per day. The threshold contract has a distinct self-probability question. Count spring treatment threshold80_12, percentage percent_meet_commit12 in [0,100] and prefer80contingent_to_0 equal to 1. Do not condition on preferring this incentive to a guaranteed $80. Windows in that arm all overlap, so no fitting to its outcomes will be allowed.

| Prediction | Hold iff |
|---|---|
| G1 | At least 75 eligible people in each of four focal cells. |
| G2 | At least 90% of each cell have valid history and a matched forecast. |
| G3 | At least 95% of each cell have valid recorded attendance with zero impossible nonmissing values. |
| G4 | At least 75 people pass the spring threshold preference and probability checks. |
| G5 | In each cell at least 95% of complete recent weekly sums agree with past4. |

Any unmet criterion fails. Stop the relevant branch on ambiguous exposure, broken chronology, missing required fields, a failed checksum or impossible outcomes. G1–3 and G5 are prerequisites for a fully matched learned history comparison. G4 is a separate feasibility screen. A later test requires a new registration. No unrecorded attempts to choose a favorable payment or subset.

```sh
.venv/bin/python -m scripts.six_gym
```
