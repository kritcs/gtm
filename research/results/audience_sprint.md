# How much can one piece of advice change?

[48-hour exploration plan](../docs/exploration-sprint.md) • Started 15 December 2026 at 12:39 UTC. All retail development results reuse earlier cohorts. The work below distinguishes a bound on opportunity, the value of a real forecast, and the value of human advice about new customers. Only the last would directly test the founder claim.

## Registration 22 • one answer for twenty slots

Development reanalysis. Registration 20 already disclosed individual W/L by date and pooled totals. Only headers and prior reports consulted before writing this plan. From research run

```sh
OMP_NUM_THREADS=2 .venv/bin/python scripts/bundle_ceiling.py > runs/next/ceiling.json
```

Use all 728 launches per source, never pool the sources. Verify saved D17 original 361 and expanded 357, per-product displacement identities, shared incumbents and published W/L by date. Stop on discrepancies. This checks saved totals without independently reranking. Expanded ranking can select fewer than twenty entrants and is a separate comparator. Forced alternatives keep ranks 1–80 and replace 81–100 in order with the tower entrants or original 101–120. All ties and zero-hit launches count toward 728 answers or 14,560 individual questions.

### Predictions

Apply independently to tower and nearby. Report all six verdicts.

1. Each grouped design passes the screen. Require at least one perfect extra hit per 100 answers above best fixed, strictly positive expected gain at 70% symmetric correctness, and positive within-date perfect gain over each date’s own best fixed on at least two dates. Any miss fails.
2. Grouping costs at least one oracle hit per design compared with answering all pairs individually. Zero fails.
3. At 70% correct among non-tied launches, concentrating mistakes on largest absolute differences still leaves positive gain over best fixed. Zero or worse fails. This stress test informs the next study separately from the screen.

### Scoring

Set d = offer minus old hits. Sum positive d as G and negative magnitudes as H. Use W,L instead for individual choices. Replacement gains G−H against keeping. Best fixed gains max(0,G−H). Perfect gain over best fixed is min(G,H). Report total hits, per-answer ceiling, sacrificed hits, questions saved, all dates and break-even max(G,H)/(G+H), undefined without discordance.

Grid sensitivity and specificity independently at 50, 60, 70, 80 and 100 percent. Gain over best fixed equals sensitivity × G minus false-positive rate × H minus best fixed gain. Assume half of ties switch for matching. Random control uniformly reallocates the same number of switches within each date. Report exact expected gain using expected switch fraction times date net. Stress errors by assigning 30% of non-tied decisions to descending |d| with fractional boundary. Separately give probability of nonpositive gain when all decisions on a date are right together with probability .7, independently across dates.

Product-only percentile intervals use 10,000 paired draws with replacement, seed 1703, recomputing best fixed per draw. Units are hits per 100 launches. Descriptive only given three shared dates, reused customers, sparse outcomes and selection of best fixed. No estimate of practitioner skill or causality. Passing only warrants testing against automatic choices and elicitation cost.

For separately registered market files use `--markets PATH --slots 20` with source,date,product,old,offer (hit counts in changed slots), optional W,L and optional auto (frozen binary replacement decision). Require one row per product per source. No individual ceiling without W,L. Compare auto against best fixed and within-date matched random, and report perfect and 70% gains over auto. No fitted chooser is available from the pair header alone.

## Registration 23 • interpretable type preference

Exploratory reuse of 728 H&M development products. Freeze before scoring. Predictions hold as follows.

* A1 predicts failure of the planning filter. With d = alternative minus old hits, G = sum of positive d, H = sum of absolute negative d, pass requires min(G,H) ≥ 7.28, 7(G+H) > 10 max(G,H), and both positive and negative d within at least two distinct dates. A1 holds iff A1_gate_pass is false.
* A2 predicts strictly more total hits for the alternative than the wrong-type control over exact date and department matches only. Report the denominator and separate unmatched results. Donor reuse makes this a descriptive specificity check.
* A3 predicts automatic choice ties or trails the better fixed policy in pooled hits. A3 holds iff A3_auto_win is false. One selector with sparse January feedback cannot exclude stronger automatic policies.

Reuse discovery_match plain expanded training on December and January with seeds 17, 29, 43. Stop for discrepancies in 728 unique launches, 361 original or 357 expanded hits. Use the same dates, early buyer exclusions, 60-day histories, modal department/type/color combination and 28-day first buyers. Rank by ensemble probability descending then ascending customer ID. Keep original ranks 1–80. Replace original ranks 81–100 with twenty distinct non-incumbents from the union of the original pool and 500 added candidates. Rank entrants by q/(qty+20) descending where q is prior target-type transaction count, qty is all prior transactions, and the score is zero for q below two. Break ties by ensemble rank, including when filling unsupported slots. Multiple transactions can be on one day.

