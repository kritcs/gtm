# Prediction log

One line before each run or check: what I expect and why. Fill in the outcome afterwards. Formal predictions with
hold/fail rules stay in the pre-registrations; this log is for calibrating intuition, including informal guesses.
(Nanda, "Research taste": make explicit predictions, review accuracy, reflect on what you missed.)

## Calibration so far (formal predictions, round 5)

| Tier | Held | Failed | Note |
|---|---|---|---|
| A | P1, P2a | P14 | P14 was mis-specified (it assumed wrong means useless) |
| P11 | — | P11 | n = 0 was unreachable as specified |
| B | P4, P7, P12, P13 | P3, P5, P6, P8, P9, P10, P14, P14′ | 4 of 12 held |
| C1 (real) | P4 on 3 of 4, P7 on 2 of 4 | P3, P6 everywhere | |

Lesson: about a third of Claude's formal predictions held, and several failures meant the question was badly posed. Treat
this domain as still in **exploration**: prefer cheap checks before formal predictions.

## Log

| Date | Who | About to run | Prediction and why | Outcome | Hit? |
|---|---|---|---|---|---|
| 2026-12-06 | Claude | Toy: shared vs per-segment trust | Per-segment wins on a half-right expert at medium n | Nearly identical at n ≤ 20; per-segment only slightly ahead at n = 100 | Partly |
| 2026-12-06 | Claude | Bank n = 0: L ranked by p, mean, variance | L's 3.58 comes from variance, not the mean | By variance 3.58, by mean 0.90 | Yes |
| 2026-12-06 | Claude | Bank feature magnitudes | Some test columns are far outside the train scale | `pdays` 999 SD, `euribor3m` 83 SD | Yes |
| 2026-12-06 | Claude | Tier C1x | See Amendment 7, C7.1–C7.6. Informal: C7.5 holds on Hillstrom but is shaky on Bank, because once features are fixed, a down-weighted calibrated PL with a wrong expert may cost < 0.3 | | |
| 2026-12-06 | Claude | Blind PL replication | L at n = 0 reproduces 3.58 closely (deterministic, same features); PL harm reproduces within 0.5 | L 3.58 exact; BO yes; PL −0.56 vs −1.45 with 3 draws, mean −1.01 (SD 0.96) over 30 draws | Partly: missed how much the expert draw matters |
| 2026-12-06 | Claude | Amendment 8 (BO+proj, 30 draws) | Gains like PL at n = 0 and keeps BO's robustness (from a 3 × 4-draw check) | Gains held; robustness failed (Bank n = 20 harm 0.22); the ablation PROJ beat it at n = 0 | No: a small exploration overstated it |
| 2026-12-15 | ChatGPT | Exploration, first sprint | T1 low-history repeat advantage, S1/S2 Stack thread intersection and residual MAP, R1/R2 development registry gates. Thresholds in results/sprint48.md before scoring. | | |
| 2026-12-15 | ChatGPT | Sprint 1 scored, exploration | Sprint 2 S3 <5% two-hop reach, S4 137/137, T2 repeat boost raises overall and hurts new on both validation sets | T1 S1 S2 R1 held, R2 failed. | Exploration |
| 2026-12-15 | ChatGPT | Sprint 3 exploration | H1 low-ID refill, H2 popularity beats compaction, R3 exact raw reconstruction | S3 S4 held, T2 partial due to legacy array format. | Exploration |
| 2026-12-15 | ChatGPT | Sprint 4 exploration | Preserve repeat positions and replace default slots H3/H4, Stack recency S5, annual feasibility R4 | H1 H2 R3 held, T2 held after compatibility fix | Exploration |
| 2026-12-15 | ChatGPT | Sprint 5 exploration | P1 product-level event density, P2 expected random hits below .10 | H3 H4 S5 hold, R4 fails, Rust stopped | Exploration |
| 2026-12-15 | ChatGPT | Sprint 6 exploration | P3 early product screen on three disjoint older launch cohorts | P1 missed minimum product count, P2 held | Exploration |
| 2026-12-15 | ChatGPT | Sprint 7 exploration | P4 correct department beats activity and swaps, P5 quarter interchangeable | P3 held for 728 earlier products | Exploration |
| 2026-12-15 | ChatGPT | Sprint 8 exploration | Learned history beats two controls, <20% coverage and >90% empty 20-label episodes | P4 held, P5 failed. | Exploration |
| 2026-12-15 | ChatGPT | Sprint 9 exploration | P9 replay, P10 two-choice feedback bound below .1 and P11 oracle headroom >=.1 | P6–8 held. | Exploration |
| 2026-12-15 | ChatGPT | Sprint 10 exploration | T3 disjoint neighbors, T4 joint boost, T5 competition explains >half loss in learned count control | P9 P10 held, P11 failed | Exploration |
| 2026-12-15 | ChatGPT | Sprint 11 exploration | T6 frozen beats joint on all draws, T7 Wiki ambiguous, T8 UCI negative | T3 T4 held, T5 failed on UCI. | Exploration |
| 2026-12-15 | ChatGPT | Sprint 12 exploration | T9 neural Wiki point contrast pending GPU approval | T6 T7 T8 held. Synthetic adapter test passed. | Unscored |
| 2026-12-15 | ChatGPT | Sprint 13 exploration | P12–14 matched early-buyer similarity and equal-size retrieval extensions | Pending. | Exploration |
| 2026-12-15 | ChatGPT | Sprint 13 scored | See registration 13 | P12–14 held. Similarity adds 139 vs 44 swapped but loses to 341 generic and 404 department. | Exploration |
| 2026-12-15 | ChatGPT | Sprint 14 exploration | H5 independent score, H6 random tie reference, S6 Stack slot intervention | Pending | Exploration |
| 2026-12-15 | ChatGPT | Sprint 14 scored | Independent score, tie baseline, Stack | H5 held, H6 failed (13 > 12.61), S6 held by 2 hits. | Exploration |
| 2026-12-15 | ChatGPT | Discovery 15 exploration | O1 >80% of attainable missing hits outside, O2 reranking gain >=.5, O3 >half no rerank gain | See results/discovery_sprint.md | Reused |
| 2026-12-15 | ChatGPT | Discovery 16 exploration | D1–D4 learned retrieval vs equal expansions and downstream conversion | O1–O3 held. See results/discovery_sprint.md | Reused development |
| 2026-12-15 | ChatGPT | Discovery 17 exploration | D5–D7 expanded training and source-aware ablation | D1 held, D2–4 failed. 517 additional positives, 33 gains, 35 losses. | Development |
| 2026-12-15 | ChatGPT | Discovery 18 exploration | E1–E3 disagreement audit design, development labels already seen in aggregate | D5 held, D6–7 failed. Refitted ensemble 357 vs own 361. | Development |
| 2026-12-15 | ChatGPT | Discovery 19 exploration | E4–6 week-one audits, weeks 2–4 choice and count-only ceiling | E1 and E3 failed, E2 held. | Development |
| 2026-12-15 | ChatGPT | Discovery 19 scored | Reproduced all development comparisons. E4–6 held. At twenty, 3.87 and 4.77 actionable switches across 728, no net improvement. | No expert evidence. | Development |
| 2026-12-15 | ChatGPT | Discovery 20 exploration | F1–3 last-slot pairing feasibility and 60% sensitivity | Pending. Reuses aggregate results. | Development |
| 2026-12-15 | ChatGPT | Discovery 20 scored | F1 and F2 held. F3 failed. Among 14,560 comparisons only 78 tower or 89 nearby outcomes differed. | Skip H&M manual choice pilot. | Development |
| 2026-12-15 | ChatGPT | T9 scored and 21 registered | T9 failed. Primary D .03073, M .02848. T10–12 compare equal epochs at 2 and 26. | One seed, reused Wiki validation | Exploration |
| 2026-12-15 | ChatGPT | Discovery 21 scored | T10 and T12 held. T11 failed. Primary Wiki gaps .00206 at 2 and .01858 at 26. Masking at 26 leaves .00363. | Single seed, reused validation, no test scoring. | Exploration |
| 2026-12-15 | ChatGPT | Audience 22–23 exploration | Grouping 20 choices into one and testing a type preference policy. Prior individual totals known. See results/audience_sprint.md. | Pending | Reused development |
| 2026-12-15 | ChatGPT | Audience 24 exploration | GJP human information control F1–3 coverage, Brier, future windows | Pending | Archive |
| 2026-12-15 | ChatGPT | Audience 25 | Independent calculation check with synthetic brute force and exact discrete distribution. | Pending | Validation |
| 2026-12-15 | ChatGPT | Audience 22–25 scored | 22 both sources passed all three predictions. 23 A1, A3 held and A2 failed. 24 F1 held, F2 and F3 failed. 25 calculations agreed. | Conditional bounds only | Development |
| 2026-12-15 | ChatGPT | Audience 26–27 | B1–3 test automatic selectors against both alternatives. P1–3 prospective precision under assumed correctness. Existing outcome totals known. | Pending | Development |
| 2026-12-15 | ChatGPT | Audience 26–27 scored and 28 registered | B1 and B3 held, B2 failed twice. P1–3 held. I1–3 test reconstruction, family and year sensitivity. | Pending integrity check | Development |
| 2026-12-15 | ChatGPT | Audience 29 | N1 and N2 exchangeable allocation sensitivity, earlier totals known. | Pending | Development |
| 2026-12-15 | ChatGPT | Audience 28–29 scored and 30 proposed | I1 and I3 failed, I2 held. N1–2 held on both sources. S1–3 test negative identifier parsing without changing any scores. | Pending | Development audit |
| 2026-12-15 | ChatGPT | Audience 30 scored | S1–3 held. Accepting signed forecast IDs resolves all 83 selected flags with zero changes to probabilities. | No change to original conclusions. | Archive audit |
| 2026-12-15 | ChatGPT | Field 31 | X1–4 cross-person transfer using finite-population expectations on two retail designs and MovieLens | Pending | Development |
| 2026-12-15 | ChatGPT | Field 32–34 | C1–4 time-ordered equal-input questions, R1–3 two-window retail, M1–3 first recorded ratings. Frozen before scoring. | Pending | Development |
| 2026-12-15 | ChatGPT | Field 31–34 scored | X1–4 held, both C1 failed, C2–4 held, R1–3 held, M1 and M3 held, M2 failed. | See results/field_sprint.md | Exploration |
| 2026-12-15 | ChatGPT | Field 35–36 | Earlier MovieLens release and exact synthetic verification of split identities. | Pending | Replication and theory |
| 2026-12-15 | ChatGPT | Field 35–36 scored | MovieLens 100K, K on ties. | 35 P1/3/4/5 hold, P2 fails. Late −12 vs fixed. Split +1.096 vs matched but −2.229 vs fixed. 36 finite checks pass. | Stop both policies. Conditional theorem only. |
| 2026-12-15 | ChatGPT | Field 37–39 | Chronological fallback, shared accounts and exact independent arithmetic on four reused panels. | Pending | See results/field_sprint.md |
| 2026-12-15 | ChatGPT | Field 37–39 | Chronological and overlap stress tests. | 37 no source advances. 38 all eight hold. 1M fair tie +14 can become −10 removing one account’s hits. 39 stopped on shared keys before scores. | Separate files by source at input. Retry unchanged audit. |
| 2026-12-15 | ChatGPT | Beliefs 40 | Expect five thousand eligible responses and at least five hundred matched pairs each way, Central time fixes anchoring. | Pending | Structure and timestamps only. |
| 2026-12-15 | ChatGPT | 40 intake | Numeric timestamps assumed from README. | Parse stopped on calendar strings. | Correct format only and retry unchanged. |
| 2026-12-15 | ChatGPT | 39–40 retries | Agreement and belief eligibility. | 75 numerical checks agree. 40 all six hold. 23,373 pairs. Every answer shares a user timestamp with another record. | Archive replay only. |
| 2026-12-15 | ChatGPT | Beliefs 41–42 | Exact labels expected. Forecast content should improve log loss, top-one and within-person swapping, unlikely to clear within-film or same-batch. | Pending | All five and full criteria in results/belief_sprint.md |
| 2026-12-15 | ChatGPT | 41–42 scored | Exact match. | 42 D1–4 fail, D5 holds. 74 hits in 16,301, three gains and three losses, 15 hits apiece. | Full claim stops. |
| 2026-12-15 | ChatGPT | 43–45 | Expect lower conditional star errors, stability ranges crossing zero, small top-one coverage and an equal-width failure. | Pending | Positive control and diagnostics only. |
| 2026-12-15 | ChatGPT | 43–45 scored | Better star prediction conditional on rating. | V1–3, U1–2, H1–2 hold. 74 conditional errors, 29 matched within person. Gate over two choices limited to +3. | Separate endpoints. Width four looks favorable for all sources. |
| 2026-12-15 | ChatGPT | 46 | Expect width-four opportunity to disappear versus machine backfill and random extra movies, each scored separately. | Pending | Post-selection attribution. |
| 2026-12-15 UTC | ChatGPT | 46 scored | Selected width held up to controls. | Both predictions fail. 40.97 above 38.37 and 37.95. | Coverage and hindsight only. |
| 2026-12-15 UTC | ChatGPT | 47 | Reserve one of four slots for the forecast. Predict positive but few informative decisions, independent agreement. | Pending | Last check, close even on failure. |
| 2026-12-16 KST | ChatGPT | 47 scored | Registered slot and independent implementation. | F1/3/4/5 hold. F2 fails. 31 vs 30 graph, 32 platform. Three changed hits. | Stop all tuning on the development panel. |
| 2026-12-16 KST | ChatGPT | 48 | At 50 firms expect poor power with ≤20% informative comparisons. A moderate model at 100 may pass without cost but struggle above cost at 200. | Pending | Exact synthetic fixed-sample planning. |
| 2026-12-16 KST | ChatGPT | 48 scored | All three hold. | At q=.20, r=.70 power at 50 is 23.4% with no cost. At q=.50, r=.70 power at 100 is 86.9% with no cost, 16.2% above .10 under a more conservative test. | Scenario only. No observed founder rates. |
| 2026-12-16 KST | ChatGPT | Six hours 49 | New prospective public graph. Score should beat recency and class, likely fail vs placement and placement-matched control. | Pending | New visible replies. No expert interpretation. |
| 2026-12-16 KST | ChatGPT | Six hours 50 | SCE core linkage, return while eligible vs near exit, response completeness and exact ingestion. | Pending | Structure only. Later predictive scores reserved. |
| 2026-12-16 KST | ChatGPT | Six hours 50 scored | Linkage, age proxy, completeness and reader replay. | S1–3 and S5 hold, S4 fails | See [intake and notice](../results/six_purchase.md). |
| 2026-12-16 KST | ChatGPT | Six hours 51 | Exact purchase forecast vs history, six other answers, raw probability and a matched exchange. | Pending | [Development plan](../results/six_purchase.md), with 2024 reports reserved. |
| 2026-12-16 KST | ChatGPT | Six hours 51 scored | Exact intent improves observed Brier. | P1, P3, P6 hold. P2, P4 and P5 unresolved. | [Full results and source](../results/six_purchase.md). |
| 2026-12-16 KST | ChatGPT | Six hours 52 | When missing labels matter, update a smaller part of the list. | Pending | Development replay after 51, no 2024 scores. |
| 2026-12-16 KST | ChatGPT | Six hours 52 scored | Both cautious revisions clear B in development. | U1–5 hold. No robust advantage over the informed Raw list. | [Details and attribution](../results/six_purchase.md). |
| 2026-12-16 KST | ChatGPT | Six hours 53 | More informative incumbent using earlier survey and household fields. | Pending | Continue to reserve 2024. |
| 2026-12-16 KST | ChatGPT | Six hours 53 scored | Earlier control fields materially strengthen B. | W1–3 and W5–6 hold. W4 unresolved. | [Source and scoring](../results/six_purchase.md). |
| 2026-12-16 KST | ChatGPT | Six hours 54 | Direct question, zero target supervision, tiny-label adaptation and active support design. | Pending | [Protocol](../results/six_transfer.md), no reserved outcomes. |
| 2026-12-16 KST | ChatGPT | Six hours 54 | T1–3 and T7 hold. Local scores missed the stated cap and exact ties can drift. | Initial T4, T6 hold and T5 fails, subject to correction. | [Original results](../results/six_transfer.md). |
| 2026-12-16 KST | ChatGPT | 54a | Repeat with literal probability cap and stored ties. | Pending | Preserve all original gates. |
| 2026-12-16 KST | ChatGPT | 54a scored | A1–3 hold. T5 still fails. | Weight falls under exchange but does not beat static probabilities. | [Correction](../results/six_transfer.md). |
| 2026-12-16 KST | ChatGPT | Six hours 55 | Compare fixed predictor mixture against hindsight, switched weights and free refitting. | Pending | Equal stress conditions, reused development data only. |
| 2026-12-16 KST | ChatGPT | Six hours 55 scored | Distinguishes stress conditions but loses to fixed weighting. | J2, J3, J5–7 hold. J1 and J4 fail. | [Paired evidence protocol](../results/six_transfer.md). |
| 2026-12-16 KST | ChatGPT | 55b | Decompose movement and resampling cost, one prespecified half step. | Pending | Final development variant. |
| 2026-12-16 KST | ChatGPT | 55b scored | Average movement already excessive. | H1, H4, H5 hold. H2 and H3 fail. | [Decomposition](../results/six_transfer.md). |
| 2026-12-16 KST | ChatGPT | Six hours 56 | Single confirmation gate for selective revision vs two controls. | Pending | [Reserved 2024 outcomes](../results/six_confirm.md). |
| 2026-12-16 KST | ChatGPT | 56 scored | Reserved 2024 period. | C1 and C4 unresolved. C2, C3, C5 and C8 hold. C6 and C7 fail in favorable directions. | [Time check and attribution](../results/six_confirm.md). |
| 2026-12-16 KST | ChatGPT | Six hours 57 | Independent attendance feasibility, no associations. | Pending | [Source, timing and checks](../results/six_attendance.md). |
| 2026-12-16 KST | ChatGPT | 57 scored | Matched offers and recorded outcomes. | G1–5 hold, one threshold preference excluded. | [Feasibility](../results/six_attendance.md). |
| 2026-12-16 KST | ChatGPT | Six hours 58 | Transfer attendance forecasts across time and test matched information. | Pending | Fixed fall to spring and separate descriptive threshold contract. |
| 2026-12-16 KST | ChatGPT | 58a | JSON writer rejected a NumPy integer after fitting. | No scores read. | Repeat with scalar conversion only. |
| 2026-12-16 KST | ChatGPT | 58 scored | History plus one answer improves prediction, exact offer adds little after six others. | A1–4, A6 hold, A5 fails. | [Matched spring offers](../results/six_attendance.md). |
| 2026-12-16 KST | ChatGPT | Six hours 59 | Is the disagreement set small enough to verify? | Pending | [No label values used](../results/six_verification.md). |
| 2026-12-16 KST | ChatGPT | Six hours 59 scored | All five verification design predictions hold. | Perfect retrieval assumption, no real checks. | [Costs and limits](../results/six_verification.md). |
| 2026-12-16 KST | ChatGPT | Six hours 49 scored | All eight cohorts frozen, one follow-up missed, one additional unverified story. | H1–4 unresolved. Stop. | [Paired ranges](../results/six_hours.md) of [−1,+7], [−1,+9], [−4,+4] and [−123/110,+113/44]. |
| 2026-12-16 KST | ChatGPT | 60 · joint verification | Four synthetic checks for a five-control audit, exact margin bounds, allocation and verified handoff. | Pending | [Frozen examples and decision rules](../results/joint_verification.md). No empirical claim. |
| 2026-12-16 KST | ChatGPT | 60 · J5 | Additional sharpness example for the worst possible shortest favorable certificate. | Pending | Same registration, before implementation. |
| 2026-12-16 KST | ChatGPT | 60 scored | J1–J5 hold in synthetic cases. | 21 checks passed first run. | [Full gate](../results/joint_verification.md). In the constructed example 18 favorable records are necessary after partial tracking. |
| 2026-12-16 KST | ChatGPT | 61 | Public court forecast archive intake D1–4. | Pending | [Eligibility and timing](../results/third_party.md). |
| 2026-12-16 KST | ChatGPT | 61 scored | D1, D4 hold. D2, D3 fail. | 59 complete, one reader disagreement. | [No predictive scoring](../results/third_party.md). |
| 2026-12-16 KST | ChatGPT | 61a | Same four rules, repair one delimiter and one surname spelling. | Pending | Same local pages. |
| 2026-12-16 KST | ChatGPT | 61a scored | D1–4 hold after transcription repair. | 61 complete of 68 eligible. | 329 complete vectors matched. |
| 2026-12-16 KST | ChatGPT | 62 | Expert forecasts of other people. Does the individual assignment matter beyond the case mean? | T1–6 pending | [Frozen contrasts](../results/third_party.md). |
| 2026-12-16 KST | ChatGPT | 62 scored | T1, T2, T3, T6 hold. T4 unresolved and T5 fails. | Stop. | [153 vs 145, unstable under deletion](../results/third_party.md). |
| 2026-12-16 KST | ChatGPT | 63 | Separate automatic shrinkage from the case average and individual specialist answers. | U1–5 pending | Exploratory after 62. |
| 2026-12-16 KST | ChatGPT | 63 scored | U1 and U5 hold. U2–4 unresolved. | 65.99% observed mechanical share. | [Same cases, exploratory](../results/third_party.md). |
| 2026-12-16 KST | ChatGPT | 64 | Verify a single 90-day ForecastBench survey cohort, clocks, genuine coverage, medians and resolution agreement. | A1–5 pending | [Intake](../results/expert_transfer.md). |
| 2026-12-16 KST | ChatGPT | 64 scored | A1–4 fail, A5 holds. | Stop. | [All 105 available processed crowd rows flagged imputed](../results/expert_transfer.md). No predictive scores. |
| 2026-12-16 KST | ChatGPT | 64b | Original files and an explicitly different three-model median. | I1–5 pending | [No horizon or roster changes](../results/expert_transfer.md). |
| 2026-12-16 KST | ChatGPT | 65 | Does the blend improve on assigning exactly the same scores in model order? | R1–8 pending, only if 64b clears. | [Same five source budgets](../results/expert_transfer.md). |
| 2026-12-16 KST | ChatGPT | 64b scored | I1–5 hold under revised rules. | 110 cases, 105 binary outcomes. | [Original files](../results/expert_transfer.md). |
| 2026-12-16 KST | ChatGPT | 65 scored | R1–8 hold including R5 favoring expert alone. | Recommendation fails. | [Six extra hits vs model, zero vs expert](../results/expert_transfer.md). |
| 2026-12-16 KST | ChatGPT | 66 | Four archived reader panels, equal support games for everybody. | A1–4 pending | [Intake](../results/early_trust.md). |
| 2026-12-16 KST | ChatGPT | 66 scored | A1–4 hold. | 25-day gap in every season. | [Coverage](../results/early_trust.md). |
| 2026-12-16 KST | ChatGPT | 67 | Does pairing each account with its own history beat pooling, disagreement and reassignment? | P1–6 pending | [Discovery design](../results/early_trust.md). 2022 excluded. |
| 2026-12-16 KST | ChatGPT | 67 scored | P1 fails. P2–6 hold. | Deployment failed. | Personal lost to disagreement alone in all six season and model cells. |
| 2026-12-16 KST | ChatGPT | 68 | Held-out 2022. Does a quarter step from disagreement toward learned trust help? | R1–7 pending | [Locked test](../results/early_trust.md). |
| 2026-12-17 KST | ChatGPT | 68 scored | R1–3 and R5–7 held, R4 failed. | Quarter step loses to blind in Brier under both references. | [160 new games](../results/early_trust.md). Auxiliary key collision logged for repair. |
