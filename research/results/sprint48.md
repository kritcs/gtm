# Discovery sprint • 15–17 December 2026

## Registration 1 • saved rankings and public registry feasibility

Before scoring. Exploratory development only. The existing RelBench results informed the questions, including 245/269 own-thread hits across *all* Stack hits. The TG-JEPA blog informed the direction. These are reused datasets. No expert, LLM, lockbox, deployment or causal claims. Keep the July 2026 Rust confirmation period sealed. No paid compute. Separate registrations required before further outcome-driven comparisons. All outputs outside git except aggregate scientific reports.

1. **T1** On the full finite saved validation rows for scratch seeds 5–9, both Wiki v2 and UCI have some repeat links among low-history events and mean low-history repeat MRR exceeds low-history new MRR by >.05 on each dataset. Require both. Report four cells, per-seed differences and comparisons with matched JEPA. Align by event, time and group, use identical finite rows. Validation can be used for checkpoint selection. No claim of significance. The count variant needs ranks before and after masking all repeat negatives on identical examples. If unavailable, leave that prediction unscored.
2. **S1** On Stack user-post-comment, >75% of saved ID-GNN hits in the previously defined residual novel slice (neither direct repeats nor top co-occurrence neighbors) are in the user's own threads as defined in audit_stack_ownthread. **S2** For residual novel positives outside own threads the original-list MAP@100 ×100 is <2.0. Require nonempty denominators. Also report existing-at-origin versus future posts, own share of positives, and the top-100 performance bounds when removing prior comments and own threads. Show the contribution of known hits, compacting ranks within the saved prefix, and the best possible refill from unseen ranks. No access to deeper scores assumed. Time convention <= T as in the existing audit. Count unavailable future items separately. Descriptive only.
3. **R1** Rust index snapshot 81e0afe5c6c301bc3e04a7e91923e632bb06dd7b, streamed without unpacking. Retain only timestamped releases strictly before 2025-09-29 00:00 UTC. No dependence on yanks, downloads or mutable text. Require >=99% of index versions to carry a parseable UTC timestamp for this exploratory screen, one row per release, resolve package aliases, deduplicate normal dependencies including optional ones. Screen at 2025-07-01 UTC. Active means release in preceding 180 days. Target age 90–730 days inclusive and 5–50 distinct historical normal dependents excluding self. Candidate active with historical normal dependency, never declared target in any role, no self. Event = first declaration, includes normal in first timestamp group in next 90 days. Keep zero markets and inactive-in-future projects. Report sensitivity excluding name families (same first hyphen/underscore token), including recalculating historical degree. No future identity features. This is a proxy. Survival and within-project bias remain. No external-adoption or historical completeness claim without independent chronology and repository checks.
4. **R2** Predict >=200 eligible targets, >=100 distinct target prefixes, >=25% markets with an event, and macro mean min(positive count,100) >0.5 in the family-excluded screen, all required, otherwise fail. Include only markets with >=200 candidates. Report all four gates individually. A pass supports work on development baselines only. If the oracle cannot reach 0.5 extra hits over a baseline the corresponding useful-effect claim is impossible on this cohort. No significance or confirmatory power from raw target count. Retain primary and sensitivity results regardless of direction.

Reproduction commands and scorers in scripts/sprint_*.py. Inspect schemas, filenames and availability only before registration. The downloaded snapshot contains a later period. Filter it at ingestion before any graph computation. Reserve a separate, as yet unexamined family partition for confirmation using a deterministic SHA256 first-byte parity split on the prefix (even = development). R2 counts development targets only. Candidate histories shared across markets are permitted. Do not use labels from held-out target markets for evaluation or tuning.

### Scoring (written after the run) • registration 1, 47a46a5

T1 holds. Saved full validation, five aligned training seeds 5–9. Rows list events and mean sampled reciprocal rank. Validation informed model selection. The source has fewer than five prior events for low history. Official TGB loader separates source and destination IDs. Do not infer real-world reverse links from these IDs.

| Dataset and stratum | Events | Scratch | JEPA |
|---|---:|---:|---:|
| Wiki low new | 1,157 | .08356 | .07800 |
| Wiki low repeat | 1,193 | .37548 | .48308 |
| Wiki higher new | 1,011 | .05934 | .06577 |
| Wiki higher repeat | 20,260 | .54334 | .61045 |
| UCI low new | 528 | .05346 | .05546 |
| UCI low repeat | 214 | .25575 | .25641 |
| UCI higher new | 2,817 | .08663 | .08817 |
| UCI higher repeat | 5,416 | .28024 | .28476 |

Scratch low repeat minus new by seed was .2803, .2917, .3450, .2518, .2908 on Wiki and .2125, .2043, .1855, .1972, .2119 on UCI. The saved ranks do not include per-candidate scores for the count ablation. Its masking prediction remains **unscored**. No new generalization claim from these contrasts.

