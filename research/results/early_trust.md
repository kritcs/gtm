# Do twenty earlier outcomes tell us whose forecasts to trust?

[Plan](../docs/early-trust-plan.md) · [Prior panel result](expert_transfer.md)

## 66 · Eligibility, registered before any forecast scoring

**Study population.** The [FiveThirtyEight contest repository](https://github.com/fivethirtyeight/nfl-elo-game) lists five seasons. The 2017 CSV lacks a person key. Use 2018, 2019, 2021 and 2022 with the [historical model file](https://github.com/fivethirtyeight/data/blob/master/nfl-elo/README.md). Only the archived pregame probabilities enter as forecasts. Archived versions may differ from those shown live. Hold 2022 aside from predictive analysis until a separate decision. The [2021 rules](https://mysportsanalysis.com/blogs/sports-fivethirtyeight/how-to-play-our-nfl-forecasting-game) describe model visibility and revisions until kickoff. Readers may themselves use models. Person IDs identify accounts within season. There are no per-answer timestamps. This is an as-of-kickoff replay under those rules, with no claim to reproduce an independent expert or a live decision.

**Access and screening.** [Reader, Wayback timestamps, URLs and hashes](../scripts/early_intake.py). Place files as named in ignored runs/early/. The live archive redirected, a 2019 download hit HTTP 429 before a successful retry, and several season model snapshots were unavailable. Use one all-season snapshot. Also screened alternatives including professional macro forecasts and basketball research. Before 66, inspected file metadata, headers, a few isolated input examples, team names, week and outcome coding and schedule schema. No joint user probability and outcome analysis. Only share aggregate reports.

**Rule.** Reconstruct weeks from seven-day blocks starting with each season's first regular game. Validate every dated fixture in weeks 1–16 against the exact ordered week and team key. The outcome field must agree with a team1 win, loss or draw using the scores. Treat the forecast as team1 probability by file convention. Draws get target 0.5 for both error and fitting. This departure from contest scoring avoids replacing outcomes after observation. Keep recorded 50% forecasts because skipped games and deliberate indifference may be indistinguishable. Count distinct respondent keys, never pool identities across seasons.

Sort the calendar by date then team1 and team2, fixing **the same first 20 fixtures for all advisers**. This cap counts unique outcomes globally within season, even for a method pooling thousands of ballots. Require all 20 records for eligibility at every budget. This defines an early-active cohort. Small budgets mask labels within that cohort. They are not an online study of the first day of participation. Test on every fixture in weeks 6–16. No eligibility decision uses return, later accuracy or a later forecast. No ranking across asynchronous games.

| Gate | Hold iff in every season |
|---|---|
| A1 | Full one-to-one schedule coverage, unique fixture keys, no conflicting outcome, both model probabilities in [0,1]. |
| A2 | No duplicate account per fixture, missing account or invalid probability. |
| A3 | Support ends by week 4, at least eight calendar days before test, all eleven test weeks covered. |
| A4 | At least 500 eligible readers and at least 100 eligible respondents per test game. |

Run `.venv/bin/python -m scripts.early_intake` after committing. Any failed gate stops the original design. Report failures before changing any rule. Never load a held-out season into a predictive comparison as part of eligibility checks.
