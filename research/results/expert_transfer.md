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