S1 and S2 hold. Source rows and known hit intersection below. The original column is slice MAP@100 ×100, conditional on users with at least one such target. Lower is the compacted prefix without refilling. Upper fills every freed slot optimally using the remaining relevant items. For first and residual novel remove earlier comment pairs, also remove own threads for outside rows. These are conservative bounds for a frozen complete ranking consistent with this prefix, not a retrained or resampled recommender.

| Stack slice | Users | Positives | Own | Hits | Own hits | Original | Lower | Upper |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All |758|1517|384|269|245|13.382|13.382|13.382|
| First comment |684|1294|213|137|137|9.671|10.383|11.806|
| Residual novel |681|1273|204|130|130|9.498|10.181|11.599|
| Residual novel outside own |575|1069|0|0|0|0|0|16.166|
| First comment outside own |575|1081|0|0|0|0|0|16.181|

All 1,069 residual outside targets were existing posts. Zero on the original list does not identify the new-only ranking. The manifest also permits new users. Registration 2 checks their impact and the candidate graph.

R1 holds. All 4,076,154 version rows in the pinned archive carried a usable timestamp. Compressed SHA256 b1eac84dd91b706d0516179482d9da351c7ba9dd9dc751d6450e8f75b477a737. This measures completeness of timestamps within a surviving snapshot, not their validity. 42,806 active candidate packages. 11,445 development targets before degree filtering.

| Rust screen | Markets | Prefixes | Candidate range | Adoptions | Nonempty | Perfect hits/list |
|---|---:|---:|---:|---:|---:|---:|
| All cross-package |823|367|42761–42805|184|104 (12.64%)|.224|
| Exclude same prefix |281|211|42597–42805|116|59 (21.00%)|.413|

R2 **fails**. Counts and prefix diversity pass, prevalence and ceiling fail. The number of eligible targets changes because degree is recomputed. Even against zero hits the proposed .5 improvement cannot be achieved on either development cohort. Stop the 90-day model comparison. No moving the threshold. Reproduce with scripts/sprint_registry.py extract then score on the pinned codeload archive at data/sprint/index.tar.gz, and scripts/sprint_ranks.py with the original TG runs_colab directory.

## Registration 2 • after seeing registration 1

**S3** For eligible Stack users created by T, predict <5% of first comments outside own threads reachable using the full two-hop schema at T. Count authored posts, parents, children, past comment, vote and edit paths. Siblings alone require three hops. Include all edges through T with no fanout or time-order truncation. This is an upper bound on destinations reached by the two-layer sampler under this schema, not an upper bound on arbitrary zero-score tie hits. Check both existing users and all users. **S4** Independent root and join implementation must reproduce all 137/137 own-thread first hits. Report discrepancies before interpretation.