The control changes only q to that of a different type. Use another development product at that origin with a different type, preferring same department, then smallest absolute early buyer count difference, then smallest product code. Outside-department fallback has matched=0. Compare original_only to old for reordering and original_only to alternative for candidate expansion. changed counts entrants, entering and lost count their hits and displaced hits, extension_slots and extension_hits count entrants and hits from outside the original pool.

Use December-only expanded refit for January decisions, with rolling retrieval as in registration 17. Regress January alternative minus old hits on the two ordered vectors of outgoing and entering means of all 20 ranker inputs, score, extension flag, preference and support indicator. Standardize and use ridge with intercept and penalty equal to training launch count. Switch only for positive prediction. No development updates. Export pre-outcome means by origin for cards.

From research run `OMP_NUM_THREADS=2 .venv/bin/python -m pytest -q tests/test_audience_rule.py` for synthetic checks and after registration run `OMP_NUM_THREADS=2 .venv/bin/python scripts/audience_rule.py`. Outputs are runs/next/audience.csv and runs/next/card_features.csv.

Use registration 22 sensitivity calculations for the preference comparison too. Input old is lost, offer is entering, auto is auto_switch. Show the better of automatic and fixed policies and compare the 70% sensitivity with both. Check each product against registration 17. Illustrative cards will be selected by hash independently of outcome. They are unsuitable for real elicitation.

Select the first ten numeric products by ascending SHA-256 hex of UTF-8 `audience-v1:20261215:draw:{product}`. The alternative is A if the last byte for `audience-v1:20261215:side:{product}` is odd. Archive illustrations are local only. Real elicitation is out of scope.

## Registration 24 • early forecasts as a separate human signal

