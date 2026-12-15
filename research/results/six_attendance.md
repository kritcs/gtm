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

## 57 · Scoring (written after the run)

Registration `a5c3220`. All G1–5 hold. Of 1,292 rows, 1,248 remain after both flags. These include 340 fall, 509 winter and 399 spring. All 413 zero-coded incentives have the control label, all 342 numeric sevens have the perday7 label and the reverse control mismatch count is zero. The two selected arms contain the following records.

| Cohort | Control | With $7 per day | No added information within these arms |
|---|---:|---:|---|
| Fall | 105 | 121 | 58 and 53 |
| Spring | 139 | 136 | 70 and 61 |

Every member of the four cells has complete history, all seven forecasts and a valid attendance count. Every four-week history matches the sum of weekly counts. In the threshold group 122 rows are labeled as receiving the contract, but one does not affirm the initial preference. The joint preference and forecast check passes for 121. Keep those 121 for a descriptive check only. The published treatment field and affirmative preference cannot verify disbursement or the precise number of credited visits. The unidentified case does not enter performance scoring.

## Registration 58 · Does asking about exactly this offer help?

**Single temporal test.** Train only on fall. No winter data in fitting, model selection or scoring. Freeze the spring check as the only later test. The two offers get separate fits. The 131 unassisted spring participants (70 in control, 61 in the daily incentive) are primary. Treat the 144 shown enhanced information as a distinct descriptive transfer diagnostic. All training people in the corresponding arm are eligible, with an indicator for viewing the historical graph. No spring recalibration. Use information available at assignment under the archive's study clock. Individual same-day order between prior-history cutoffs and forecast answers is unverified. This is not an evaluation of the effect of assigning a contract.

**Outcome.** The number of recorded visits in the experimental four weeks. Use a paired squared-error difference for prediction and actual recorded visits per slot at the top floor(N/5) for selection within arm and information condition. Equalize ties via fractional inclusion at the boundary after rounding predictions to ten decimals. At fixed quota, the expected visit count of a tie-uniform list is the sum of visits times their inclusion probabilities. Recompute quota and fractional ties for each single-person deletion. These are retrospective selection decisions with outcomes unchanged.

**Frozen controls.** Use both the prior four-week count and the raw forecast. Model H sees the eight weekly counts, four-week count, 100-day count, 20-week average, square root and zero flag for four-week count, variability across weeks, four-week change and historical graph indicator. One adds just the focal estimate relative to past4. Opposite adds the other main arm's answer in place of that estimate. Other adds the six non-focal daily forecasts relative to past4, and the nearest forecast proxy relative to past4. For the seven-dollar prediction this is linear interpolation of five- and twelve-dollar answers, (5d₅+2d₁₂)/7. For control the proxy is d₁. All adds the focal answer less the proxy. The forecast fields reflect the same person's reports. None identify a first-time membership.

Use the mean of two fixed estimators per learned policy. The first is a training-standardized linear ridge with unpenalized intercept, summed squared loss and penalty 20 on squared slopes. Predict visits minus past4 and add past4 back before clipping to [0,28]. The other predicts visits directly with 250 extremely randomized trees, all features, minimum leaf size 8, seed 58. Stop on a cohort mismatch, absent field, broken calendar or insufficient inputs. No post-test hyperparameter choice.

**Inference limits.** Give the two arms equal weight. Provide fifth percentiles of 5,000 paired participant resamples within the two spring arms (seed 5801), conditional on fixed fall fits. They describe within-spring stability only. One facility and one later wave supply no cluster-level replication. Within exact past4 counts, compute concordance on all outcome-different pairs with ties worth half. Pairs overlap and are never an independent sample.

**Different contract, separate check.** No fit or cross-fitting on the 121 spring threshold cases. Use the previously registered treatment code, initial affirmative preference and reported probability of 12 or more visits under the conditional $80. Score the authors' binary visits ≥12 proxy. Compare with a fixed exchangeable-day persistence forecast, the probability of at least 12 successes in a beta-binomial with 28 trials, a=1+past4 and b=1+28−past4. This transparent comparator ignores the incentive response and clustering by weekday. Compute within information condition and average conditions equally. Do not treat this as a matched independent trial of incentives.

