# What does the exact purchase question add?

[Six-hour plan and intake registration](six_hours.md) · [NY Fed data bank](https://www.newyorkfed.org/microeconomics/databank) · [license](https://www.newyorkfed.org/privacy/termsofuse) · [survey FAQ](https://www.newyorkfed.org/microeconomics/sce/sce-faq)

> Source: Survey of Consumer Expectations, © 2013-26 Federal Reserve Bank of New York (FRBNY). The SCE data are available without charge at [www.newyorkfed.org](https://www.newyorkfed.org/microeconomics/sce) and may be used subject to license terms posted there. FRBNY disclaims any responsibility or legal liability for this analysis and interpretation of Survey of Consumer Expectations data.

## 50 · Scoring (written after the run)

| Intake check | Observed | Decision |
|---|---|---|
| S1 Same-month core linkage | 28,319 / 28,319 | Holds |
| S2 Higher next-wave return in panel months 2 through 8 than 9 through 12 | 15,105 / 18,246 vs 283 / 8,900 | Holds |
| S3 At least 70% for the earlier group | 82.8% | Holds |
| S4 At least 90% have seven forecasts | 25,220 / 28,319 or 89.1% | Fails |
| S5 Two independent implementations agree | Identical keys, spans and content digest | Holds |

Core covers 189,827 rows, 24,977 respondents, June 2013 to January 2026. Spending covers 12,643 respondents at 26 consecutive four-month waves from August 2016 to December 2024. The workbook notice year is later than its final observation. Two separate readers using openpyxl and workbook XML returned SHA-256 `4da8ae8b8d7bf852f3d6c015585226c9eadd4eabee042af40e18ebe8b052a6a0` on ordered input records. All nine checklist columns are binary without blanks. An all-zero or contradictory checklist will still be treated as unknown. Calendar month since entry agrees with the tenure field on 23,036 of 28,319 records. 288 calendar ages exceed twelve. The calendar proxy predicts eligibility imperfectly. It cannot certify future response. Restricting to complete forecasts also limits whom these results describe.

## Registration 51 · Development period

**Risk.** Separate an intent association, already known, from a practical selection decision. No transactions, causal effect of asking, cold company, expert-only knowledge, contact or revenue can be inferred here. The use case is choosing a list under unchanged survey conditions. The [questionnaire](https://www.newyorkfed.org/medialibrary/media/research/microeconomics/interactive/downloads/sce_household-spending-questionnaire.pdf) asks about the household, so a hit means the respondent later reports a purchase by their household. Survey waves can overlap or miss time at the interview boundaries. Public release lags rule out a real-time public forecast. The retrospective design assumes internal access to earlier completed waves.

**Population.** Only the first spending row per respondent in the pinned intake can enter, even when it is unusable. Panel month 2 through 8. Require all seven numeric forecasts in [0,100] and an answered checklist. At least one of the nine options must be checked. Option 8 (none) must stand alone. Option 7 denotes other and option 9 housing. Focal categories 1–6 are appliances, electronics, furniture, home improvements or repairs, vehicles, and travel. For each, exclude anyone reporting that category in the previous four months. This leaves recent nonbuyers, with no claim of lifetime novelty. Predict the corresponding checklist flag at exactly the next scheduled wave, missing if absent or invalid. Record attrition in the private audit by wave, with exclusive picks and missing outcomes by policy and cell. No income or personal demographics in this first comparison.

**Clock.** Development origins April 2019 through August 2023, all 14 dates. Train separately by category and origin, expanding from August 2016, using only eligible respondents with valid outcomes strictly before the origin. Never use a same-wave outcome to fit. Every forecast is for a distinct person from training. No information after December 2023 enters this development study. Stop on malformed data, missing cells, fewer than 100 training people, one-class labels, no test respondents with reports, a zero quota or inconsistent chronology. Predictive scores on 2024 reports remain reserved. The structural release audit in 50 used the whole file.

**Controls.** H sees all nine prior checklist flags, count in categories 1–6, entry age in months, season and linear time. B adds the six other forecast percentages as fractions plus their mean, spread, maximum and counts of zero, one, and numbers divisible by ten percentage points. F adds only the correct focal answer, its endpoint flags and logit clipped at .01 and .99. Raw ranks and scores the answer itself. Bit adds to B a single indicator for reaching a category threshold. Choose the largest observed cutoff minimizing absolute deviation from 10% above or at the cutoff in strictly earlier eligible rosters, including nonreturners. Apply it to training and current records. It is a retrospective compression test. We do not know what anyone would say to a direct yes/no question.

Each learned arm averages a standardized logistic ridge (C=.1) and shallow histogram boosting (50 iterations, seven leaves, minimum 35, step .08, L2=5, seed 50). No tuning. Swap uses F unchanged after exchanging only its focal input within wave and category. Pair greedily by smallest maximum fraction of two calipers, .30 on B log odds and .10 on other-answer mean. Hash order breaks ties and singletons stay. This tests dependence on correct assignment. It is not a randomization test.

**Value.** For every wave and category keep floor(N/10) names, before observing follow-up. Larger forecast wins, ties by ascending SHA-256 of decimal respondent code. A hit means one selected positive. Primary means weight each category within each wave equally, likewise waves. Observed Brier improvement is reference minus proposed squared loss among known outcomes. Separately, if D is observed promoted hits less observed displaced hits, M and L are numbers of missing promoted and displaced, the interval for additional hits per slot is [(D−L)/k, (D+M)/k]. Both endpoints are attainable with arbitrary missing binary reports and the fits frozen. D/k alone omits contributions from missing cases. Report turnover, both missing masses and Brier. Combine signed coefficients across policies before bounding the 80% margin. As a stability check record minimum leave-one-wave estimates and fifth percentiles of 5,000 circular moving-block means of length-three blocks (seed 5101), keeping all categories together. These diagnostics do not supply population or selection-adjusted inference.

**Different question.** On the same entrants before excluding recent purchasers, keep the full six-column block. Fit B and predict focal intent from B's features with the analogous regression ensemble (ridge penalty 10). Fit both on earlier matured responders. For X = forecast minus predicted forecast and R = purchase minus B, average the product of their two-household, two-category differences over all rectangles. This cancels additive household and category shifts within each wave. For n households and six categories the coefficient on each outcome is 4 times the double-centered X divided by 5(n−1). Bound unknowns by coefficient sign and also report the observed-respondent rectangle average. Equal wave weighting. This is a scale-dependent association diagnostic. It cannot rule out correlated reporting errors specific to the person and category.

| Prediction | Hold rule |
|---|---|
| P1 Observed probability improvement | F beats H, B and Swap on observed Brier, all three fifth percentiles strictly positive. Otherwise fails. |
| P2 Actionable gain | F beats H, B and Swap on per-slot value, all three lower endpoints and their fifth percentiles strictly positive. Fails if any mean upper endpoint is nonpositive, otherwise unresolved when short of hold. |
| P3 Adding calibration and context beats Raw on observed Brier but leaves selection advantage unestablished | Brier gain fifth percentile positive and mean yield lower endpoint at most zero. Otherwise fails. This is a prediction about evidence quality, never proof of equivalence. |
| P4 One focal bit retains at least 80% of additional shortlist yield | Lower endpoints of F−B and (Bit−B)−.8(F−B) both positive. Fails if either upper endpoint is nonpositive, otherwise unresolved. |
| P5 Alignment survives household and category main effects | Mean crossed lower endpoint positive. Fails if mean upper endpoint nonpositive, otherwise unresolved. |
| P6 Arithmetic | Independent replay agrees on all shared counts exactly and all shared metrics to 1e−10. Any discrepancy stops the corresponding numerical claim. |

Development results inform one later time check, never a post hoc redefinition of this test. The independent replay initially assumed a common set of people across categories. Corrected before scoring to allow different recent-nonbuyer rosters and require six nonempty categories. Tests with synthetic data check that changing follow-up cannot change rankings. All scoring is local. Use from research/ with OMP, OpenBLAS and Accelerate limited to two threads.

```sh
.venv/bin/python -m scripts.six_purchase
.venv/bin/python scripts/six_policy_replay.py runs/six/purchase_dev.csv >runs/six/replay_dev.json
.venv/bin/python -m scripts.six_compare purchase_dev replay_dev
```

## 51 · Scoring (written after the run)

Registration `4964667`. Of 6,446 first appearances in 14 evaluation waves, 107 fall outside the panel window, two have an invalid origin checklist and 802 lack complete forecasts. That leaves 5,535 entrants before category-specific exclusions. Next-wave reports are available for 4,523. Another 1,008 are absent and four have an invalid follow-up checklist. Across six recent-nonbuyer sets, 22,012 of 26,918 person-category decisions have known outcomes, with 2,662 reported positives. Every policy allocates 2,657 slots. These are repeated categories per person, never 26,918 independent participants.

| Proposed vs reference | Observed Brier gain | Known net per 100 slots | All-completion range per 100 | Slots changed |
|---|---:|---:|---:|---:|
| F vs H | .00665 | +10.95 | −2.30 to +25.87 | 77.8% |
| F vs B | .00601 | +9.26 | −2.76 to +21.71 | 67.2% |
| F vs matched exchange | .01136 | +12.14 | −1.17 to +26.42 | 75.2% |
| F vs Raw | .02302 | −0.08 | −5.13 to +3.90 | 24.1% |
| F vs Bit | .00255 | +0.72 | −4.40 to +5.68 | 25.9% |
| Bit vs B | .00346 | +8.53 | −2.19 to +19.86 | 61.0% |
| Raw vs B | −.01701 | +9.33 | −4.07 to +24.25 | 78.0% |

**P1 holds.** Brier is .10061 with the exact forecast, .10726 with history, .10662 with the other answers, .11197 after matching and exchange, .12363 for Raw and .10316 for Bit. Fifth percentiles for gains over H, B and exchange are .00601, .00541 and .01000. Pairing covers 97.7%, changing the actual value for 63.8%. Better observed forecasting is credible within this cohort.

**P2 unresolved.** All three ranges cross zero. Relative to B there are 12.46 missing promotions and 12.02 missing displacements per 100 slots. Treating all missing outcomes as negatives would show +9.26. Someone taking that point as the guaranteed benefit could be wrong even about the sign.

**P3 holds.** Fifth percentile observed Brier gain over Raw is .02052, but the decision advantage is unidentified. Calibration and context did not establish better selection. **P4 unresolved.** The average high flag rate is 9.1%. The strict 80% retention margin spans −4.98 to +7.49 per 100 slots. **P5 unresolved.** Observed-only crossed product .07728 in fraction-squared units. The full range is −.00354 to +.13106. Each category's controls use forecasts that appear as focal answers in other columns. This is a residual diagnostic on a broader roster.

**P6 holds.** A separate standard-library implementation recovered all five aggregate counts and 38 shared metrics from 84 decision cells. Largest absolute discrepancy 1.11 × 10⁻¹⁶. This checks the decision arithmetic given the scores. It does not validate the inputs, model fitting, block statistics or crossed diagnostic. No time window failed. Primary runtime 33.3 s and peak memory about 251 MB.

## Registration 52 · Can a smaller revision withstand missing reports?

**Development only.** This idea arose after seeing 51's ambiguity. Reuse those cases, predictions, outcomes, training clocks, weighting and block diagnostics. No use of the reserved period. Test decisions relative to three existing lists, B (primary), H and Raw. Treat B as a proxy for an incumbent that already saw the other answers. Every survey participant actually received all questions.

**Decision rule.** R denotes a usable report, Y the later binary report. Given all decision information, let L = Pr(R=1,Y=1) and U = 1−Pr(R=1,Y=0). Missing Y is unrestricted. For any proposed list the least expected gain over a fixed incumbent is the sum of L on promotions minus U on displacements. To attain it, fill all missing insiders with ones and missing outsiders with zeroes. This same joint completion works for every proposed list. It preserves the observed law even if people are dependent. The choice has no effect on reports by assumption.

Consequently score incumbent names by U and all other names by L. Take the top k, keeping incumbents first on ties then the usual hash. This maximizes the lower bound because the subtracted sum of incumbent U is constant. Equivalently promote the largest outsider L against the smallest insider U until the next difference is nonpositive. Randomization cannot beat this deterministic optimum. Ranking everybody by L maximizes a different objective. With one incumbent [0.1, 0.9] and an outsider [0.6, 0.6], the latter policy can lose 0.3 in expectation. The relative rule stays.

**Where guarantees end.** If all estimated endpoints are within ε of the true ones, the error for m moves is at most 2mε/k per slot, including for the chosen list. Requiring every gap to exceed 2ε would suffice for nonnegative conditional expected improvement on that event. We have no such simultaneous error band or stability assumption here. Our fitted scores may be wrong. We evaluate actual worst completions on later reports, holding fitted decisions fixed. This gives a finite-sample result only for those rosters.

**Precedents.** Worst-case improvement over an incumbent under partial identification appears in [Ben-Michael et al., §3](https://imai.sites.fas.harvard.edu/research/files/safe.pdf#page=4). [Guerdan et al., Definition 4.2](https://openreview.net/pdf?id=HrzQZXzrN2#page=4) study direct differences under selective labels. See also [Kallus and Zhou](https://proceedings.neurips.cc/paper/2018/file/3a09a524440d44d7f19870070a5ad42f-Paper.pdf). Sorting is an elementary consequence of this objective. The empirical question is whether the particular revision works with real forecasts and missing reports. We claim no priority for the objective or the sorting rule.

**Policies.** Use the original F model for report probability p among responders. Use all earlier matured eligible rows including nonreturners to predict r, probability of usable follow-up, from the F features and learner. Estimate L=rp and U=1−r(1−p). Call this Individual (code `safe`). Simple uses one common r, the earlier eligible response rate in that category. Then change names only if their predicted purchase probability gap exceeds (1−r)/r. The simple rule is a useful way to avoid a second model. Stop on a response model with insufficient support. Equal capacities and original tie ordering throughout.

Compare dropping all caution (F), maximizing individual L alone, and forcing exactly the same number of changes as Individual using only F ranks. Also run Simple replacing F with the matched exchange or the threshold-bit model. For every policy show relative gain with unknown reports bounded jointly. For direct policy differences recompute bounds on the symmetric difference of the actual lists. Never subtract endpoints for two unrelated worst cases.

| Prediction | Decision |
|---|---|
| U1 Individual and Simple both improve over B | Hold if both mean lower endpoints and both lower endpoint block fifth percentiles are positive and each changes ≥5% of slots. Fail for any nonpositive mean upper or below-minimum churn, otherwise unresolved. |
| U2 Individual will not establish value over simple caution or matching its change count | Hold if neither direct mean lower endpoint is positive. Otherwise fail. This is an evidence threshold, not an equivalence claim. |
| U3 Individual and Simple will not establish robust superiority over the already informed Raw incumbent | Hold if neither mean lower endpoint is positive. Otherwise fail. No action counts as no improvement. |
| U4 Simple needs the correct person's forecast | Hold if Simple vs its exchange version using B has a strictly positive mean lower endpoint. Nonpositive upper fails, otherwise unresolved. |
| U5 Independent exchange replay | Require six pairs of policy vs incumbent aggregate counts exactly and 30 scalar metrics within 1e−10. Stop on disagreement. |

Show descriptive absolute-pessimism and bit controls even on failure. The independent scorer uses the two sorted lists and strict positive prefix. This study cannot change P2's inconclusive result about wholesale replacement.

```sh
.venv/bin/python -m scripts.six_update
.venv/bin/python scripts/six_update_check.py runs/six/revision_dev.csv >runs/six/revision_dev_check.json
.venv/bin/python -m scripts.six_compare_update revision_dev
```

## 52 · Scoring (written after the run)

Registered in `0540adc`. The rows below use equal weights over 84 wave-category decisions. The two comparison lists always have the same size. A known contribution is not a complete-case rate.

| Revision vs B | Slots changed | Known net per 100 | Worst to best net per 100 | Fifth percentile of lower bound |
|---|---:|---:|---:|---:|
| Individual | 16.68% | +4.28 | +1.57 to +7.01 | +.87 |
| Simple | 15.38% | +4.17 | +1.49 to +6.92 | +.65 |
| Same number as Individual, chosen by F | 16.68% | +4.05 | +1.32 to +7.01 | +.56 |
| Full replacement under F | 67.16% | +9.26 | −2.76 to +21.71 | −5.39 |
| Rank everyone by L | 68.52% | +8.84 | −3.37 to +21.42 | −6.17 |
| Simple using exchanged input | 15.95% | −.44 | −3.47 to +2.51 | −4.11 |
| Simple using the bit | 7.39% | +1.97 | +.70 to +3.18 | −.10 |

**U1 holds in development.** Individual and Simple made 413 and 386 changes. They left the whole list untouched in 7 and 18 of 84 cells. Even the least favorable single-wave deletions had lower endpoints of +1.36 and +1.28 per 100. Relative to H the ranges are [+1.70,+9.86] and [+1.84,+9.89]. Both methods sacrifice known net hits to reduce exposure to missing outcomes.

**U2 holds.** Individual vs Simple spans −1.29 to +1.46 and vs the equal-count rule spans −.85 to +1.10 per 100. Individual vs F spans −14.71 to +4.33 and vs ranking by L spans −14.44 to +4.97. Individual response predictions have Brier .14796 vs .14782 with a single historical rate. A smaller amount of change explains much of what we can certify. We have no basis to prefer predicting each person's return.

**U3 holds.** When the incumbent already ranks by raw probabilities the two updates change just one and two selections in total. Their ranges are [−.031,0] and [−.065,0] per 100. There is no evidence to replace Raw. **U4 holds narrowly.** Simple vs the same algorithm with the matched answer gives [+.29,+9.07] per 100, fifth percentile −.82, worst single-wave deletion −.04. This is sensitive to the time sample. Simple vs the bit is [−.06,+4.59]. **U5 holds.** Six empty-cell counts match, all 30 metrics within 8.89 × 10⁻¹⁶. Runtime 9.45 s, peak about 280 MB. pandas warns that the explicit CSV round-trip precision parameter is deprecated. We retained it for consistent numeric input and checked the export independently.

**Interpretation.** This demonstrates how a robust gain *relative to B* can coexist with unresolved value for a larger change. It does not prove the conservative rule realizes more actual hits than F. Development results generated this idea. A richer incumbent and an unopened period are the next hurdles.

## Registration 53 · Stronger household controls

**Development only.** Freeze 51–52 again on identical rows and outcomes but expand all learned models' history. Use earlier entry data and preceding questions from the same interview. No future demographic fill. Headers were checked without opening respondent values for the added controls. [Core questionnaire pp. 27–35](https://www.newyorkfed.org/medialibrary/interactives/sce/sce/downloads/data/frbny-sce-survey-core-module-public-questionnaire.pdf#page=27) · [spending questionnaire p. 1](https://www.newyorkfed.org/medialibrary/media/research/microeconomics/interactive/downloads/sce_household-spending-questionnaire.pdf#page=1).

Use the earliest strictly earlier core response only. Add Q32 integer age 18–100 grouped in decades, Q36 education flags for 1–2, 3–4, 5–8 or 9, Q43 housing flags 1, 2 or 3, Q47 income band 1–11, count of all strictly earlier core months, plus origin spending change QSP1 sign (1 positive, 2 negative) times log(1+QSP2) for finite nonnegative magnitudes. Unknown, absent or out-of-range values become zero with explicit missing flags by block. Do not use a supplement completion day inferred from a core day. Keep all interviews and features private.

W1 holds only if all prior-core links succeed and each of four demographic blocks and combined growth is valid for at least 70% of the combined training and evaluation rosters. Stop on failure, repeated keys, bad pins or different row order. W2 holds if expanded B has lower mean observed Brier than original B. W3 holds if F beats expanded B on observed Brier with a positive fifth percentile. W4 holds if Simple's mean lower endpoint vs expanded B and its block fifth percentile are positive with at least 5% change. Fail W4 if mean upper is nonpositive or change below 5%, else unresolved. W5 holds if Simple vs Raw has nonpositive mean lower endpoint. W6 requires both replay checks from 51 and 52. Other predictions fail if not met. Report controls including swap, one bit and Individual as diagnostics, using the same mean and missingness bounds as before. Stronger inputs are not guaranteed to improve a fixed algorithm.

```sh
PYTHONPATH=runs/six/lib .venv/bin/python -m scripts.six_wide
.venv/bin/python scripts/six_policy_replay.py runs/six/wide_dev.csv >runs/six/wide_check_dev.json
.venv/bin/python -m scripts.six_compare wide_dev wide_check_dev
.venv/bin/python scripts/six_update_check.py runs/six/wide_revision_dev.csv >runs/six/wide_revision_dev_check.json
.venv/bin/python -m scripts.six_compare_update wide_revision_dev
```

## 53 · Scoring (written after the run)

Registered in `852c89f`. **W1 holds.** All 9,623 combined eligible entrants link to earlier core records. Valid entry fields number 9,620 each for age, education and housing and 9,542 for income. Growth is valid for 9,617. Two reported ages fall outside our rule. The analysis retains missing flags.

**W2 and W3 hold.** Richer B lowers observed Brier from .10662 to .10529. Richer H, F, matched exchange, Bit and Raw score .10558, .10036, .11009, .10235 and .12363. F gains .00493 over B with fifth percentile .00438. F's range relative to Raw is −5.71 to +5.14 per 100. The incremental probability result survives a stronger baseline.

| Revision vs richer B | Changed | Known net per 100 | Worst to best per 100 | Fifth percentile of lower |
|---|---:|---:|---:|---:|
| Full F | 60.74% | +7.55 | −3.64 to +19.19 | −5.69 |
| Individual | 14.35% | +2.96 | +1.42 to +5.31 | +.69 |
| Simple | 11.21% | +2.74 | +.21 to +4.80 | −.47 |
| Same change count as Individual by F rank | 14.35% | +3.39 | +.75 to +5.90 | −.13 |
| Rank by L | 62.04% | +7.69 | −4.62 to +18.44 | −6.61 |
| Simple with exchanged answer | 11.94% | −.81 | −3.26 to +1.68 | −3.83 |
| Simple with the bit | 4.14% | +.70 | −.10 to +1.31 | −.54 |

**W4 unresolved.** The simpler revision now has a positive lower endpoint but misses the time stability gate. Its worst wave deletion is −.03 per 100. Simple vs its exchange version spans −.24 to +6.82. Individual's own lower endpoint is more stable (least favorable deletion +.98). Its model predicts follow-up with Brier .14205 vs .14782 using a constant. Yet the direct Individual vs Simple range still includes zero [−.51,+2.24], as does Individual vs matched change count [−1.27,+1.35]. Individual vs F spans −13.92 to +5.11. **W5 holds.** Simple vs Raw changes .76% and spans −.13 to +.29. Avoid asserting any ranking advantage over an informed incumbent.

**W6 holds.** Same 84 cells and 2,657 slots. Replay errors at most 2.23 × 10⁻¹⁶ and 8.89 × 10⁻¹⁶. Primary execution took 148.02 s and about 311 MB peak. A local console preview terminated on a closed pipe after its requested first lines. Both completed JSON reports and the replay results were already on disk. No data rerun.

The individual-response result here is a diagnostic chosen for further evaluation after observing development outcomes. Both revisions will travel to the reserved dates. Neither has earned a method superiority claim.