Use the [GJP archive](https://doi.org/10.7910/DVN/BPCDH5), [codebook](https://dataverse.harvard.edu/api/access/datafile/2917350), ifps.csv 2917330 and four survey tables 2917351–54 pinned in scripts/early_forecast.py. Headers and example records inspected before registration. Archive date_closed is day-only here. A sample response predates date_start by one day. No correction for unknown zone offsets.

**F1** holds with ≥60 matched questions and ≥30 proxy families. **F2** requires F1 and mean paired reduction in binary squared error ≥0.01 for each five-person panel against each of three controls with all six family bootstrap lower 2.5th percentiles >0. **F3** requires ≥20 matched questions in ≥10 proxy families with explicit future windows and strictly positive reductions on all six comparisons there. Each otherwise fails, including insufficient coverage. F2 screens for signal before formal resolution. Require F3 too before advancing the timing claim to manual verification.

Restrict to regular binary (a) Yes (b) No, planned duration ≥10 days, excluding edit markers per frozen regex in prompt or description and double stars in prompt. Score closed a/b with suspension and closure each ≥10 days from opening. The future subset requires a literal between D Month YYYY and D Month YYYY with ordered dates, first date ≥4 days from opening. Archive text is unversioned. Events may already be known before suspension. Neither administrative buffer nor regex verifies original wording or actual onset.

Pool years, retain earliest timestamp per user and question across conditions, require exactly one coherent two-row new response with complementary values, 1a or 1b, timestamp day equal forecast date on days 0–2 inclusive. Sort by timestamp then user string. Split first ten into adjacent pairs and assign one per panel by fixed SHA256 coin. Compare A vs B descriptively. No skill selection.

Controls use Beta(1,1) rate and C=1 logistic on English stopword-filtered unigram/bigram TF-IDF of question text fit only on earlier formally closed a/b prompts with same format, edit and planned-duration criteria, excluding directly related questions, falling back to rate before both classes. Misplaced A comes from different prompt with ten responses, same prompt filters irrespective of eventual status, opening same day or ≤90 days earlier, planned durations within factor two. Exclude directly related, minimize opening gap then duration ratio then ID, allow reuse. Match at end of day 2. Drop unmatched for every arm.

Direct relation uses equal token sets or at least two shared tokens covering half the smaller set after fixed exclusions. Bootstrap transitive components of prompt relations 5000 times with seed 20261215, weighting questions equally. Intervals descriptive given imperfect families, reused donors and respondents, overlapping news and multiple comparisons. No founder, trust learning or independent expertise claim.

From research/ run each command with OMP_NUM_THREADS=2. Outputs under runs/next/forecast_{audit.csv,scores.csv,summary.json}. Audit counts are first exclusions and earliest-response diagnostics on potential donors, blank counts zero there.

    .venv/bin/python scripts/early_forecast.py fetch
    .venv/bin/python -m pytest -q tests/test_early_forecast.py
    .venv/bin/python scripts/early_forecast.py audit
    .venv/bin/python scripts/early_forecast.py score

## Registration 25 • independent arithmetic check

The primary analyses were already registered and launched. The verifier was written separately from the input schemas before consulting any new scores. Its new computation is the exact distribution under a specified independent-error model.

Analyze each input separately, keeping d17 sources separate. One decision per distinct date and product within a source. Use all rows, including ties. For d17 use old and offer, for audience use old and alternative. No filtering on auto, auto_switch, matched or control. Check nonnegative integral hit counts, unique keys, old − lost = new − entering ≥ 0 (W entering, L lost), and d17 indicators discordant = 1[W+L>0], gain_possible = 1[W>0].

Let U sum positive new-minus-old differences and D sum magnitudes of negative differences. Predict signed switch gain U−D, perfect gain U over keeping and min(U,D) over the better pooled fixed choice. At 70% correctness expect 0.7U−0.3D over keeping and min(U,D)−0.3(U+D) over fixed. Strict gain in expectation requires min(U,D)>0.3(U+D). Units are total hits. Report all products and unequal counts. Repeat by date and also subtract the sum of within-date fixed maxima as a diagnostic. Check additive totals across dates.

For each correctness probability p in {0.6,0.7,0.8}, start with all mass at zero loss from perfect. Each unequal decision with gap g retains fraction p at current loss and shifts the rest up by g. Ties have zero effect. Use exact integer masses before division. Strict victory over pooled fixed requires loss below min(U,D), excluding equality. Check normalization, expected loss, and full distribution against exhaustive synthetic examples. This probability concerns answer randomness conditional on fixed outcomes.

Hold only if all internal checks pass and shared primary counts and gains agree with the separate analysis within 1e−10 absolute error. Flag and explain discrepancies. No claim that gains will be positive.

From research/ run synthetic validation with

```sh
OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -q tests/test_independent_bundle.py
```

After the lead commits registration and authorizes scoring, the proposed command is

```sh
OMP_NUM_THREADS=2 .venv/bin/python scripts/independent_bundle.py runs/sprint/d17/pairs.csv runs/next/audience.csv
```

## Scoring (written after the run) • 22–25

Registered in 121fcfe and c67427d. Synthetic checks passed. All numbers about ability to choose correctly below are assumptions or upper bounds. **No founder has made a choice.**

### 22 • A single answer retains most of the opportunity

Both alternatives pass all three predictions each. The first 80 recommendations are unchanged. The current final 20 produced 40 purchases across 728 launches. One decision chooses all 20 replacements together. For each alternative the stronger pooled fixed choice happened to be always replacing, which was unknown at launch. The two designs share incumbents and cannot be added together.

| Measure | Learned retrieval | Ranks 101–120 |
|---|---:|---:|
| Replacement hits in the 20 slots |42|49|
| Better / worse / tied launches |34 / 29 / 665|39 / 32 / 657|
| Sum of improvements G / costs H |34 / 32|44 / 35|
| Individual oracle over best fixed, 14,560 answers |38|40|
| Group oracle over best fixed, 728 answers |32|35|
| Possible hits sacrificed by grouping |6|5|
| Group oracle gains per 100 answers |4.40|4.81|
| Break-even symmetric correctness |51.52%|55.70%|
| Expected gain at 50 / 60 / 70 / 80 / 100% |−1 / 5.6 / 12.2 / 18.8 / 32|−4.5 / 3.4 / 11.3 / 19.2 / 35|
| At 70%, with mistakes concentrated on largest differences |10.1|5.7|
| At 70%, relative to same expected switch volume randomized within date |13.11|15.58|

The savings are 13,832 answers or 95%, retaining 84% and 88% of the perfect gain over best fixed. This is per answer, without any evidence about time per answer, transparency or accuracy. At assumed 70% the expected gains per 100 launches were 1.68 and 1.55, with product-only resampling ranges [.41,2.05] and [.22,2.34]. The perfect gain ranges were [2.75,4.36] and [3.16,6.18]. Resampling products misses date shocks and shared accounts.

By February, March and May respectively, G/H were 9/16, 12/9, 13/7 for learned retrieval and 7/17, 18/10, 19/8 for nearby ranks. If we allow a different hindsight fixed action on each date, 70% expected gains fall to 5.2 and 1.3 total. That control uses future information. Its purpose is to expose the importance of between-date variation.

### 23 • Type preference is a poor substitute for choosing well

**A1 holds, A2 fails, A3 holds.** All 728 product baselines matched registration 17 individually. Original 361, expanded 357, preference 333, wrong type 339, automatic chooser 352. Original, preference and automatic counts on the three dates were 112/97/109, 142/134/139 and 107/102/104. The preference rule recovered 12 purchases and displaced 40. It used only 43 outside slots among 14,560 entrants and zero of those were hits. Preference on the original pool alone also gave 333. The historical chooser switched on 186 launches, losing nine to always keeping. Matched random switching within date would lose 7.75 in expectation.

Among 428 same-department comparisons the target preference scored 174 and the wrong type 178. The other 300 scored 159 and 161. G/H by date were 2/17, 5/13 and 3/8. Ten launches benefited, 35 lost and 683 tied. Perfect gain was 10 above keeping. Break-even was 79.17%. Expected gains were −14, −9.2, −4.4, +.4 and +10 across the correctness grid. Concentrating the 30% errors cost 6.5 versus keeping. At assumed 70%, the rule could beat the weak automatic chooser by 4.6 and a matched random rule by 9.36 while still losing 4.4 to keeping. **Beating misplaced advice alone is insufficient.**

### 24 • Archived forecasts are inconclusive

**F1 holds, F2 and F3 fail.** On 131 eligible questions in 71 token-based families with 84 distinct donors, squared errors were .2062 for historical rate, .2162 for text, .2110 for misplaced predictions, .1961 and .1927 for the two early five-person panels. Smaller is better. The 617 questions include 296 excluded by format, 7 by prompt or horizon, 104 by edit markers, 4 unresolved, 7 with short or missing buffers, 64 with insufficient coverage and 4 unmatched.

| Reduction versus | Panel A, paired 95% range | Panel B, paired 95% range |
|---|---:|---:|
| Past rate |.0101 [−.0217,.0493]|.0134 [−.0235,.0542]|
| Text |.0201 [−.0104,.0593]|.0234 [−.0109,.0646]|
| Misplaced |.0150 [−.0163,.0473]|.0183 [−.0179,.0545]|

The panels differ by .00335 in favor of B with range [−.01558,.02061]. None of the six required lower bounds cleared zero. Zero questions met the exact future-window filter. Its failure is a coverage failure, providing no estimate for that subset. Unversioned wording, public information available before closure, survival until the administrative dates, repeated forecasters and family clustering limit inference. Keep this branch separate from retail.

### 25 • Independent calculations agree

All three pooled comparisons and nine date comparisons agreed within the declared tolerance. The following probabilities condition on these exact lists, outcomes and a hypothetical error process. They are unrelated to uncertainty about whether a real practitioner has the assumed skill.

| Strictly beating best fixed | Independent 60% | Independent 70% | Independent 80% | 70%, shared errors within each date |
|---|---:|---:|---:|---:|
| Learned retrieval |88.56%|99.79%|99.9999%|78.4%|
| Ranks 101–120 |72.74%|98.98%|99.9991%|78.4%|
| Type preference |.26%|7.16%|50.64%|34.3%|

**Materials.** The [partner checklist](../docs/partner-feasibility.md) is unsent. Generate a ten-card offline illustration with `.venv/bin/python scripts/audience_packet.py --demo`. After registration 23, `--archive` uses only the pre-outcome feature export and static category labels to create local review cards. The latter are subject to hindsight, and statistics can reveal the list source. Neither deck is suitable for collecting evidence.

## Registration 26 • automatic choices on the two surviving alternatives

Development reanalysis only. Freeze before running. Apply B1–B3 separately to each pooled 728-launch source. Dates are descriptive. Keep the top 80 original shoppers. Compare original 81–100 to original 101–120 (nearby) or first 20 extension shoppers (tower). Use descending three-seed plain augmented HGB mean probability and ascending shopper key for ties. Abort on any product discrepancy with D17 pairs, roster overlap, or failure to reproduce 728 launches and original/expanded 361/357 per source.

Use the existing chronological extension and audience_rule.refit. Predict January lists from December only. Fit one standardized ridge per source on January offer minus outgoing first buyers, with intercept and alpha equal to January launch count. Inputs concatenate the two 20-shopper means of all 20 base ranker features and HGB probability. Source is constant per comparison. Freeze selectors, refit HGB on December and January and use for all three later dates. Switch if predicted gain is strictly positive. Also switch on strictly larger summed HGB probabilities, or for all launches if the immediately previous completed cohort gained in total from switching (January first, then February and March). Ties keep. Nearby summed probabilities should always favor keeping or tie by construction.

Report top-100 hit totals for each policy, switches and exact expected totals after uniformly permuting switches within date, preserving counts. Compare pooled policies, never combine date-specific winners. B1 predicts ridge at or below better fixed. B2 predicts the best of keeping, replacing, summed probabilities, previous and ridge equals the better fixed total. B3 predicts strictly positive expected incremental hits over that strongest policy at 70% symmetric weighted accuracy. For sensitivity s and specificity t on the 50/60/70/80/100% grid, report keep hits + sG − (1−t)H − best, where G and H sum positive and absolute negative launch differences. This hypothetical skill curve cannot establish practitioner skill. The best observed policy is an ex post comparator.

From research, synthetic check and then, only after registration, development command

```sh
OMP_NUM_THREADS=2 .venv/bin/python -m pytest -q tests/test_audience_auto.py
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 .venv/bin/python scripts/audience_auto.py
```

Each date writes cumulative auto_predictions.csv and auto_nearby_cards.csv / auto_tower_cards.csv under runs/next before reading that date's outcomes. Cards follow audience_packet.read_features, with category codes and launch product key only, no shopper identifiers or outcomes. auto_launches.csv and auto_summary.csv follow all checks. Only synthetic tests run during preparation. Full-run memory unmeasured. One development origin at a time, inherited DuckDB 600 MB limit.

## Registration 27 • precision under assumed accuracy

Written before scoring. This is a sensitivity analysis for zero feedback. The input contains development outcomes, no advice. No estimate of actual human skill or independent partner count follows from this exercise.

**Predictions.** P1 and P2 predict that with 728 tower answers the chance of passing all three comparisons stays below 50% at 60% correctness and below 80% at 70% correctness, respectively, in each dependence model. P3 predicts that at 50% correctness neither joint nor shuffle rejection exceeds 8% in any source, size or dependence model. A single violation fails the corresponding prediction. Flag any individual fixed comparator with rejection above 8% when its population contrast is nonpositive. Treat a flagged cell as unreliable for planning. Thresholds screen for gross miscalibration and are fixed before scoring.

**Design.** Run tower and nearby separately. For each 100, 300, 728 and 1,500 answers generate 4,000 trials from seed family 91372. The same trial draws serve all correctness scenarios. Each independent block draws one historical date with probability proportional to its launch count, then four launches with replacement from that date. This assumes a fixed mix of historical regimes and independent new blocks, even when a product or date recurs. It cannot estimate common future shocks or uncertainty about the original mix. Each answer switches the entire final 20 slots or keeps them. Score d = offer − old = W − L, including zeros. Ignore the slot-level flags when defining useful switches.

- Independent decisions represent N hypothetical businesses with one launch each. Shared errors represent N/4 hypothetical businesses with four launches each. Thus 728 answers correspond to 728 or 182 businesses. Both analyses use N/4 independent blocks because the shuffle couples four answers. The shared case also restricts the shuffle to one business.
- Draw a uniform variate per launch or a single shared variate per block. Below p choose the policy with more hits, otherwise choose the worse policy. Ties use independent fair coins. Sensitivity and specificity both equal p on non-ties regardless of magnitude. Use 40% as a harmful reversal, 50% as chance, 60% and 70% as scenarios. Shared mistakes are perfectly correlated on non-ties. Real drift or selective errors on large gains could be worse.
- Early customer counts are context. No early labels are collected, simulated for learning or counted as replications. Even 20 audited labels per business would leave the independent business count unchanged. A later learning study would need separate holdout accounts and a new analysis.

**Test.** For each block with actions a (replace = 1), compute D = sum(d), A = sum(ad), and three differences A, A − D and A − mean(a)D. The last averages all permutations within the block, preserving exact replacement volume and date. It tests advantage over the conditional shuffle mean. If every advantage has positive sample SD and its mean exceeds the one-sided 95th percentile of Student t with N/4 − 1 degrees of freedom times its block standard error, count a detection. The conjunction is an intersection-union test. Its nominal 5% level depends on the component approximations. Sparse blocks can make them inaccurate.

Report all three marginal rejection frequencies and their joint frequency as fractions. Maximum Monte Carlo standard error per cell is 0.00791. At chance the shuffle contrast has mean zero, but one fixed policy can genuinely lose to random choice. For positive and absolute negative hit totals G and H, expected advantages over keep and replace per launch are [p(G+H)−H]/728 and [p(G+H)−G]/728. Apply null checks only to true nulls. A low joint rate at chance can coexist with poor marginal calibration. These simulations do not validate the test for arbitrary populations.

**Decision.** Below 80% joint detection at a proposed accuracy and sample size, treat that design as insufficient under the stated assumptions. Above that threshold still require worthwhile absolute value, independent partner blocks, a strong automatic comparator and credible prospective accuracy before recommending a study.

Run from research after lead registration. The test command uses synthetic fixtures only.

```sh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_audience_precision.py
.venv/bin/python scripts/audience_precision.py runs/sprint/d17/pairs.csv
```

Synthetic checks passed (4 tests). Development scoring left to the lead.

## Scoring (written after the run) • 26–27, 90e56ba

### 26 • A simple policy was better than the fitted chooser

**B1 and B3 hold and B2 fails on both sources.** All saved per-launch pair counts reproduced exactly. Total first buyers among the full 100 slots, with actual number of switches in parentheses. Dates are displayed in chronological order.

| Decision rule | Learned retrieval | Ranks 101–120 |
|---|---:|---:|
| Keep |361 (0)|361 (0)|
| Replace |363 (728)|370 (728)|
| Higher summed scores |368 (304)|361 (0)|
| Previous finished cohort |360 (490)|372 (250)|
| Fitted ridge |362 (615)|358 (195)|
| Perfect knowledge |395|405|
| Hypothetical 70% correct |375.2|381.3|

For learned retrieval the summed scores won with 108, 146, 114 hits by date. Its within-date random-switch expectation was 361.29 total. The previous-cohort rule won for nearby ranks with 112,142,118. This switches whole dates and its matched expectation is identical. Summed scores for nearby ranks always keep by construction. Ridge achieved 106,143,113 and 110,142,106 versus matched random totals 362.77 and 362.97 respectively. The best observed policy was selected in hindsight from these alternatives. This is a descriptive hurdle and the sparse January ridge is not an exhaustive model of what the card features can predict.

At the assumed 70%, gains above each source's strongest automatic rule are 7.2 and 9.3. If a user can choose either source, compare with 372 across both. Gains shrink to 3.2 and 9.3. This cross-source comparison is additional arithmetic, outside B3. Even with perfect foresight the gains above 372 are only 23 or 33 across 728 decisions. At the [illustrative partner economics](../docs/partner-feasibility.md) of 10 extra hits per 100 answers, both designs fall short. Real business costs and outcomes remain unknown.

### 27 • A likely positive point estimate can still be an inconclusive study

**P1, P2 and P3 hold.** Percentage of 4,000 simulated studies clearing all three one-sided comparisons. Ranges span the two error models. These are scenario outputs, not uncertainty intervals. At 50% correctness the maximum joint and shuffle rejection rates were .375% and 5.95%. No specified null flag fired. At 40% the maximum joint rate was .125%.

| Launches | Tower 60% | Tower 70% | Nearby 60% | Nearby 70% |
|---|---:|---:|---:|---:|
|100|1.05–1.10|3.03–3.15|.88–1.53|3.05–4.55|
|300|2.80|14.98–15.73|2.43–3.43|15.40–15.90|
|728|6.88–7.75|43.65–47.83|6.50–6.65|40.30–45.03|
|1,500|18.43–20.25|82.33–86.08|13.23–13.53|72.55–76.98|

Only the 1,500-launch tower design at assumed 70% crossed the planning threshold. This requires either 1,500 distinct businesses or 375 sharing errors over four launches, under the simulation's assumptions. These are hypothetical units, not partners in hand. The comparisons test positive gains against two fixed policies and matched shuffling, without requiring a cost threshold or victory over the strongest automatic system. Registration 25 evaluated the probability of a positive point difference on a fixed panel. Here we require statistical separation across newly simulated blocks. Neither establishes that these decisions are learnable.

## Registration 28 • recorded forecast chronology and concentration

15 Dec 2026. Proposed follow-up frozen in scripts/forecast_integrity.py before archive access by this reviewer. No empirical results here. This reuses the original cohort and scores, so treat it as exploratory. Preserve every F decision and exclusion.

### Predictions

* **I1** predicts exact reconstruction of a nonempty matched cohort, labels, family, future indicator, opening date and donor IDs. Both full and prefix reconstructions must reproduce A, B and misplaced A to absolute tolerance 1e-12. Require identical selected ten records for every target and used donor, unchanged matches and zero selected flags. Any violation fails.
* **I2** predicts strictly positive mean binary Brier reductions for both panels against each of rate, text and misplaced A after deleting the largest proxy component by matched question count. Break ties by smallest string family ID. Delete target rows only, retaining saved controls, history and donor links. An empty remainder or any nonpositive gain fails.
* **I3** predicts all six reductions strictly positive in every calendar year of target opening, requiring at least two years. Any exception fails. Report every year including small groups. I2 and I3 require full reconstruction agreement. They describe concentration even when prefix or identity concerns prevent a timing interpretation.

### Audit rules

Recheck all six pinned hashes locally. Count timestamp shape, calendar validity, forecast-day disagreement and integer spellings by survey file before filtering. Missing counter keys mean zero. A numeric forecast ID within survey year must describe one question, user, timestamp, day, arm, type and ID spelling, with at most one row per option. Check even outside potential donors. Compare user spellings across retained donor rows after stripping leading zeros. A selected flag marks a non-ASCII-integer or conflicted selected ID, a user alias, or **any** invalid timestamp or valid timestamp with discordant date for that question-user, including later updates. Padding alone is descriptive. Do not merge IDs or change primary filters.

Recreate F's first record for each literal question-user across all four files, including its empty-string sentinel for malformed stamps. Independently restrict the same stream to calendar-valid timestamps through 23:59:59 on opening day +2, keeping even pre-opening records before selecting the first. Apply frozen pair checks to both streams. Retain at most three rows per earliest tie since any third forces rejection. Recompute each potential donor at its own cutoff, then rerun matching on that pool. Count invalid records dated beyond cutoff separately using parsable forecast dates as clues only. Missing or impossible timestamps cannot establish actual arrival order. The prefix tests dependence on the final export, with no certification of ingest time, zone, individual identity, original wording or event onset.

Report first exclusions overall and for literal future windows, date parse failures including missing values, and donor window losses by first reason. Show retained counts after requiring stable target, donor and match with no selected flags, including surviving future questions. This last subset is diagnostic only. No rescoring selected subsets to rescue F3. Controls use saved rate and text probabilities without refitting or independently verifying those models. Record score CSV hash for provenance. Missing inputs, hash failures or processing errors block assessment.

### Reproduction from research/

Only the first command after export was exercised here. Six synthetic tests passed. Run the second only after registration is committed and the original score file exists. Use local temporary disk with room for SQLite tables and indexes. CPU only, 32 MiB database page cache, disk-backed sorting, streaming survey rows and bounded ten-record pools per question. Peak RSS target below 1.5 GB remains unverified on archive scale. Check maximum resident set size with macOS time. Output contains aggregates and the largest component ID.

    export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
    .venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_forecast_integrity.py
    /usr/bin/time -l .venv/bin/python -B scripts/forecast_integrity.py > runs/next/forecast_integrity.json

## Registration 29 • how much opportunity can pure noise produce?

The 22 and 26 scores are known. A reviewer asked whether any panel with sparse purchases would give a valuable perfect chooser. Test this with a deliberately simple reference distribution. Freeze the number of first buyers among the forty distinct accounts of each launch. Reallocate purchases uniformly at random within those forty slots. Generate 50,000 draws, seed 28121, treating launches independently. Preserve zero rows. Recompute the best fixed choice within each draw. Hold the historical actions fixed even where they depended on earlier outcomes. This is a reference for the magnitude of hindsight selection, not an exact test of historical policy performance. Shared buyers, conditional purchase propensities and timing can violate exchangeability.

N1 predicts the observed gain of perfect selection above the pooled best fixed lies inside the central 95% reference interval. N2 predicts that gains of the observed source-specific leaders above the better fixed choice are at most the reference 95th percentile. Use summed scores for tower and previous date for nearby. Report both predictions separately per source. The leaders were chosen using this panel. A high percentile would still require fresh trials. Run `.venv/bin/python scripts/audience_noise.py`.

## Scoring (written after the run) • 28 and 29

### 28 • Recorded prefixes reproduce predictions, while the identifier check fails

I1 fails, I2 holds, I3 fails. The original 131 scored questions, labels, panels, matches and probabilities reproduced. No panel among 142 with enough eligible responses changed after discarding later records. No malformed timestamp or date disagreement appeared among 167,172 retained question-user groups. The selected identity screen flagged 83 target rows and 83 donor rows, leaving 48 jointly unflagged. That is a failure of the strict check. It does not establish corruption. The numeric parser only accepts unsigned digits and the first survey file contains negative integer forecast IDs. Of 308,232 rows in that file, 308,230 failed that spelling criterion. Other files also have reused IDs under the specified key. No score was changed to compensate.

Across 210 candidate donor prompts, 191 lacked the literal date window and 19 started the specified window too early. All 617 opening and planned closing dates parsed. Unparsed suspension and closure fields including missing values numbered 35 and 119. A timestamp sanity check cannot establish when an event became knowable.

Deleting the largest matched family (15 questions) leaves positive reductions for all six comparisons. For panels A/B, reductions versus rate were .0053/.0061, text .0183/.0191 and misplaced .0094/.0102. The pooled signal is sensitive to year.

| Opening year | Questions | Rate minus A / B | Text minus A / B | Misplaced minus A / B |
|---|---:|---:|---:|---:|
|2011|40|.0554 / .0598|.0564 / .0607|.0661 / .0704|
|2012|85|−.0074 / −.0028|.0066 / .0111|−.0061 / −.0016|
|2013|6|−.0448 / −.0650|−.0302 / −.0504|−.0273 / −.0475|

No later opening year met the original inclusion rules. Do not interpret the small 2013 cell as a performance trend.

### 29 • Random allocations produce a similar ceiling

Both N1 and N2 hold for each source. The learned retrieval comparison produced 32 possible additional hits over the stronger fixed policy. Random assignment of the same buyers among the forty slots gave a mean of 31.27, median 32 and central 95% range 25–36. For nearby ranks the observed 35 compares with mean 34.06, median 34 and range 27–39. The summed rule gained five over best fixed and the previous-date rule gained two. Both reference 95th percentiles were five.

**Implication.** The oracle knows realized purchases. Even exchanging completely indistinguishable groups creates hindsight gains. The 70% scenario effectively assumes the very skill under investigation. A future screen should use an out-of-time choice and require a deployable improvement before calling a pattern predictable. These calculations cannot rule out extra information held by a real practitioner.

## Registration 30 • forecast identifier spelling

Post-audit diagnostic. Keep 28 as scored. Compare the identical replay with forecast IDs accepted as optional minus followed by ASCII digits, canonicalized with integer conversion. User IDs, raw spellings in the collision key, selected responses and all other checks remain unchanged. S1 predicts more than 48 jointly stable rows, S2 predicts no changed panel probabilities on 131, S3 predicts fewer than 1% unparsable forecast IDs in each of the four files. Score independently. No new exclusion-based performance tests. Run `.venv/bin/python scripts/forecast_signed.py`. A spelling change alone cannot certify identity.

## Scoring (written after the run) • 30, 0f4a66a

S1, S2 and S3 hold. Accepting negative forecast IDs raised the number of jointly stable matched rows from 48 to all 131, with zero changes to forecasts or donor matches. The count of forecast-ID values outside the signed format was 2/308,232, 2/435,624, 8/713,820 and 7/1,685,784 across the four files. The original I1 failure is documented above. The additional replay locates the selected flags in the unsigned spelling assumption. Other rows still have repeated identifiers under the audit key. This does not validate prompt versions, onset or participant identity. Strict future-window coverage remains zero. No outcomes were rescored to change a decision.

## Review and handoff

See the [first decision memo](../docs/audience-checkpoint.md) for the main result, costs and remaining tests and the [prior-art challenge](../docs/audience-related-work.md) for six adjacent lines of work. The 12 assignments covered type preference, archived forecasting, grouping, independent exact calculations, illustration cards, a timing review, partner feasibility, automatic selectors, precision simulation, chronology replay, prior work and adversarial review. Each implementation was reviewed and registered by the lead before decisive scoring.

**Run details.** From research use OMP_NUM_THREADS=2, OPENBLAS_NUM_THREADS=1 and VECLIB_MAXIMUM_THREADS=1. The new scripts consume the ignored D16/17 files described in [discovery_sprint.md](discovery_sprint.md). Create runs/next before redirecting outputs. All inputs and per-launch outputs stay outside git. Reproduce registration 23's additional calculations with the mapping below. The auto column in audience.csv counts hits. Only auto_switch carries the binary action.

```python
import pandas as pd
from scripts.bundle_ceiling import screen
x = pd.read_csv("runs/next/audience.csv")
rows = x[["date", "product", "lost", "entering", "auto_switch"]].rename(
    columns={"lost": "old", "entering": "offer", "auto_switch": "auto"})
print(screen(rows.assign(source="preference")))
```

For registration 24 the score command writes the audit as well. Redirections for the two replays should use separate files so that the original remains available. Pandas warned about set_index verify_integrity in registered validation. All comparisons completed. Maximum observed retail scoring process RSS was about 1.88 GB locally.
