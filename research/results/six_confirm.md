# One reserved time check

[Population, measurements and rules 50–53](six_purchase.md) · [transfer and trust 54–55b](six_transfer.md) · [terms](https://www.newyorkfed.org/privacy/termsofuse)

> Source: Survey of Consumer Expectations, © 2013-26 Federal Reserve Bank of New York (FRBNY). The SCE data are available without charge at [www.newyorkfed.org](https://www.newyorkfed.org/microeconomics/sce) and may be used subject to license terms posted there. FRBNY disclaims any responsibility or legal liability for this analysis and interpretation of Survey of Consumer Expectations data.

## Registration 56 · Will the selective update generalize?

**Single primary question.** Can the Individual revision from 52 use the correct focal purchase answer to improve upon a rich incumbent despite arbitrary missing reports? We chose this question after seeing all development results through 55b. Registration 50 checked roster structure across the release. The 2024 report values have not been used for predictive performance or fitting. These are later dates from the same study. They cannot supply independent transactions or an independent study population.

**Time and data.** Freeze the code and definitions in 53. Score December 2023, April and August 2024 forecasts against April, August and December 2024 reports. At each origin use only strictly earlier matured outcomes for training and adaptation. Thus a previously evaluated report can enter a later fit only after a full wave gap. Keep the same date-specific recent-nonbuyer lists, all nonresponders, histories, prior-core and pre-forecast fields, per-category models, tie priorities, thresholds and matched swaps. Require all 18 cells, complete input checks, both arithmetic audits and no model convergence failures. No parameter or sample changes in response to scoring.

**Attribution.** Within each cell compare Individual with the original B list and a second revision starting from precisely the same B. In the second, substitute the matched exchanged answer only in F's purchase prediction and hold the predicted response r fixed at its original value. This tests correct assignment through the purchase model even when r may still carry the original answer. Also check analytically and in code that keeping p=B while changing r alone cannot cause a move. For every incumbent j and outsider i, rᵢ Bᵢ ≤ Bᵢ ≤ Bⱼ ≤ 1−rⱼ(1−Bⱼ). Ties stay with the incumbent. This narrow invariance is not evidence that response predictions never matter.

For each comparison compute bounds directly on the two lists' differing names with common outcome completions. First average contrasts per slot equally over categories and then dates. Report each date and the smallest lower endpoint after deleting one date from the summary, without refitting. Three-wave block draws on three dates would duplicate the sample mean. Ignore the inherited block percentiles for the entire time check. No population inference.

| Test | Frozen decision |
|---|---|
| **C1 Primary** | Hold if Individual replaces ≥5% of B slots and both direct lower endpoints, vs B and vs the matched revision, stay strictly positive after deleting any one date. Fail on a nonpositive pooled upper for either comparison or less than 5% turnover vs B. Otherwise unresolved. No substitute primary. |
| C2 Personalization | Expect no clear superiority. Hold this negative prediction if the minimum deletion lower is nonpositive vs Simple or the same-count F revision. Claim personalization only on strict wins against both. Also report Individual vs direct Raw and full F. |
| C3 Calibration vs ranking | Hold if rich F improves Brier over rich B among responders after every single-date deletion, while mean yield lower vs Raw is nonpositive. |
| C4 No target-category supervision | Using 54a, Simple vs B has ≥5% changed slots and a strictly positive deletion minimum lower yield. Fail on lower turnover or nonpositive pooled upper, else unresolved. Also report F vs B, Raw, Only and Exchange without model changes. |
| C5 Local refitting | Under corrected uniform adaptation, equal weight to 5, 10 and 20 labels. Free has negative observed Brier gain vs Static in both correct and exchanged conditions. |
| C6 Reliance | Under 55, the primary evidence mixture beats sharing paired weights and swapping the weights in mean observed Brier, yet fails to improve mean Brier against the best constant hindsight weight. |
| C7 Shrinkage | Under 55b the pooled sharp lower endpoint vs half blend is nonpositive. Report both condition-specific Brier and yield diagnostics, including harm. |
| C8 Audit | In addition to earlier ingestion, solver, poison and replay gates, an independent exchange-prefix calculation matches both primary comparisons in known net, lower, upper, turnover and worst deletion lower to 1e−10 on the same prediction file. Stop the relevant claim on disagreement. |

The secondary predictions fail if not met unless marked unresolved above. Use fixed code from 54a, 55 and 55b with the new clock. As before each uses a separate source partition, with one quarter of the people allocated to test. These samples need not match the larger rich-control study. Stop a branch if any fold at any origin lacks 20 observed support people, without substituting another date. Independent replays verify arithmetic conditional on predictions, not the truth of the labels or validity of the fitted models. The run is reproducible after 50's intake with the listed inputs, version pins and two-thread limits. Do not tune on these outcomes.

```sh
PYTHONPATH=runs/six/lib .venv/bin/python -m scripts.six_confirm
```

## 56 · Scoring (written after the run)

Frozen in `009f640`. **C1 unresolved.** All 18 cells ran. The richer lists cover 4,838 eligible person-category pairs from 999 entrants. There are 3,944 observed outcomes including 451 positives and 476 allocated slots. Changing the shortlist promoted 22 known positives and displaced 17. Seventeen promoted outcomes and nine displaced outcomes are unknown. Counting raw slots without equal weighting, the difference could be as low as −4 or as high as +22 hits. The primary averages below weight cells equally, so they differ slightly from dividing totals by 476.

| Individual compared with | Changed | Known net per 100 | Missing-report range per 100 | Worst deletion lower | Empty comparisons |
|---|---:|---:|---:|---:|---:|
| Rich B | 16.02% | +1.06 | −.88 to +4.59 | −1.10 | 1 |
| Matched exchange revision | 21.30% | +2.02 | −.94 to +6.41 | −1.41 | 1 |
| Simple | 8.89% | −.78 | −2.73 to +2.90 | −2.77 | 2 |
| Equal-count F revision | 7.63% | −1.27 | −3.02 to +1.99 | −3.18 | 2 |
| Raw | 60.31% | −2.78 | −17.89 to +10.80 | −18.58 | 0 |
| Full F | 44.77% | −3.70 | −14.83 to +7.35 | −15.64 | 0 |

| Reference | Dec 2023 range | Apr 2024 range | Aug 2024 range | Empty cells by date |
|---|---:|---:|---:|---|
| Rich B | −1.45 to +1.87 | −.75 to +6.03 | −.45 to +5.89 | 1, 0, 0 |
| Exchange revision | −.51 to +4.82 | −2.32 to +5.45 | 0 to +8.96 | 1, 0, 0 |
| Simple | −2.65 to +1.26 | −2.69 to +5.46 | −2.84 to +1.99 | 1, 0, 1 |
| Equal-count F | −2.70 to +.62 | −2.69 to +4.79 | −3.66 to +.56 | 1, 0, 1 |
| Raw | −18.54 to +15.13 | −16.50 to +8.15 | −18.63 to +9.12 | 0, 0, 0 |
| Full F | −14.13 to +8.45 | −17.15 to +6.26 | −13.22 to +8.30 | 0, 0, 0 |

Relative to the exchange revision, the totals are 27 promoted and 18 displaced known positives with 21 and 14 unknowns respectively. **C2 holds** as a prediction of insufficient evidence. The primary outcome gives no reason to prefer the response-aware revision. **C3 holds.** Observed Brier for H, B, F, Raw, exchange and Bit is .097819, .097035, .093677, .114242, .100470 and .094633. F's .003358 improvement over B survives every date deletion (minimum .002668). It improves .006792 over exchange. But F−B yield spans −8.23 to +19.43 per 100, and F−Raw spans −5.37 to +5.76. Shelf these list policies pending independent outcomes.

### Secondary transfer and trust

**C4 unresolved.** The separate zero-label test has 1,215 eligible person-category pairs, 1,011 observed reports, 100 positives, 113 slots and 31–67 support people per cell. F gains .007258, .012902, .016814 and .000211 in observed Brier over B, Exchange, Raw and Only respectively. Per 100 slots those bounds are [−14.44,+23.34], [−1.72,+22.68], [−1.11,+1.11] and [−2.22,+1.11]. Simple vs B changes 17.25%, with interval [+.88,+7.24] but a worst deletion lower of −.91. The registered stability requirement matters. Simple vs its exchanged counterpart spans −.74 to +11.65.

**C5 holds.** Free refitting loses .008651 and .006223 observed Brier vs the corresponding frozen score for correct and exchanged inputs. The respective yield intervals are [−1.39,+1.70] and [−1.23,+3.91]. This replicates a specific harm from refitting multiple coefficients with 5–20 outcomes.

**C6 fails in an encouraging direction.** The likelihood mixture beats shared and swapped weights by .000587 and .001690, and this time also beats the best constant (.55389) by .000598 in observed Brier. Overall mixture risk .088476 vs .089075. Its weights average .658 and .492 on correct and exchanged inputs. Gain over the free refit .007016. Under correct assignment always F still wins by .000408, and under exchange always B wins by .001060. Its separate mean ranges against an equal blend are [−.87,+1.39] and [+.75,+2.74] per 100. A modest win in a 50/50 artificial stress test does not describe any real mixture of advisers. The advantage over every constant was absent in development.

**C7 fails, also in a favorable direction on the pooled test.** The half step beats the fixed half blend by .000443 in Brier and has a pooled sharp gain of +.15 to +1.21 per 100 slots. Separate ranges are [−.18,+1.21] with correct answers and [+.48,+1.21] after exchange. With correct answers it still loses .000917 Brier to using F. With exchanged answers it loses .000904 to B. There is no resolved decision advantage under both conditions. The two conditions reuse the same 113 slots. Do not extrapolate this to new advisers or companies.

**C8 holds.** The 38 policy metrics, 30 update metrics and ten primary comparisons agree within 1.12 × 10⁻¹⁶, 4.45 × 10⁻¹⁶ and 2.78 × 10⁻¹⁷ respectively. Maximum local fit check 8.69 × 10⁻¹². Mixture and half-step arithmetic errors at most 3.34 × 10⁻¹⁶. Total runtime 119.60 s, peak about 326 MB. The explicit CSV parsing precision produced the same pandas deprecation warning. No model refits, extra holdout searches or rule changes after seeing these results.
