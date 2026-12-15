# Can a person's forecast improve prediction of a new relationship?

15 December 2026 • Separate archive, development only. [Earlier work](field_sprint.md) did not observe anyone's forecasts. Here the individual predicts their own stars for an unseen movie. The event of interest is a later **recorded rating** of that film by that respondent. This is a proxy for the event and is explicitly a different question from predicting the number of stars, viewing onset, another person's behavior or a sales lead.

## Registration 40 • Eligibility and clocks only

**Prior evidence.** Aridor, Gonçalves, Kong, Kluver and Konstan, [RecSys 2024](https://doi.org/10.1145/3640457.3688158), §§2–4 describe elicitation, selective response and a link to viewing. Chen, Zheng and Zhu, [2026 preprint](https://arxiv.org/pdf/2611.06696), §§6.3–6.4 and Appendix A study rating accuracy, use an incidence propensity, and report a five- to six-hour clock issue. The general association and timestamp problem are prior results. This proposed test asks about *incremental, forward decision value* over a history-based policy with equally informed controls.

**Provenance.** Use the original [GroupLens Beliefs archive](https://grouplens.org/datasets/movielens/ml_belief_2024/) and compare against the 2025 update, under the publisher's [research terms](https://files.grouplens.org/datasets/movielens/ml_belief_2024_data_release_2_README.txt). Acknowledge Aridor et al. in any publication. No endorsement. Keep rows private. Commercial use requires separate permission. From research/ download [original](https://files.grouplens.org/datasets/movielens/ml_belief_2024.zip) and [update](https://files.grouplens.org/datasets/movielens/ml_belief_2024_data_release_2.zip) to data/field/ using their original filenames. Before registration the lead checked headers and digests only. Neither version's hashes for the three relevant files match the published MD5s, though the two downloads match each other on those bytes. The ratings clock column is tstamp. The belief file uses movie_idx where the README lists month_idx. Discard that field. Pin both ZIP SHA-256 digests in scripts/belief_panel.py, require identical digests on all three streams across releases, exclude additional users and movies metadata. Stop for any changes. This resolves reproducibility for those specific bytes only.

**Clock check.** On unique person-film keys in both seen responses and ratings, restrict to identical stated stars. Compare fractions within 60 seconds using raw timestamps and using rating times interpreted as US Central wall clock. Resolve the repeated hour to standard time, nonexistent hour to next valid time. Keep the prompt clock as given. Use adjusted history times for structural counts per Chen et al. Record final times and repeated rating keys. The paper says prompts and inputs were logged. The README does not establish that tstamp always records submission, whether a response changes an earlier row or when the platform prediction was computed. Check within-person time collisions. An archive replay can proceed with caveats. A verified live forecasting claim requires better provenance.

**Roster.** At each UTC month start T from April 2023 through April 2024, take the first complete unseen report per person and movie ever, in the preceding month at least 24 hours before T. Require valid half-stars and integer certainty 1–5. Exclude ambiguous tied first responses, prior seen reports and ratings through T. Include people who later go inactive. No looking at later ratings of target pairs for this screen. Count capacity for disjoint pairs with different expected stars, within month and recorded source, fixing person or fixing film separately. Count the smaller of half group size rounded down and size minus largest star multiplicity. This is an upper bound before additional matching.

**Predictions.** B1 ≥5,000 eligible pairs. B2 ≥500 distinct people. B3 ≥500 disjoint within-person pairs. B4 ≥500 within-film pairs. B5 at least one complete response shares an exact timestamp with another row for that individual. B6 alignment improves the 60-second fraction by more than 50 percentage points. Each holds exactly as stated. B1–4 and B6 required to advance to a registered descriptive model screen. B5 is diagnostic. No outcome fit, forecast comparison or model selection here. Only completed follow-up windows are eligible for future scoring.

Run `.venv/bin/python scripts/belief_panel.py` after commit. See tests/test_belief_panel.py for synthetic checks. The accompanying graph feature library uses synthetic tests only in this step.

Pre-run clarification. As Chen et al. flag invalid rating codes, only actual half-star ratings from 0.5 to 5 qualify as ratings for this and subsequent screens. Count excluded rows.

### Scoring (written after the run) • 40 input stop at 8c30887

The first run stopped before any counts or decisions. Contrary to the README's seconds description, the belief timestamp was a date string. A format-only check on the first two timestamps per file found calendar strings with second precision in beliefs and ratings, ten digits in recommendations. Amendment before retry. Parse those two files strictly as naive year-month-day hour-minute-second strings, expressed as seconds from 1970, then apply the registered Central clock adjustment to ratings. Preserve the original treatment of recommendations and all predictions.

### Scoring (written after the run) • 40 retry after 6dc5745

B1–6 hold. This qualifies for a **descriptive** test on a reused historical archive. Among 3,004,084 records, 2,967,057 are skips, 8,565 seen and 28,462 complete unseen responses. All 28,462 share an exact timestamp with other records for that user. 18,389 also share one with a skip. Treat this time as a possible batch or prompt timestamp. It cannot independently establish exact answer availability.

The 5,127 anchors have a median absolute difference of 17,978 seconds before clock alignment and 42 seconds after. Shares within a minute rose from .059% to 65.145%. This replicates the direction of Chen et al.'s warning and still leaves material deviations. From the main rating file 1,796,328 valid rows remain, including 278,327 rows beyond the first per key. Excluded 249,796 invalid codes. Last valid rating May 6, 2024 UTC, last recommendation April 30, 2024 UTC. Archive dates span the horizons. Coverage of every person's activity remains unknown.

After the filters, 23,373 pairs for 2,915 respondents and 7,197 films remain. Sources 1/2/3 contribute 8,727/11,091/3,555, with no null platform score. Capacity before stricter controls is 8,159 disjoint pairs within people and 4,313 within films. From April 2023 to April 2024 inclusive, monthly denominators were 1,584, 2,156, 1,906, 1,426, 2,376, 2,023, 1,648, 1,787, 1,764, 1,466, 2,104, 1,565 and 1,568. No future incidence comparisons were computed for this screen. Runtime 6.38 seconds, peak RSS 1.95 GB.

## Registration 41 • Independent roster and label replication

Freeze before reading target incidence from the archive. Under registration 40's clock and eligibility rules, a hit is **any** valid rating on the same user-film pair strictly after T through exactly T+28 days inclusive. Keep inactive users and every unrecorded outcome as zero for this endpoint. History is a snapshot with imperfect reporting. The 28-day mark precedes the end of the released log at every origin.

Require two implementations (standard library with zoneinfo, pandas) to return identical monthly counts of pairs, people, films and hits, and identical SHA-256 over a canonical sorted serialization of every eligible month, user, movie and binary event. Hold only for exact agreement. Stop before model scoring on discrepancy. The verifier was written separately without reading the archive, panel code or model scorer. Keep all records and their digests local. Do not link identities across datasets.

## Registration 42 • What does an answer add when choosing one movie?

**Status and question.** The [related work](../docs/belief-prior.md) and registration 40 sizing are known. No follow-up hits on this cohort examined. Among already available unseen responses, how much does assigning each person's own forecast to the right movie improve prediction of which pair will next appear in the rating history? Here “next” means a record within a fixed horizon. Multiple movies can be recorded. No claim that anyone would rate a selected movie *because* it was selected. No cost or benefit per issued prompt can be inferred from the respondent sample alone. See [denominators](../docs/belief-cost.md).

**Training.** April–July 2023 supply the first four training cohorts. Evaluate every August 2023 through April 2024 origin. Refit on all cohorts with endpoints strictly before T. Each origin uses its own graph at the time. Use people who had a recorded response of either kind by then, strictly earlier valid ratings with each pair represented by its last valid stars, and recommendation history strictly before T minus one day. No later exposure variables. Both policies know that a complete answer exists and see exactly the same eligible candidates. Both know platform score and square, sampling source, age of the record, log candidate counts by respondent, film and respondent-second, previous recommendation volumes, pair recency and exposure, and prior unseen response counts and mean stars and certainty for the person and film **before the start of the answer month**. The archived platform score may be backfilled. Its time of computation remains unverified.

The graph control adds user and film counts, recency, 28-day counts, span, mean and shrunk rating, and collaborative features from weighted user cosines on the binary rating graph. Include neighbor mass, peak similarity, top-50 share and residual star estimate. See [graph code](../scripts/belief_graph.py) for transformations. The augmented model adds just the current expected stars, their square, and indicators for certainty levels 2–5. Use identical training-fold standardization and ridge logistic regression, C=.1. Empty-class training folds use the same Jeffreys-smoothed prevalence for both. No tuning. Clip fitted probabilities to [10⁻⁷, 1−10⁻⁷].

**Decisions.** Report mean Bernoulli log loss and its reduction in nats per 1,000 eligible cases. Count a single hit opportunity per user-month with two or more eligible movies. Pick the largest probability, breaking ties by ascending movie ID as an opaque string. Compare with directly selecting the highest platform forecast and highest expected stars, using the same ties. Include unchanged decisions and zeros. Report later hits captured, gained, lost and the ceiling for that same selection. These comparisons concern reuse of data already supplied. Report results by origin, by previous submitted unseen responses (0, 1–20, >20), and for records at least seven days old. Previous responses are not feedback labels.

**Content check.** Within each test month match disjoint pairs of rows before exposing outcomes. Exact constraints are same source and same prior pair exposure indicator. Three analyses additionally fix (a) user, (b) film, (c) user and exact prompt timestamp. Call the last a batch. Require distinct star-certainty vectors, baseline logit distance ≤.5 and platform forecast distance ≤.5 stars. Greedily match closest logits first, then stable lexical ID order. Swap both answer fields together at test time with the trained model fixed. Score own vs swapped and own vs history on exactly these subpopulations. Report pair counts and the number with one recorded outcome. Preserving general user tendencies or movie appeal separately cannot isolate a pure interaction or justify a permutation p-value. Matching discards many observations.

**Predictions and decision.** D1 and D2 predict positive pooled improvement over the graph control for log loss and total top-one hits respectively. D3 predicts positive log advantage over swapped responses within person. D4 and D5 predict nonpositive advantages over swaps within film and within batch. Each holds exactly as stated. Empty matches are unavailable. For a full advance require D1–3, strictly more top-one hits than both direct rules, positive seven-day log gain, and strictly positive pooled log gains on deleting each single user, film or origin with predictions frozen. Also require ten or more discordant pairs per matching method, with positive log gains over both controls for each method. Otherwise stop the full positioning and retain any narrower observation. These are development screens. No independence of linked rows, no significance claim. Even success cannot verify decision-time availability, establish the value of prompting, or support any claim about advisers predicting for other people.

From research/ after committing this registration run the following with two CPU threads. Stop on any digest or evaluation error and record the failure before fixing input or code. The aggregate report and every local row export stay under runs/.

```sh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p runs/field
.venv/bin/python scripts/belief_verify.py --labels > runs/field/belief_verify.json
.venv/bin/python scripts/belief_forward.py
```


## Scoring (written after the run) • 41–42, 50574d2

### 41 • All 23,373 keys and labels reconciled

The separate time and label implementations agreed exactly, including row digest, denominators, distinct users and films by origin and all 13 monthly incidence counts. The first four cohorts contained 11, 5, 5 and 4 hits, only 25 positive labels for the first fit. Test cohorts follow below. The code review found no prediction input using later ratings under the archive interpretation. The seen-report clock check can include keys that also occur as unseen reports. It is a timing diagnostic and never enters the model. The swap code receives no labels. Its input is programmatically restricted, although the driver has computed losses already. These checks cannot determine when a person actually submitted an answer.

### 42 • Answers changed choices and produced no net gain

**D1, D2, D3, D4 fail. D5 holds. Stop the full claim.** Both models selected 15 later records over 1,971 decisions from 1,618 people. They differed 447 times, gaining three hits and losing three. The best one-per-month selection with full foresight could capture 53. The original score differences alone imply that perfect selection between the two models' top choices could capture only 18. Of 16,301 eligible records, 74 had an event from 58 users on 73 films. The test pool spans 2,239 people and 4,066 films. The pooled mean log loss increased from .0265362 to .0265746. Small changes in these rare outcomes could materially alter the comparison.

Gain is baseline minus augmented log loss, multiplied by 1,000, positive for improvement. Choices allow one film per person and month with at least two eligible movies. The graph model includes the archived platform prediction. The cohort analyses repeat all decisions in each subset. They do not change the primary result.

| Origin or subset | Eligible | Events | Log gain | Choices | Changed | Graph | + answer | Gained / lost | Platform | Stars | Perfect |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Pooled|16301|74|-0.0384|1971|447|15|15|3 / 3|14|15|53|
|2023-08-01|2376|15|-1.1209|285|64|2|3|1 / 0|2|3|12|
|2023-09-01|2023|11|1.4101|223|43|2|2|0 / 0|1|2|7|
|2023-10-01|1648|15|-2.7063|203|55|2|3|1 / 0|2|3|10|
|2023-11-01|1787|2|0.2562|204|46|1|1|0 / 0|1|0|1|
|2023-12-01|1764|5|-0.0623|208|42|1|0|0 / 1|1|1|4|
|2024-01-01|1466|6|0.0719|207|43|2|1|0 / 1|2|2|4|
|2024-02-01|2104|6|0.8391|261|50|2|2|0 / 0|1|2|5|
|2024-03-01|1565|7|0.1353|194|61|2|1|0 / 1|2|1|6|
|2024-04-01|1568|7|0.7746|186|43|1|2|1 / 0|2|1|4|
|0 previous|11252|41|0.3603|1369|306|10|9|1 / 2|10|9|30|
|1-20 previous|2747|20|-1.4394|426|91|3|4|1 / 0|3|5|10|
|21+ previous|2302|13|-0.3151|176|50|2|2|1 / 1|1|1|13|
|≥7 days|13022|60|0.0597|1559|355|13|14|3 / 2|12|13|45|

Dropping one user, film or month with fixed predictions gave minimum **total** log gains of −1.849, −1.535 and −3.478 nats respectively. Keeping answers at least seven days old gives one extra hit and positive log gain. The no-prior-response group improves log loss but loses a hit. No subset substitutes for the pooled analysis.

| Exact match in addition to origin, source and exposure | Pairs | Users | Hits | Unequal outcomes | Log gain over graph / 1k | Log gain over swaps / 1k |
|---|---:|---:|---:|---:|---:|---:|
|user|3727|956|29|25|-0.3131|-0.3220|
|movie|1035|1004|4|4|0.3816|1.7004|
|slate|1803|813|14|14|-0.9415|-0.4720|

The only favorable content contrast fixed the film, and just four pairs had unequal outcomes. Only the within-user and same-batch comparisons had ten or more, and both signs were unfavorable. Correctly assigning the response did not meet the registered criteria. This is limited evidence about this policy on respondents, with very low event support even for thousands of answers. The full command emits aggregate outputs including frozen influence checks. Runtime 15.86 seconds and peak RSS 2.03 GB for the forward script.

## Registration 43 • Do answers predict stars on the very same cases?

**Follow-up after 42.** The incidence results and literature are known, as are the early labels from the original fits. Prospective star errors on this selected subset have not been examined here. This is a positive control for measurement, closely related to [Chen et al.](https://arxiv.org/pdf/2611.06696). It cannot rescue the failed edge-prediction gate.

Replay 41–42 and verify equal keys and probabilities to 1e−10. For the original 74 later events use the first valid rating in the same horizon, stopping on conflicting simultaneous first values. V1 predicts strictly lower mean squared error for own expected stars than the logged platform estimate on rows with an in-range platform score. Report excluded count. V2 predicts strictly smaller squared error with own expected stars than the partner's expected stars on later rated members of the original within-person matched pairs. Both partners need not have been rated. V3 predicts that adding own stars and confidence improves mean squared error from a small rolling ridge baseline. Score unavailable with no comparisons. For the fixed control to succeed require V1–V3, at least ten rated within-person comparisons, positive V1 after each single person, film and month deletion, and positive V1 among records at least seven days old.

For V3 use the same rolling cohorts with completed follow-up, restricted to rated pairs. Fit standardized ridge with intercept, penalty 10, clip to [.5,5]. Baseline uses platform estimate, graph neighbor estimate and shrunk user and film means. Add raw expected stars and certainty. Report errors, wins, losses, ties, dates, direct comparison with the graph star estimate and the additional swap diagnostics. Express squared errors in star². No inference about the unseen star value on nonraters. Report dates even for poor results.

## Registration 44 • Fixed-score sampling stability

Earlier pooled results known. Recompute 42's log and top-one contrasts from saved predictions. Draw 10,000 paired bootstrap samples over whole people, then over whole months, seed 20261215. Pool numerators and denominators before division. Include singleton-only users for log loss, counting undefined ratios and excluding them from percentiles. U1 predicts both 2.5 to 97.5 percentile ranges for log gain per thousand records include zero. U2 predicts the same for hit gain per thousand multi-film decisions. Hold iff stated, unavailable if either range missing. Neither axis addresses all dependencies or refits the model. No nominal confidence or significance claims.

## Registration 45 • How much can a perfect gate ever fix?

Post-result diagnostic on frozen 42 forecasts. A gate must select among available actions. The best unrestricted one-slot choice gets 53, versus 15 from the graph policy. The graph and augmented proposals together have 18 available hits, known from the gains in 42. Check all three totals and the two direct choices. For all 1,971 multi-candidate person-months, count how many have any subsequent hit among the first L proposals per policy, with L in 1,2,4,8. Keep all zero outcomes and original tie orders. Report graph, augmented, both, and all four policies (adding platform and own stars). Include graph plus each direct choice separately at L=1. Compare the graph prefix with the same per-decision number of unique films and the larger nominal 2L and 4L clipped to available films. This asks whether diversity adds reach beyond simply considering more movies.

H1 holds iff the union of four top choices leaves more than 19 of the 38 remaining recoverable hits unavailable. H2 holds iff at least one of four widths has no strictly positive coverage increment for the two-model union over the graph prefix of exactly the same unique width in each decision. Neither result authorizes changing any earlier gate. The perfect reranker still sees the future.

After commit, run from research/ with the same thread limits and private output directory. These follow-ups use 42's original frozen rows.

```sh
.venv/bin/python scripts/belief_value.py
.venv/bin/python scripts/belief_uncertainty.py > runs/field/belief_uncertainty.json
.venv/bin/python scripts/belief_support.py
```

## Scoring (written after the run) • 43–45, 8468ade

### 43 • People predicted their own stars better on movies they subsequently rated

**V1, V2 and V3 hold. The conditional positive control passes.** All 42 probabilities reproduced within tolerance and all 74 ratings had an in-range platform score. Differences below are reductions in mean squared star error, positive for better forecasts. The left-hand method is listed first. A win means strictly lower error on one record.

| Comparison | Rated rows | Left MSE | Right MSE | Reduction | Left / right MAE | Wins / losses / ties |
|---|---:|---:|---:|---:|---:|---:|
|Own vs platform|74|0.936|1.397|0.461|0.642 / 0.864|51 / 23 / 0|
|Own vs graph neighbors|74|0.936|1.193|0.258|0.642 / 0.790|44 / 30 / 0|
|Ridge with vs without answers|74|0.819|1.078|0.259|0.629 / 0.798|51 / 23 / 0|
|Own vs platform, ≥7 days|60|0.883|1.341|0.457|0.617 / 0.823|41 / 19 / 0|
|Own vs user swap|29|1.216|1.759|0.543|0.707 / 0.897|14 / 9 / 6|
|Own vs movie swap|4|0.375|1.562|1.188|0.500 / 0.875|2 / 2 / 0|
|Own vs slate swap|14|0.839|1.411|0.571|0.679 / 0.893|8 / 5 / 1|

The smallest **total** platform-minus-own squared error improvements after removing any one user, film and month were 27.21, 25.44 and 19.08 star² respectively. The within-person control spans only 21 people. The within-film subset has four ratings. The following are the full chronological results. The held-out dates are the same as for the event model. Conditional ridge uses only older rated outcomes.

| Origin | Past rated | Rated here | Direct reduction vs platform | Ridge reduction adding answer |
|---|---:|---:|---:|---:|
|2023-08-01|25|15|0.508|0.178|
|2023-09-01|40|11|-0.567|-0.277|
|2023-10-01|51|15|0.238|0.397|
|2023-11-01|66|2|0.061|0.056|
|2023-12-01|68|5|3.007|1.495|
|2024-01-01|73|6|0.529|0.280|
|2024-02-01|79|6|0.207|0.098|
|2024-03-01|85|7|1.183|0.471|
|2024-04-01|92|7|0.187|0.059|

**Interpretation.** The positive control agrees with the prior literature on predicting a person's own stars. The data support a narrower comparison of endpoints. On this archive, the very same responses reduced rating error in the selected rated subset and failed to improve the tested policy's pooled choice of which films would be rated. Errors on the other 16,227 pairs are unobserved for the star target. These analyses have different populations and loss functions, so neither an interaction test nor a proof of no effect follows. Timing, consistency with one's earlier answer and selective rating remain alternative explanations.

### 44 • Fixed-forecast sensitivity spans both directions

U1 and U2 hold. All 10,000 draws per axis had defined denominators. Recalculation reproduced the 16,301 rows, 74 events, 447 changes, three gains and three losses. Changed choices involved 416 people across nine months. The six nonzero hit differences came from six people and six separate months.

| Resampling block | Blocks | Log gain range / 1,000 rows | Hit gain range / 1,000 decisions |
|---|---:|---:|---:|
| Person |2,239|−.663 to .476|−2.513 to 2.524|
| Month |9|−.851 to .665|−2.588 to 2.421|

These are descriptive 2.5th and 97.5th percentiles for fixed forecasts. Nine periods, overlapping training sets, repeated users and common films limit inference. A tie in captured records does not establish equivalence.

### 45 • Much of the lost opportunity is outside the two proposals

H1 and H2 hold. Even choosing perfectly among the four single recommendations misses 27 of 38 recoverable hits. At one proposal each, combining the graph and augmented lists reaches three more hits than the graph's first choice. Taking the same number of unique movies from the graph alone reaches **four** more. Matching the candidate budget changes the interpretation.

A hit here means at least one future record appears anywhere in the shortlist for that person-month. Every row has 1,971 decisions. A perfect chooser can take at most one hit from each list. Gained and lost compare coverage against the graph prefix with exactly the same unique width on each decision. P is the graph policy, A adds the answer. All includes those plus raw platform score and self-forecast.

| L | Proposals | Slots | Mean width | Reachable hits | Same-width P | Gained / lost | Net |
|---:|---|---:|---:|---:|---:|---:|---:|
|1|p|1,971|1.00|15|15|0 / 0|0|
|1|a|1,971|1.00|15|15|3 / 3|0|
|1|p+a|2,418|1.23|18|19|0 / 1|-1|
|1|all|4,255|2.16|26|27|3 / 4|-1|
|1|p@2L|3,942|2.00|26|26|0 / 0|0|
|1|p@4L|6,756|3.43|30|30|0 / 0|0|
|1|stars|1,971|1.00|15|15|8 / 8|0|
|1|p+stars|3,221|1.63|23|26|2 / 5|-3|
|1|system|1,971|1.00|14|15|5 / 6|-1|
|1|p+system|3,115|1.58|20|23|2 / 5|-3|
|2|p|3,942|2.00|26|26|0 / 0|0|
|2|a|3,942|2.00|23|26|0 / 3|-3|
|2|p+a|4,486|2.28|26|26|0 / 0|0|
|2|all|6,691|3.39|33|30|4 / 1|3|
|2|p@2L|6,756|3.43|30|30|0 / 0|0|
|2|p@4L|9,953|5.05|36|36|0 / 0|0|
|4|p|6,756|3.43|30|30|0 / 0|0|
|4|a|6,756|3.43|27|30|0 / 3|-3|
|4|p+a|7,203|3.65|30|31|0 / 1|-1|
|4|all|9,381|4.76|43|37|8 / 2|6|
|4|p@2L|9,953|5.05|36|36|0 / 0|0|
|4|p@4L|12,320|6.25|47|47|0 / 0|0|
|8|p|9,953|5.05|36|36|0 / 0|0|
|8|a|9,953|5.05|37|36|3 / 2|1|
|8|p+a|10,287|5.22|39|38|1 / 0|1|
|8|all|11,871|6.02|46|46|2 / 2|0|
|8|p@2L|12,320|6.25|47|47|0 / 0|0|
|8|p@4L|13,927|7.07|52|52|0 / 0|0|

At L=4 the four-source set reaches 43 versus 37 at matched width, the largest observed favorable margin. There are multiple widths, sources and ties. This cannot establish which source helped, or whether a practical chooser could identify the six additional cases. The next diagnostic is explicitly motivated by this result.

## Registration 46 • Does the favorable width survive two cheaper controls?

Development ablation after seeing 45. The motivating L=4 was selected after looking. Keep all 1,971 decisions and all four widths, allow at most one hit, and change no learned forecast. For the human star ranking integrate uniformly over **all** ties at the inclusion boundary, keeping other tie orders fixed. Use the exact hypergeometric distribution of how many of the tied movies fall outside the already included set. For each possible count compute the chance of at least one hit, and compare alternatives of the very same realized width. Reproduce lexical tie totals before interpretation.

A1 predicts no positive expected gain at L=4 over a machine-only set. Take the graph and raw platform lists at L, then fill to the full union's per-decision size with earlier-ranked unselected films from the graph model. Both models have access to the responding candidate set and graph policy's historical features include past answers. “Machine-only” withholds current expected stars and confidence as direct ranking features. A2 predicts no positive gain at L=4 over retaining graph, augmented and platform lists, then drawing as many new films as the direct star ranking contributed uniformly without replacement among remaining candidates. Each holds iff its expected gain is nonpositive. This second control still uses the forecast through A and matches the number of distinct additions. Both controls condition on the realized width from all four scores. These are decomposition diagnostics, not independently deployable policies. Do not advance a model from these results.

Run `.venv/bin/python scripts/belief_diversity.py` after registration. A synthetic test compares every expected value with literal enumeration on small panels.

### Scoring (written after the run) • 46, 8d8160e

**Both predictions fail.** At the selected width four, the four-source union still covered 2.60 more decisions than graph and platform with graph backfill and 3.01 more than replacing the unique additions from direct stars at random. These comparisons integrate boundary ties exactly. Replacing the observed 43-hit ceiling by its expectation over ties gives 40.97. This diminishes, without removing, the descriptive difference.

| L | Decisions tied at boundary | Fixed lexical / backfill | Expected slots | All sources | Graph + platform filled | Other three + random fill |
|---|---:|---:|---:|---:|---:|---:|
|1|742|26 / 29|4,243.15|25.70|27.97|24.82|
|2|711|33 / 31|6,704.41|34.05|31.67|32.48|
|4|590|43 / 39|9,393.29|40.97|38.37|37.95|
|8|302|46 / 46|11,878.70|46.67|45.54|44.94|

At width one the full union loses to graph and platform backfill. At width four each source supplies up to four films, producing a variable final width. The matched baselines use that same width and neither measures the value of a self-contained fixed-capacity ranking policy. Carry only the question to the next test.

## Registration 47 • Would a reserved slot work at fixed capacity?

Motivated by 45–46. Same panel, repeatedly examined. Last development test of this shortlist idea. The primary width four is motivated by the preceding descriptive difference. Here four is the **total budget**. This question and estimator differ from the preceding per-source width. No fitted weight or reranking after looking at scores. No changes to earlier conclusions.

Retain all 1,971 person-months with at least two candidate films, including cases with no subsequent rating. For total budget K in 1,2,4,8, use the smaller of K and candidate count. Freeze all but the final slot according to graph probability, breaking ties by opaque film ID ascending. Fill the one remaining slot from all unselected films, comparing graph probability, augmented probability, own expected stars, logged platform score and a uniform draw in expectation. Resolve all second-stage ties by graph order. Even K=1 can thus differ from 42 for direct forecasts. Report the number with more candidates than slots, changes, gains and losses over graph, total ratings captured (primary) and person-months with a rating captured. The latter counts at most one and may hide displacement of a second hit.

At K=4, F1–3 predict the expected-stars slot captures strictly more total recorded ratings than the graph, platform and uniform alternatives respectively. F4 predicts fewer than ten hit differences against the graph. F5 requires all deterministic pooled counts and the two uniform expectations to reproduce in an independently written scorer at every width (exact integers, absolute tolerance 10⁻⁹ for expectations). Stop on discrepancies. For further study require F1–3 and F5, at least ten discordances, a strict win over augmented probability and all gains positive against each comparator after every single user and month deletion with fixed predictions. Show all widths and dates versus graph. No practical or causal deployment claim. Do not use other widths to reopen a failure.

```sh
.venv/bin/python scripts/belief_fixed_audit.py > runs/field/belief_fixed_audit.json
.venv/bin/python scripts/belief_fixed.py > runs/field/belief_fixed.json
```

### Scoring (written after the run) • 47, 2bb8470

**Stop.** F1, F3, F4 and F5 hold. F2 fails. With four total slots, choosing the last by expected stars captures 31 ratings versus 30 by graph and 32 by platform score. The 561 replacements gained two ratings and displaced one. After omitting a single person or month, the smallest increment over graph was zero. Gains over platform reached −2 on a deletion. Only three decisions had unequal last-slot outcomes against graph. All 1,971 decisions remain in each row.

| K | Slots | More films than slots | Graph | Augmented last | Own stars last | Platform last | Uniform expected hits | Changed | Gained / displaced |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|1,971|1,971|15|15|17|15|8.306|963|7 / 5|
|2|3,942|1,541|26|24|24|22|21.175|813|2 / 4|
|4|6,756|1,058|30|29|31|32|30.112|561|2 / 1|
|8|9,953|433|36|35|38|37|35.642|280|4 / 2|

All four deterministic rules have identical counts for total hits and person-months with at least one hit within each rule. Expected covered counts for uniform choices are 8.306, 21.132, 30.031 and 35.497. Direct forecasts at K=1 gain two compared with registration 42's lexical ties when ties instead favor the graph. Both additional hits above graph are in August. The table below shows every monthly contrast between own stars and graph on this development replay.

| K | Aug | Sep | Oct | Nov | Dec | Jan | Feb | Mar | Apr |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|2|0|0|0|0|0|0|0|0|
|2|-1|1|-3|0|0|1|0|0|0|
|4|0|0|-1|0|1|1|0|0|0|
|8|0|0|0|0|1|1|0|1|-1|

An independent implementation using standard-library CSV parsing reproduced all registered counts, including decisions and capacities. Uniform totals agreed within 10⁻⁹. The primary parser warned that pandas plans to remove its float_precision argument. The run completed and the independent parser agrees. Equally wide shortlists, the actually deployed choice and its opportunity ceiling answer different questions. This closes the proposed MovieLens shortlist tests.

See the [decision memo](../docs/field-decision.md), [two-page brief](../docs/field-brief.pdf) and [prospective protocol](../docs/belief-pilot.md). The latter is a proposal with synthetic tests only.

## Registration 48 • Could a company-level study be informative?

16 December 2026 KST. **Synthetic planning only.** Model independent companies, each contributing a single net hit difference D equal to +1, −1 or 0 for a 20-card batch. This is a sensitivity model for one net change at most. A five-slot list can in fact change by more. Do not discard larger gains or losses in a real study. Use its observed company-level distribution to plan the follow-up. No event rate or effect size is estimated from MovieLens, the synthetic demo or a startup.

Let q be the chance of any net hit difference and r the chance the assisted choice wins conditional on such a difference. Expected net value in hit units equals q(2r−1)−c, where c is the aggregate elicitation cost across twenty cards divided by the economic value of one captured hit. If it is nonpositive, additional companies cannot turn this policy profitable in expectation.

Take a single fixed sample size N. The informative count M is binomial(N,q), and wins W given M are binomial(M,r). At c=0 use the exact one-sided sign test at .05. At positive c take individual one-sided 97.5% Clopper–Pearson lower limits for q and r, conditional on M for the latter. Accept evidence of positive value only when the lower bound for r exceeds .5 and the product of the lower q with twice the lower r minus one in parentheses exceeds c. At M=0 never pass. The union bound gives a conservative test. Compute the probability of passing by integrating binomial tails over all M. Individual grid sizes are separate fixed designs. Do not repeatedly peek or stop when a result becomes positive.

Use q=.05,.20,.50,1, r=.60,.70,.80 and c=0,.05,.10. Evaluate N=5,10,20,40,50,100,200,500,1000,2000,5000 and report the first grid value reaching 80% power, if any. P1 expects no cell with q≤.20 and zero cost to reach .8 at N=50. P2 expects power >.75 at N=100, q=.50, r=.70, c=0. P3 expects no tested N≤200 to reach .8 at q=.50, r=.70 and c=.10. Each holds exactly under that condition. A price change also changes which test is used, so the contrast is not a pure estimate of cost sensitivity. This is a one-comparator calculation only. Actual studies must preserve larger changes, multiple comparators and dependence. Run `.venv/bin/python scripts/belief_planning.py` after registration.

### Scoring (written after the run) • 48, 5765d84

All three predictions hold. At N=50 with at most 20% informative companies, the largest zero-cost power on this grid is 48.47% (r=.80). For q=.50, r=.70 and N=100, zero-cost power is 86.86%. With c=.10 the largest power for that q,r at tested sizes through 200 is 37.10% at N=200.

The table gives **first tested size** reaching 80% for each assumed cost. The size grid is coarse and binomial thresholds are discrete. A dash indicates no such grid point through 5,000. ‘No margin’ means expected net gain is nonpositive under those assumptions. The script emits the full grid, including impossible cost scenarios.

| Chance of a difference q | Win given difference r | Zero-cost power at 50 | c = 0 | c = .05 | c = .10 |
|---:|---:|---:|---:|---:|---:|
|5%|60%|0.69%|5000|No margin|No margin|
|5%|70%|1.56%|1000|No margin|No margin|
|5%|80%|3.17%|500|No margin|No margin|
|20%|60%|8.62%|1000|No margin|No margin|
|20%|70%|23.40%|500|5000|No margin|
|20%|80%|48.47%|100|500|—|
|50%|60%|20.21%|500|2000|No margin|
|50%|70%|58.13%|100|200|500|
|50%|80%|91.30%|40|100|200|
|100%|60%|33.56%|200|500|1000|
|100%|70%|85.94%|40|100|100|
|100%|80%|99.75%|20|40|40|

**Implication for recruitment.** If 20% of companies supply nonzero differences and the founder policy wins 70% of them, zero-cost power is 23.40% at 50 and 78.60% at 200. The 500 entry is the next evaluated size. The minimum could be lower. At that q and r the gross expected gain is .08 hit per company. A cost equivalent to .10 hit would already exceed it. These assumptions do not estimate any founder's ability. At N=5 the zero-cost one-sided .05 sign test can reject only with five wins out of five companies. The proposed five-company study is intended to reveal workflow problems and informative opportunity. A convenience sample this small provides unstable rates. Report the full distribution of paired hit differences, including values beyond one, and evaluate a range of rates and costs before sizing an efficacy study.