**T2** On both full validation sets, historical destination frequency with a fixed lexicographic repeat boost will raise overall sampled MRR and lower new-event MRR versus plain frequency. Both signs required on both sets. Process strictly earlier times, use official validation negatives and average rank for ties, compare event times and groups against saved arrays. Since within-new order is identical by design this tests sufficiency of competition in a controlled example, not whether it explains the trained model. Direction chosen after the published ablation. No training. Source for graph assumptions [reference implementation](https://github.com/snap-stanford/relbench/blob/7c46ce971286841f4c341478d52ed1c18d8b5f0d/examples/idgnn_recommendation.py). Prior log line 163 agrees. Exact original checkout and arguments not preserved here.

### Scoring (written after the run) • registration 2, e60fa9f, first attempt

S3 holds. Of 1,081 first comment pairs outside own threads, 8 (0.74%) were reachable even under all schema paths of length at most two through T. All eight had a postHistory connection, none a vote. 1,073 were outside the upper bound. All 1,081 users/pair observations passed the user creation check. S4 holds. 137/137 first hits reproduced, 212 of 1,294 first positives reachable, 435 of 1,517 overall, all 269 hits reachable. Treat this as strong evidence of a candidate constraint for this implementation. Neither a general RDL limitation nor a conclusion about how a full-catalog model would perform follows.

UCI T2 directions held, 8,975 events. Wiki parsing stopped on an older NumPy module name. Add only the historical alias for the same three permitted objects. Repeat unchanged scorer. No threshold change.

## Registration 3 • H&M reachability and independent registry check

Given the two-layer default and the customer → transaction → article schema, an unseen article cannot get a positive learned score through this sampler. Unsampled articles have tied default zeros. First saved row ends with IDs 1 and 0. **H1** All 13 previously reported nonrepeat hits have ID <100 and occur with fewer than 12 distinct past purchases. Both necessary. These are diagnostics of tie filling. We do not observe actual logits. **H2** For users with first purchases, a full-catalog seven-day popularity list excluding earlier purchases (ID ascending on frequency ties) beats the compacted saved prefix on first-time purchase MAP@12 ×100. Also report optimistic refill as in S2. A gap relative to compacting alone does not imply superiority over every refill.

**R3** Independently reconstruct both development cohorts including all per-target denominators, labels and degrees from raw index using string timestamps and an independent aggregation. Require exact agreement on saved target sets, candidate counts and event counts. Any discrepancy blocks interpretation pending debugging. Also check the release clock and alias assumptions using historical records only. No lowered utility threshold or testing on withheld targets.

### Scoring (written after the run) • registrations 2 and 3, d5eeb7f

T2 holds with the compatibility fix and unchanged UCI and Stack results. Both datasets use their original validation negatives and the official tie convention. The three columns for new events separate baseline, pure repeat boost, and masking repeats, in sampled MRR units.

| Validation | All plain | All boost | New plain | New boost | New masked either | New events with repeat negatives |
|---|---:|---:|---:|---:|---:|---:|
| UCI | .02198 | .15378 | .01686 | .01035 | .01879 | 91.60% |
| Wiki v2 | .02610 | .62555 | .02517 | .01852 | .02614 | 62.92% |

For low-history new only, UCI .02259 → .02091, Wiki .02773 → .02648. The boost raises every repeat over every new candidate. The within-new ordering cannot change. A diagnostic of the trained count model still needs its missing scores.

H1 and H2 hold. H&M 207,996 positives, 200,170 first purchases for 65,299 users. 6,777 hits overall. All 13 first-time hits have IDs in {1, 6, 8, 9, 10} and history size 0–10. All 201,178 unseen slots have ID below 100. Very consistent with tied defaults. Exact original scores unavailable. First-only MAP@12 ×100 original .000902, compact .002050, optimistic 67.580, masked popularity .91674. Wide bounds caution against inferring hidden ordering. The graph's two-hop constraint is a separate structural argument.

R3 holds with zero differing entries across 823 and 281 market records, including denominators and events. Raw string date processing recovered 42,806 active candidates. The clock coverage check spans 128 months from November 2014 to June 2025. Both implementations use the same registry and its package alias convention. No independent archival date validation yet.

## Registration 4 • after observing low IDs and the 90-day failure

**H3** Keep the saved H&M repeat slots and ranks exactly. Change only previously unseen slots, serving the most frequent articles in the preceding seven days that the user never purchased. Require both overall and first-target MAP@12 ×100 gains >.10 and exactly unchanged repeat-target MAP. **H4** Expect first-target MAP still lower than masking all repeats and using the same popularity list. Record gross gains and losses. This evaluates a list intervention on known outcomes, not the effect of showing it to customers.

**S5** On Stack validation and reused test, after excluding previously commented posts and the author's threads, newest eligible posts first should yield at least one hit on both splits. Report seven-day popularity breaking ties by recency. This checks the existence of a reachable baseline signal beyond the original sampler. No generalization claims or selection of a winner. Use eligible post owners, ascending ID on equal creation times.

**R4** A distinct annual task, 2024-07-01 to 2025-07-01, on the same development prefix partition with the same 5–50, age, 180-day activity, family exclusion and first-normal rules. Chosen after R2 failed to check whether slower software adoption merits further work. This changes both cohort and horizon. Require original R2 gates and >1.0 perfect hits per market as headroom above the .5 improvement of interest. Otherwise stop. Keep R2 failure. If feasible, register historical controls before fitting. Never open July 2026 outcomes.

### Scoring (written after the run) • registration 4, f2a64c1

H3 and H4 hold. H&M saved test. Replacing unseen slots only, without training, changed the original 6,777 hits to 7,888 (+1,111) and overall MAP@12 ×100 from 2.80623 to 2.96474. First purchases rose from 13 to 1,124, first-target MAP from .00090 to .16353. All 6,764 repeat hits and repeat-only MAP 50.81424 unchanged by construction. Overall 1,077 users improved, 12 worsened among 67,144. Descriptive paired user SE .00879 for overall change, conditional on a single week. With every slot available, masked popularity instead recovered 4,643 first purchases, first MAP .91674, overall .87423. This explains why the metric choice matters. No claim to beat tuned recommenders.

S5 holds. Stack newest-first yielded 17 hits for 1,150 targets across 601 validation users, 11 for 1,081 across 575 test users. Seven-day popularity yielded 3 on each. MAP@100 ×100 latest/pop .04730/.05558 validation, .07689/.01115 test. Small absolute results. Do not select a superior ranking on this evidence.

R4 **fails**. 300 development products, 183 prefix families, 35,066 active projects. 291 adoptions in 106 nonempty markets. Oracle .970, below the required >1.0. This is a failed design threshold, not proof that an effect of .5 is mathematically impossible on this annual task. No further Rust modelling.

## Registration 5 • alternative development screen

Given both Rust failures, ask whether the product-side analogue in an existing dataset even has events. **P1** On H&M, 2020-06-01 exclusive historical cutoff, require >=200 development products, >=25% nonempty and >1.0 oracle mean hits at 100. **P2** Expect uniform random selection <.10 mean hit per 100. Use product_code (combines color variants), even SHA256 first byte of decimal code. First observed in prior 30 days, at least one purchase in prior seven days, 5–50 distinct pre-origin customers. Score next 28 days among customers active in preceding 60 days excluding any earlier purchase of that product. Keep all zero markets and do not require future activity. Only products present in history. Do not expose customer or product records to an external expert. No outcome-trained model until further registration.

The product-level question differs from the original task. These are first observed buyers in a truncated retail history. Grouping assumes stable product metadata. No verified exposure, availability or causal acquisition. This is a testbed for history and control design only. Reused historical data are unsuitable as clean LLM evidence.

### Implementation note before P1/P2 scoring

The first execution at 10cc559 confirmed 268 historical days and 28 outcome dates but stopped at a DuckDB unfinished result before the outcomes join. Drain singleton queries with fetchall. Added a synthetic join test, no prediction change.

### Scoring (written after the run) • registration 5, 8192b9c

P1 **fails** on the number of products. June 1 returned only 161, of which 151 were nonempty with 5,114 adoptions from 388,001 active customers. Perfect top-100 mean 26.441. Median 15, maximum 446. P2 holds, random .00819 hits per list. This is a product-sample constraint unlike the 90-day Rust ceiling. No fitting or selecting models on this cohort.

## Registration 6 • earlier launch panel

P3 requires the original P1 gates pooled over Feb 1, Mar 15 and May 1, 2020. Three non-overlapping 30-day launch windows and non-overlapping 28-day horizons, all before the first screen. Require zero duplicate products across these windows. Report each period and the pooled numbers. No removal of empty markets. This is a new population and earlier outcomes are part of the historical database. Never count periods as independent repetitions of the same customers. If passed, assess pre-specified historical scores, including matched product swaps, as development only. No learned expert.

### Scoring (written after the run) • registration 6, 478fe19

P3 holds. Same 5–50 rule, no duplicated product codes, 728 products, 36,865 future pairs, 698 nonempty. Oracle 29.391 per 100. Staggered launches can support development. These are still sparse among possible buyers.

| 2020 origin | Products | Active customers | Events | Nonempty | Perfect hits@100 | Expected random |
|---|---:|---:|---:|---:|---:|---:|
| Feb 1 |240|379948|10305|240|30.771|.01130|
| Mar 15 |238|376228|18208|221|34.718|.02034|
| May 1 |250|362422|8352|237|22.996|.00922|

## Registration 7 • can the proposed swap detect ordinary product information?

P4 holds if a simple department-history baseline beats both generic activity and the same baseline using a partner product's department in pooled mean hits@100. P5 predicts >=25% of matched pairs have the same department or >=80 common selected accounts on average. No guaranteed direction on each period. These are tabular controls. A positive result is not expert evidence.

Within each date, greedy disjoint pairing by debut day, last sale and log buyer count. No category matching in this initial check. A deliberately coarse check, not sufficient as the eventual expert control. Most sold department over historical variants only. Activity ranks by units then recency. Department ranks customers by same-department units, same-department recency then total purchases in 60 days. Use ascending customer ID to break ties, exclude earlier buyers of receiving product. Include empty markets. Report paired 5,000 resample intervals conditional on the matched markets, ignoring repeat customers and period dependence, as diagnostics only.

### Scoring (written after the run) • registration 7, 7087f15

P4 holds. Across 728 products, 154 activity hits, 217 department, 36 swapped. Counts by period in the same order were (39,62,12), (65,88,15), (50,67,9). Mean department gain .08654 over activity (pair-only interval .03434–.13874) and .24863 over swapped (.19368–.30907). These are two very different effect sizes. P5 **fails**. Only 12 of 364 pairs had high overlap, 3.30%, and the average intersection was 3.97 of 100. Among different-department pairs the totals were 152/213/32. A naive swap can be an extremely weak opponent. This is why the generic baseline and matched plausibility matter.

## Registration 8 • trained history and support scarcity

P6 predict pooled learned top-100 hits exceed both activity and department on the same union candidates. P7 predict <20% of the 36,865 future buyers retrieved. P8 predict >90% of products on average yield zero positives in 20 uniform draws without replacement from their learned top 200. Average the exact hypergeometric probabilities, also report n=5. This is a support diagnostic, no updates on these labels. Do not treat the same accounts as a protected audit after observing them.

Fit on 2019-12-01 and 2020-01-01 launches only, earliest development panel starts February. Same development split and eligibility. Distinct target products, historical customers can recur. Use only sales up to each origin for features and candidate selection. Union of top 500 by generic activity, by department purchases and by product type purchases. Department, type and color from the modal joint historical profile, so the department definition may differ slightly from P4. Three fixed histogram gradient booster seeds with no early stopping, 60 iterations, score by mean probability. Report each seed including duplicates. No validation tuning. A candidate-restricted learner cannot settle the amount of information available in the full table.

### Scoring (written after the run) • registration 8, b1d48df

P6, P7 and P8 hold. Historical fits had 260 positives among 279,237 candidate rows for 208 December products, 263 of 307,292 for 228 January products. Development hits for February, March and May were 98, 141, 102 for the ensemble. Seed totals 341, 338, 340. Overall mean hits per 100 were .4684 learned, .2981 department, .2115 activity. Only 1,382 of 36,865 positives were retrieved (3.75%). Mean candidate union 1,338.27. The learned top 200 contained 563 positives. Exact expected frequency of no positives was 98.13% at n=5 and 93.17% at n=20. This does not establish that negative feedback is valueless.

## Registration 9 • a finite diagnostic for two frozen rankings

P9 requires exact replay of saved per-product top 100, top 200, department and retrieved hit totals. Use the same development targets. Freeze a random ordered sample of 20 accounts per target from the learned top 200. Remove all 20 from both proposed query lists before filling each back to 100. Reveal the first 5 or all 20. Use 512 draws keyed by product under a fixed seed. Let A and B be query hits for learned and department. For a policy choosing one of these two lists after support, replay it on the same support IDs with all outcomes set to zero. Any difference in utility in either direction is bounded pointwise by

    1{at least one positive revealed} × |A − B|.

Use the same randomness, pre-outcome inputs and fixed query. With no positive the two inputs are identical. Otherwise the entire range is |A − B|. Thus a support-blind policy can simulate the zero transcript and the best attainable advantage from observing labels over the best label-blind strategy in a class closed under such replay is bounded by this average. This does not compare to an arbitrary fixed policy, change sampling adaptively, refit a scorer, or cover arbitrary mixtures producing other lists. Also report the tighter bound for rules defaulting to A on zero, the mean of the indicator times max(B − A,0).

P10 predicts the first bound averaged over markets and draws at n=20 is <.10 hit/list. P11 predicts the clairvoyant list selector, mean max(A,B), exceeds the better of the two fixed mean utilities by >=.10. Both point thresholds are exploratory. Show period sensitivity, product-only bootstrap and how often targeting the top 20 would obtain a positive, without comparing utilities on different remaining rosters. This is a historical control, not an expert study.

### Scoring (written after the run) • registration 9, ae7bd03

P9 and P10 hold. P11 **fails**. Replayed original counts for every product. After support removal, .45094 learned, .28912 department, .53615 perfect chooser. Mean headroom .08521 < .10. 25.25% of draws differ in hit count. The paired two-choice feedback bound was .01625 at five labels and .05459 at twenty (.04521, .07533, .04384 by period, product-only 95% resampling range .03803–.07457). For rules choosing learned by default on all-negative outcomes, the bound on gain over learned was .00307 and .01140. At 20 labels the simulated chance of a positive was 6.85%, close to the exact 6.83%. Always contacting the top 20 would have produced at least one positive on 12.23% of products, but changes the evaluation population. No real expert or sequential interaction is involved.

## Registration 10 • learned count diagnostic with validation negatives

Run a low-cost model whose complete order can be recovered. This cannot identify the missing TG-JEPA scores. **T3** After the loader's role split all observed validation candidates are on the destination side on both datasets. If true the distinct common-neighbor feature is identically zero, and both directed count features vanish on first pairs. **T4** Expect overall MRR to rise on both datasets for joint versus plain. **T5** Per dataset require D>0 and D/2−M>0, where D is plain minus joint new-event MRR and M is the same contrast after masking every repeated negative under each frozen model. Require both datasets. Scored on point values, exploratory.

Use strictly earlier timestamps, three plain destination features (log1p frequency, staleness, observed age) and append two log1p counts in each endpoint's last 32 interactions for joint. Train logistic models on earlier positives with a single uniform negative from then-known destinations excluding contemporaneous positives per source, fixed seed 20261215. Compare an inference-only control adding the fitted pair term to the frozen plain model, requiring invariant within-new order. Use the original official validation negatives and tie convention. No test outcomes or claims about absolute calibration. Prior validation observations influenced these predictions.

### Implementation note for registration 10

The first UCI run stopped at the candidate range assertion after fitting. Official negatives include destination IDs higher than any observed destination through validation (UCI 3798 vs 3633, Wiki 9226 vs 9210). The earlier T2 allocation used the dataset ID extent. Allocate space for all supplied validation negatives and use the loader's actual source offset, not the smaller maximum source through validation. No candidate removed, no changes to clocks, scores, zero histories or decisions. T3 concerns which side these IDs are on, not whether they have appeared before.

### Scoring (written after the run) • registration 10, a9d06b4

T3 and T4 hold. T5 **fails** across both. Wiki alone clears the threshold narrowly. On this role-separated graph a source's neighbor IDs and destination's neighbor IDs are disjoint. Two direct count terms are inactive for a genuinely new pair by definition, regardless of history truncation. Joint fitting can nevertheless alter every other coefficient.

| Data and metric | Plain | Joint counts | Frozen plain + fitted count term |
|---|---:|---:|---:|
| UCI overall | .15780 | .32335 | .35235 |
| UCI first | .06108 | .00860 | .02691 |
| UCI first after mask | .06661 | .01999 | .06661 |
| Wiki overall | .15068 | .80102 | .80840 |
| Wiki first | .04284 | .02468 | .03259 |
| Wiki first after mask | .04429 | .03630 | .04429 |

UCI D=.05248, M=.04662, D/2−M=−.02037. Wiki D=.01816, M=.00799, D/2−M=.00109. About 11% and 56% of the respective first-event declines disappear on masking. The diagnostic changes within-new ordering through joint refitting. The separate frozen model beats joint on both overall and first point metrics. This last observation was not predicted.

## Registration 11 • robustness on reused validation data

Re-run the unchanged T3–T5 learner, exposing per-event values. Vary training negative selection with seeds 20261215, 71, 102, 499, 2207. Exclude original TG validation checkpoint-selection rows, identical masks across count models, and report both original and restricted results. This restricted subset is already part of earlier full validation. T6 requires frozen+pair strictly above joint on both overall and first MRR for every draw on both datasets after exclusion. T7 predicts the Wiki interval for D/2−M includes zero. T8 predicts UCI upper endpoint below zero. For intervals average seed contributions first and resample 20 contiguous roughly equal event-count blocks with timestamps kept together, 5,000 samples, percentile 95%. Approximate time sensitivity only, neither independent markets nor a fresh confirmation.

### Scoring (written after the run) • registration 11, fbcc4e0

T6, T7, T8 hold. Full validation T3/T4 hold on every training draw. T5 fails jointly every time. Excluding original checkpoint selection events, frozen+pair minus joint remained positive for every seed on both metrics. Entries are seed means with approximate time-block intervals. Margin is D/2−M.

| Dataset | Overall difference | First difference | First decline D | Majority margin |
|---|---:|---:|---:|---:|
| UCI | .02722 [.02423,.03018] | .01753 [.01467,.02071] | .05249 [.04327,.06313] | −.02034 [−.02598,−.01550] |
| Wiki | .00726 [.00574,.00894] | .00772 [.00426,.01122] | .01722 [.01230,.02253] | .00097 [−.00272,.00436] |

This result favors preserving the base ordering on new pairs in the cheap model. It does not identify effects in TG-JEPA. T5 on Wiki has insufficient precision for the stronger majority statement. A third possibility is altered calibration from negative sampling. A new design should separate it from joint parameter updates.

## Registration 12 • optional neural comparison, unscored

T9, conditional on authorized GPU compute. External TG-JEPA checkout 42a4b8ffc3f63e5ed58d530475c8df66c9864778. Wiki v2 scratch vs scratch with counts, common seed 17, original default training, full validation with original checkpoint-selection subset excluded as primary. Report all validation secondarily. D and M defined as in T5. Require D>0 and D/2−M>0 for the point prediction. This is a single-seed diagnostic on reused validation. Test scoring disabled. The external standard loader may materialize official negatives for both splits. Capture the paired full and masked ranks from identical forward passes, verify candidate order, tie counts, masks, full MRR and group labels. Abort on disagreement. A missing arm or interrupted training means unscored. Keep intermediates local to authorized environments. A synthetic CPU test of both adapters passed before real runs. No Colab launch or units authorized by this registration.

## Reproduction notes

Run with OMP_NUM_THREADS=2 and OPENBLAS_NUM_THREADS=2 from research. Use the supplied data under ignored data/relbench and the original prediction CSVs in runs/idgnn_hm and runs/idgnn_ext. Stack postHistory is the [RelBench v1 file](https://huggingface.co/datasets/stanford-star/relbench-v1/tree/main/rel-stack/db) under data/sprint (verified SHA256 ceb2680328d30b2e5ce57572dcc659446556450481fadab4e6384a35979ec8ec). The H&M and Stack CSV hashes are 4712a48594ae98c40813bea56edb3e76093f1c4a7b881786545e6412e4a24c62 and c06acaf38e886308e9f3388ecbf6ca54a3612f8091fd06a242ec449970b686e7. Rust source is the [pinned index snapshot](https://github.com/rust-lang/crates.io-index/tree/81e0afe5c6c301bc3e04a7e91923e632bb06dd7b). [TGB archive links](https://github.com/shenyangHuang/TGB/blob/main/tgb/utils/info.py) correspond to tgbl-uci.zip and tgbl-wiki-v2.zip in data/sprint. Only validation negatives are read by the local count checks. Hashes in sprint_counts.py. TG_RUN_ROOT below contains tgbl-uci and tgbl-wiki-v2 from the existing CS224W runs, including A_scratch and B_jepa_ft seeds 5 through 9. No external datasets or CS224W sources included here.

```bash
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
mkdir -p runs/sprint
for name in ranks paths counts stability; do
  .venv/bin/python "scripts/sprint_$name.py" "$TG_RUN_ROOT" || exit 1
done
.venv/bin/python scripts/sprint_registry.py extract
.venv/bin/python scripts/sprint_registry.py score
for name in recheck annual hm repair products panel controls transfer feedback; do
  .venv/bin/python "scripts/sprint_$name.py" || exit 1
done
```

Synthetic-only adapter check with the external source tree available uses TG_SOURCE and PYTHONPATH set to that tree and pytest tests/test_sprint.py. The GPU script expects the same PYTHONPATH, a fresh output directory per arm, the arm name scratch or counts, a common output root and --source pointing to the external tree. After both arms finish, compare followed by the output root reads only the rank summaries.

## Registration 13 • can early buyer histories recover products missed by the first model?

P12 predicts 500 additional candidate slots selected by similarity to the target product's early customers recover more previously missed buyers than using its matched partner's early customers. P13 predicts this rule still loses to 500 more department-ranked candidates. P14 predicts the union of the original and both correct-history expansions recovers <10% of all positives. Require point thresholds pooled and report period-specific results. These are retrieval counts before any reranking, never utility in the first 100. P4 matching retained with the same weak-opponent caveat. Also report a generic activity extension and product-pair-only bootstrap diagnostics. No article text or private facts.

Use P6's original pool factored out without changing its query. Check exact per-product candidate-hit and label counts against the recorded transfer run. Exclude this pool and prior buyers in each arm. For each product sum unit-normalized TF-IDF vectors of distinct product codes each buyer purchased strictly before their first target purchase within the 60-day history. Omit same-day purchases. Rank eligible accounts by dot product of their normalized 60-day vector with that sum. Each code has weight 1 + log((1 + active accounts)/(1 + distinct buyers)). Use ascending account ID to break ties. Fill unused slots by activity for all arms. Keep empty profiles. Checks whether actual early-buyer histories add signal under identical extra capacity.

### Scoring (written after the run) • registration 13, 24fbef1

P12, P13 and P14 hold. Reproduced exact per-product label and candidate-hit counts. Each arm adds 500 distinct slots per target to the same original retrieval pool, independently. Numbers are additional positives retrieved. They are not top-100 hits.

| Period | Correct early buyers | Swapped buyers | Activity | More department | Original plus correct and department |
|---|---:|---:|---:|---:|---:|
| February |34|7|88|116|525|
| March |69|25|167|156|831|
| May |36|12|86|132|562|
| All |139|44|341|404|1918|

Early-buyer retrieval minus swapped was +.1305 buyers per product (pair bootstrap .0714 to .1978). Minus activity was −.2775 (−.3723 to −.1841), minus department −.3640 (−.4505 to −.2802). Only one empty target profile. For 725 of 728 products there were enough positive similarities to fill all 500 without fallback. Correct/dept expansions overlap by 4.24 entries per list on average. Their combined union with the original reaches 1,918/36,865 = 5.20%. The swap detects target specificity but not superiority to available alternatives. Run scripts/sprint_retrieve.py after sprint_transfer.py. Peak measured memory across sprint commands was about 1.63 GB for the trained transfer run.

## Decision checkpoint

See [the short report](sprint48_decisions.md) for the implications. No fresh confirmation or experiment on real expert judgments has been conducted. The pending neural comparison requires explicit compute approval.

## Registration 14 • independent implementation and transfer check

H5 require exact reproduction of H3 overall and first hits and MAP within .000001 point using streamed Parquet, packed integer keys and a vectorized metric without reusing the original scorer. H6 expect 13 first hits within two standard deviations of random tie filling. Compare to independent per-user uniform draws without replacement over previously transacted articles excluding own history, using exact hypergeometric means and variances for the number of slots each user had. This reference tests magnitude only. The original tie break is deterministic, not a random policy.

S6 transfer the slot intervention to Stack. Replace only positions whose posts cannot be reached within two schema hops at T, with newest eligible posts outside reach. Preserve reachable posts and positions. Require overall MAP@100 ×100 to increase, while repeat-comment MAP and hits remain identical. This extends the earlier exploratory S5 and uses the same test users, no fresh data.

### Registration 14 implementation note

The first attempt hit an entirely post-cutoff Parquet batch. The range check tried to take a minimum of zero rows. Skip empty batches after the time filter, leaving all eligible records and thresholds unchanged. No comparison was scored on this attempt.

### Scoring (written after the run) • registration 14, b4e0640

H5 holds. Independent implementation agrees on the original and repaired overall hits 6,777 and 7,888, first hits 13 and 1,124 and all four MAP values to the required tolerance. H6 **fails**. The uniform historical-catalog reference has mean 7.2344 and SD 2.6894. Its two-SD upper threshold is 12.61, below 13. The low-ID behavior is consistent with a deterministic tie break, but not equivalent to sampling uniformly over historically observed items. This comparison does not establish the scoring path of an individual hit.

S6 holds with a very small gain. Replacing 48,937 structurally unreachable Stack slots by the latest eligible posts outside the two-hop set increased total hits 269 to 271 and MAP@100 ×100 from 13.38235 to 13.39015. Repeat-comment hits remained 132 and repeat MAP 31.76672. Large H&M gains did not transfer in magnitude. Reproduce with scripts/sprint_audit.py.

### Scoring (written after the run) • registration 12, T9

**T9 fails.** The scratch model selected epoch 26 of 31. The pair-feature model selected epoch 2 of 7. On 21,621 Wiki validation events after excluding the 2,000 used for selection, overall MRR rose from .49277 to .81554, and repeat MRR from .53489 to .89319. Results for first links run the other way.

| First links | n | Scratch | Counts | Scratch masked | Counts masked | D | M | D/2−M |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Excluding selection |1,975|.07386|.04312|.08034|.05187|.03073|.02848|−.01311|
| All validation |2,168|.07632|.04403|.08285|.05330|.03229|.02955|−.01341|

Removing previously linked alternatives from the very same scores closes 7.35% of the primary decline, far short of half. The feature counts are zero between genuinely new pairs on this bipartite graph. Different training trajectories, scoring weights and checkpoint selection can still alter their relative order. These are separate fits. This does not establish which mechanism caused the decline.

Both arms used the [original code](https://github.com/jwei11/tg-jepa/tree/42a4b8ffc3f63e5ed58d530475c8df66c9864778), seed 17, T4 and py-tgb 2.3.0. The first setup stopped before training due to a missing extraction directory. The retry verified the Wiki archive hash and completed. Matching candidate digest 09f41bac9a0aa1a70f9069a79ba966c36594d47c7ab6fe06e5c57ad2ed84adb2. Selection masks, first-event labels and reconstructed reciprocal ranks checked. Test scoring skipped in both. One seed on reused validation, no fresh confirmation. Call sprint_neural.py scratch and counts with the same output folder and --source pointing to the pinned checkout on PYTHONPATH, then compare on that folder.

## Registration 21 • matched training duration

A follow-up suggested by T9's epoch mismatch on this same development split. No new seed or outcome set. Complete the two missing cells on Wiki, scratch at 2 and counts at 26. Use the exact fixed epoch even if the best checkpoint differs. Change epochs and patience only, retain the original validation calls, score the actual last state, and keep all T9 settings and checks. The best_epoch field still describes the best checkpoint on the selection subset. An additional fixed_epoch field identifies the state evaluated. Use the original T9 counts at 2 and scratch at 26. Check identical candidate, selection and first masks. Report any early trajectory drift between runs. This test can isolate a duration mismatch in the comparison, but cannot match all sources of optimization variance or prove causality.

* T10. At matched epoch 2 the primary unmasked first-link gap (scratch minus counts) is smaller than half the T9 gap of .03073354.
* T11. At matched epoch 26 the primary unmasked first-link gap remains positive but below half the T9 gap.
* T12. Counts at 26 remain above scratch at 26 on repeat MRR and improve on counts at 2 on first-link MRR, both excluding selection.

For each arm run scripts/sprint_neural.py into a fresh root with --fixed-epoch 2 for scratch and --fixed-epoch 26 for counts. Run scripts/discovery_epochs.py on the T9 and fresh roots. No extra epochs, threshold adjustments or test scoring.

### Scoring (written after the run) • registration 21, bba3afa

**T10 and T12 hold. T11 fails.** Every cell has identical validation candidates, checkpoint-selection exclusions and first-event flags. Primary sample of 21,621 events includes 1,975 first links. All masked columns keep the same scores while excluding previously linked candidates for first-link queries.

| Model | Epoch | Overall MRR | Repeat MRR | First MRR | First masked |
|---|---:|---:|---:|---:|---:|
| Scratch |2|.20858|.22501|.04519|.04618|
| Counts |2|.81554|.89319|.04312|.05187|
| Scratch |26|.49277|.53489|.07386|.08034|
| Counts |26|.81791|.89458|.05528|.07671|

At epoch 2 the first-link gap is .00206. At 26 the gap is .01858, above the predeclared .01537 cutoff. Counts improved from .04312 to .05528 on first links and retained their repeat advantage. For the two new cells, full validation including selection gives overall/repeat/first/masked MRR .20864/.22492/.04751/.04871 at scratch 2 and .81658/.89365/.05399/.07544 at counts 26. Original cells are in T9. No test scoring.

**Why the choice of checkpoint matters.** The following decomposition is descriptive. T9 compared the selected models, scratch 26 and counts 2. Masking closes 7.35% of their gap. Comparing both at 26 instead, the .01858 gap becomes .00363 after masking, a reduction of 80.45%. At 2 the small gap actually reverses to −.00569. The T9 failure stands. Attributing a stable fraction of first-link degradation to repeat competition would be misleading. Selecting checkpoints using mostly repeat events can also give a different first-link result than comparing models after equal training. Identical early scratch logs, but the counts rerun differed by up to .0000221 in training loss and .000364 in selection MRR over the seven shared epochs. The two counts checkpoints come from separate runs. Training noise, the changed scorer input and model selection are still possible explanations.

**Next test if pursuing this thread.** Freeze a trained base and add a repeat-only adjustment that is exactly zero on every unseen candidate. Verify identical masked ranks by construction. Compare it to jointly fitted counts at the same training durations and under separately declared selection objectives. Replicate across seeds and a second development graph before making a general claim. A single reused Wiki validation split cannot validate a founder prior.