| Prediction | Hold rule, otherwise fail |
|---|---|
| A1 One beats history | Unassisted One has positive MSE improvement over H and past4 in each arm and both pooled fifth percentiles positive. |
| A2 Exact answer may be redundant | Expect the following hurdle to be missed. To clear it, unassisted All must cut MSE by ≥2% vs Other and H separately in the $7 arm, improve both in control and have both pooled gain fifth percentiles strictly positive. A miss is not proof of redundancy. |
| A3 No robust shortlist gain | Expect One to miss positive per-slot gains vs H and past4 in both arms under every single-person deletion. Report other revisions separately. |
| A4 Some discrimination inside same history | Threshold raw probability gets equal-condition concordance strictly above .5 with at least 20 informative pairs per group. Otherwise fail on nonpositive advantage, unresolved on insufficient support. |
| A5 Poor probability calibration | Expect raw threshold Brier to exceed persistence Brier on average. A Brier comparison combines calibration and discrimination. |
| A6 Implementation | Data audit identical to 57 and primal vs dual ridge predictions within 1e−9 throughout. Stop on mismatch. |

No threshold count extrapolation to the daily-offer task. No claim of a founder's knowledge or an inducement effect. The [analysis script](../scripts/six_attendance.py) always computes both matched conditions, assisted diagnostics and the separate threshold comparison.

```sh
.venv/bin/python -m scripts.six_attendance
```

### 58a · Implementation failure before reading scores

The execution at `7ca8b25` reached report serialization and stopped with TypeError because a NumPy int64 is not a JSON scalar. The function had returned after fitting, but no score file or metric appeared. Keep every input, design, seed, prediction and gate. Convert NumPy scalar outputs to Python values only when encoding aggregate JSON and rerun. Check this with a synthetic integer and a nonfinite value, which must still fail.

## 58 · Scoring (written after the run)

After the reporting fix `91421d2`, the identical analysis completed in 3.51 s with about 226 MB peak. Each entry below uses the spring participants who received no added information. MSE units are visits squared. Per-slot values are visits, not proportions or causal gains.

| Rule | Control MSE | $7 MSE | Visits per control slot | Visits per $7 slot |
|---|---:|---:|---:|---:|
| Raw forecast | 59.91 | 96.59 | 12.82 | 18.75 |
| Previous four weeks | 13.16 | 117.39 | 14.71 | 15.83 |
| H history model | 12.92 | 63.21 | 14.00 | 14.33 |
| One exact answer + H | 12.21 | 58.89 | 14.57 | 15.75 |
| Opposite answer + H | 12.46 | 62.18 | 14.57 | 15.83 |
| Other six answers + H | 11.73 | 56.17 | 14.57 | 16.33 |
| All answers + H | 11.65 | 55.76 | 14.57 | 16.33 |

**A1 holds.** One improves MSE over H by .70 and 4.32, averaging 2.513 with bootstrap fifth percentile .321. Mean gains vs past4 and Opposite are 29.726 and 1.774, fifth percentiles 15.116 and .054. Mean absolute errors for H, One, Other and All are 2.899, 2.882, 2.818 and 2.813 under control and 6.425, 6.336, 6.178 and 6.116 under the $7 incentive.

**A2 holds as a prediction of a missed hurdle.** All improves over Other by .078 and .406 visits squared, only about 0.7% in each arm. Equal-arm improvement .242 with fifth percentile −.270. All over H improves by 4.357, fifth percentile 1.445. A useful first answer can coexist with little evidence that another adjacent offer question is worth asking. This does not measure the effect of actually shortening the questionnaire.

**A3 holds.** The lists have 14 and 12 slots. One improves visits per slot over H by .994 on average but loses .113 to past4. Worst single-person deletion gains over H are zero in both arms, and against past4 they are −.487 and −1.50. All vs Other changes visit yield by zero in both arms. That is a statement about totals, not identical membership. Raw vs past4 has mean MSE gain −12.977 but +.512 visits per slot. Within exactly matched past4 groups, raw forecasts have concordance .519 over 157 outcome-different pairs and .601 over 114. The same people can appear repeatedly.

**Enhanced-information sensitivity.** With 69 and 75 spring participants, H vs One MSE is 14.019 vs 13.598 in control and 51.864 vs 50.009 at $7. Equal-arm improvement 1.138 with fifth percentile −.655. All vs Other worsens MSE by .310 and loses .467 visits per slot. One loses .072 visits per slot to H on average. A changed intervention and small sample preclude an inference about prompting.

**A4 holds narrowly. A5 fails.** Of 61 unassisted and 60 assisted threshold participants, 33 and 35 meet the recorded proxy. Within equal past4, concordances are .636 across 59 informative pairs and .425 across 60, mean .530. The sign reverses with information condition. Raw vs persistence Brier is .273 vs .357 and .328 vs .405. Yet at twelve slots each, raw expected success rates are .750 and .625, below .833 in each persistence list. Fractional ties explain noninteger expected totals. The persistence model omits incentives and is not a strong calibrated competitor.

**A6 holds.** The structural audit reproduced and the largest ridge discrepancy was 3.20 × 10⁻¹⁴. All outcomes come from one facility with one later wave. We have evidence on participants forecasting their own behavior. No independent expert has yet forecast another person's first purchase.
