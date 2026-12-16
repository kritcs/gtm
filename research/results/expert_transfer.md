# Does expert advice improve who gets selected?

[Plan](../docs/expert-transfer-plan.md) · 16 December 2026 KST · New archive

## Registration 64 · Verify the forecast panel before measuring performance

**Choice.** Use the [ForecastBench public archive](https://www.forecastbench.org/datasets/) July 21, 2024 round, the only published human prediction folder at screening. A later question set alone is insufficient. Unlike the court, this provides explicit probabilities. Use **dataset questions at one fixed 90-day horizon**, October 19, 2024, so the endpoint follows the common deadline and later horizons cannot count the same series again. Exclude prediction markets entirely. Their settlement clock, market visibility and interim resolution proxies pose different problems. The [methods paper §§3–4 and App. I](https://arxiv.org/pdf/2409.19839#page=7) describes 39 experienced generalists who could discuss questions and make additional forecasts. Treat their median as one panel. The general public panel received a different survey. Question sources can be correlated. The [baseline definitions](https://github.com/forecastingresearch/forecastbench/wiki/Changelog) and missing-data treatment have changed. Compare published forecast vintages directly, without leaderboard scores or question fixed effects.

**Limits.** These are forecasts of series, not customer outcomes. There are no independent per-answer timestamps here. The deadline and question freeze are archive fields. Published results on the benchmark exist, including the original human comparison. Forecasts can exploit trends or underlying data already visible. Later revisions can change targets. With a single panel, no strictly earlier in-panel labels exist for a local trust fit. Restrict this test to zero new labels and avoid learning from another horizon of these questions.

**Before registration.** Reviewed prior work, archive paths, input hashes, field names, date formats, one question template and a few metadata types. No local performance, correlation or outcome-value screen. The GitHub raw public-survey path returned a Git LFS pointer. Use the corresponding public media download for the actual file. Use the official processed download for policy inputs and an independent comparison to the raw medians. Publish no forecasts, identifiers, event rows or rationales.

**Roster.** Include every human question listing the exact target date. Require distinct source and ID keys, a freeze strictly before the deadline and no combinations. Use the raw median of forecasts with the same source, ID and date separately for both human groups. Verify within-cell panelist uniqueness and answer range. Check the processed human files for equivalent values within 0.00001 and note rounding or imputation. Compare against the prespecified ForecastBench median model crowd with news, plus the published naive forecaster as a sensitivity. Require exact source, ID and first ten date characters and no direction combinations. Accept resolved binary labels only from the separate resolution file. Compare them with processed resolution fields. Preserve unresolved or disputed labels as unknown. No association tests. Record the number of questions unavailable for each arm before any exclusions.

| Prediction | Hold iff |
|---|---|
| A1 | At least 75 questions in the dated roster, 3 distinct sources and no duplicate question keys, invalid dates or combinations. |
| A2 | Every question has at least three distinct expert and three public answers and no duplicate or invalid ballots. |
| A3 | Processed expert and public medians agree on every question within tolerance, with no missing, duplicate or imputed entries. |
| A4 | At least 90% of questions have one genuine crowd model score and one genuine naive forecast each. |
| A5 | At least 90% of eligible questions have an unambiguous binary resolution and no binary disagreements across files. |

All must hold for the planned comparison as written. Report failures before any technical correction. Do not drop a source, change horizon or select a stronger or weaker forecaster based on its score. After publishing run `.venv/bin/python -m scripts.panel_intake` from research/. [Input hashes and reader](../scripts/panel_intake.py).

## 64 · Scoring (written after the run)

**Stop.** The original intake at `63d566c` failed A1–A4. A5 held with 105 binary outcomes, no disagreements and five unknowns. There were 110 unique questions on five source rosters of 22 each. The date checks passed. The reader misinterpreted the literal "N/A" marker on all 110 questions as an actual combination.

All 817 expert responses had valid probability ranges. There were 5,480 public responses. At least one out-of-range answer occurred on 31 public questions. Neither panel contained duplicated respondent keys within questions. Among the 105 matched processed questions, each panel had two median discrepancies, in addition to the five absent rows per processed file. The original public check skipped invalid groups before checking their medians. The separate diagnosis on all 105 used unmodified values solely for reproducing medians. A temporary inventory command also encountered a list-valued ID on combination records. Restricting the diagnostic to the singleton roster fixed the lookup.

**The decisive failure** is that the processed LLM median with news has 105 records flagged imputed and five absent. The naive forecaster has 105 unflagged records and five absent. The aggregate cannot substitute for the intended forecasts. We inspected file availability and imputation markers only. No scoring against outcomes. Check the original submissions before making any additional registration. The processed download used for this test has SHA-256 `54334504f900d7a130e124ce28c7287e8961228a39e15033fb9f1b9c227a0b95`.

## Registration 64b · New comparator from original submissions

The [original archive](https://www.forecastbench.org/assets/data/forecast-sets/forecast_sets.tar.gz) streamed locally with digest `2562bac3f6f2959cd7ff13a9bb808bd79a1f3f13c76e7636eb19e7e18fc80f12`. Its July LLM median with news has zero matching 90-day records. The original question-level expert, public and naive files each have 110. In the retained files we found a common news prompt (superforecaster_with_news_2) for the same three model families named in the missing aggregate. Their structural counts were 109, 110 and 107. We did not compare performance. **The new median is our own comparator.** No reconstruction claim about the missing official forecast. The [original paper](https://arxiv.org/pdf/2409.19839v1) describes news prompts. The archived due date is evidence of vintage, not an independent timestamp for each run. No online model used.

Hold I1 if all five original rosters have 22 distinct singleton keys and dates pass, recognizing N/A as empty. I2 requires unique ballots with at least three valid answers in each panel per item. Exclude individual values outside [0,1], count them and retain every question. I3 requires two or three valid forecasts per question from the three named machines, without imputation, using their median. I4 requires valid official archive expert, public and naive submissions for all questions. Report differences from recalculated human medians as sensitivity issues. I5 requires 99 or more binary resolutions, with no duplicate labels. A file or clock error stops the run. The new rule admits missing individual ballots and keeps separate versions of panel aggregates. It does not repair A1–4 in 64.

Run `.venv/bin/python -m scripts.panel_original` first. Stop if any I1–5 fails. [Reader and exact hashes](../scripts/panel_original.py). Store the human questions, July resolution set and raw individual survey files under runs/panel/ using the original filenames. Place the six original submissions under runs/panel/raw/ with their archive basenames. All data stay local. The resolution archive can change over time.

## Registration 65 · Same probability values, different names

Conditional on passing 64b. No individual probabilities from 64b inspected against their targets. One fixed decision of five out of 22 in each of five source rosters. Select the largest probabilities, split boundary ties uniformly. A hit is a selected question resolving to one. This is an artificial allocation across binary events. Zero local labels. Only one survey round so no honest prior calibration round or date-level standard errors. Questions are heterogeneous even within a source, and a high probability may reflect event wording alone.

* B is the median of the available dated Claude 3.5 Sonnet, Gemini 1.5 Pro and GPT-4o submissions in 64b. N is the official naive forecast. H and P are the separately recomputed experienced and public panel medians. A is the released experienced panel aggregate.
* C, the only challenger, averages B and H. Test against B, H, N, BP (average of B and P), W (average of B and exchanged H). Within each source, order by B, tie-break by string ID, then exchange H between adjacent pairs. This preserves the source mean. It is a stress control with imperfect matching. S averages B with its source mean and preserves B's order. BA averages B with A for sensitivity to the released survey aggregation.
* Q takes the very same 22 probabilities as C in descending order and assigns them along B's ranking. Randomize uniformly among B ties. Q uses information from C, so it is a diagnostic only. Compare Q to C in expected Brier using the [rank identity](../docs/rank-reassignment.md). Keep B's priority for the reference list. An analogous decomposition against each control is descriptive.
* For each comparison report C's paired hit gain after displacement, Brier improvement and rank contribution, plus the distribution change. Compute the complete binary range for each separately. Sum hits across sources and average loss equally. Also report each source and every single-source omission, with no claim of independent draws. BA vs B checks aggregation sensitivity. No further prompts, model mixtures, thresholds or horizons.

| Prediction | Rule |
|---|---|
| R1 | C improves full-roster Brier over B, including each source deletion. |
| R2 | C improves Brier over Q, so the assignment component is positive. |
| R3 | C improves hit yield over B. |
| R4 | C improves hit yield over W. |
| R5 | C does no better than H alone on Brier. |
| R6 | C improves Brier over BP. |
| R7 | C improves Brier over S. |
| R8 | Direct rank calculation agrees with independent expected loss, hit counts and the score-gap identity to 1e−9 for every source, reference and binary completion. |

Positive predictions hold when every required lower endpoint exceeds 1e−9. They fail if any required upper is at most 1e−9. For R5 require the upper at most 1e−9, fail if the lower exceeds 1e−9. Otherwise unresolved. R8 is all or nothing. Advance only if R1–4 and R6–8 hold and C has strictly positive lower hit gains after every source deletion against B, W, H, BP and N, and BA also has strictly positive lower hit gain against B. Do not use the choice of denominator to convert an unresolved result into a pass.

After 64b run `.venv/bin/python -m scripts.panel_score >runs/panel/score.json`. [Scorer](../scripts/panel_score.py) · [Independent audit](../scripts/panel_audit.py).
