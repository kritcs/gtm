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
