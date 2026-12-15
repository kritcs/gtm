# Can better retrieval change who we find?

## Registration 15 • attainable gains at 100

15 December 2026. Exploratory reuse of 728 launches. Previous totals known, including 36,865 first buyers, 1,382 retrieved, 341 served and 29.391 mean perfect hits. This is accounting, not a blind confirmation. For product j let N, R, H denote future first buyers, retrieved first buyers and hits in the first 100. The best order in the current pool achieves min(R,100). A perfect candidate list and order achieve min(N,100).

* O1. The gain from enlarging a perfectly ordered set divided by all attainable missing hits exceeds 80% pooled.
* O2. Perfect reranking in the original pool gains at least 0.5 hits per product over the trained scorer.
* O3. More than half of products have no reranking gain available.

Report the loss to the 100-slot cap separately. Report exact gains under perfect ranking from previously evaluated expansions. These are upper limits for those sets. They cannot identify the effect of adding candidates with the real scorer fixed. Resolve that by freezing a common historical scorer, changing only the extra candidates, then recording actual entrants and displaced hits. No protected targets or new outcomes. Run scripts/discovery_oracle.py using prior transfer and retrieval outputs.

### Scoring (written after the run) • f0d8daa

O1, O2 and O3 hold. Of 36,865 first buyers, the 100-slot limit excludes 15,468 even with perfect foresight. Of 21,397 attainable hits, 341 are served, 1,041 available but poorly ordered and 20,015 missing from the original set. The outside share of the 21,056 missed attainable hits is 95.06%. Perfectly ordering the current set gains 1.430 hits per product. That gain is zero on 370 of 728 products, including 314 with no retrieved positives and 30 with no buyers at all.

| Origin 2020 | Served | Recoverable inside | Outside after cap | Lost to cap |
|---|---:|---:|---:|---:|
| Feb 1 |98|277|7010|2920|
| Mar 15 |141|469|7653|9945|
| May 1 |102|295|5352|2603|

The most previously evaluated extensions could add at 100 under perfect ordering was .191 per product for early-buyer similarity, .060 swapped, .555 department, .468 generic and .736 combined similarity plus department. These are additional gains above perfectly ordering the current set. None estimates realized utility with a trained scorer.

## Registration 16 • first GPU experiment, 15 December

Development only. Predict downstream customers for the same early product codes. No newly revealed outcomes at prediction. H&M source purchases and a historical product-code crosswalk only. Reuse training origins Dec 1 and Jan 1. Exactly the same 728 development launches in February, March and May. Do not select by results. Disjoint by first observed launch windows, not by customer. Prior activity labels for one period can become history at the next after resolution.

1. D1. A two-tower retriever adds >404 previously missed positives across 500 fresh slots per product (therefore beats both 341 activity and 404 department). D2. Its direct full-catalog top 100 gets >341 total hits, the historical ensemble's point result.
2. D3. When the same original scorer orders the original pool plus exactly 500 fresh candidates, the learned extension beats all of unchanged, activity expansion, and department expansion in pooled hits. D4. Its net increase over unchanged exceeds 10% of its added positives (require positive denominator).
3. Train two 96-hidden, 32-output SiLU towers with a raw inner product. Encode customer counts by department, type and color in three separate 256-bin hashes plus seven purchase features. Hash collisions are a limitation. Use modal observed descriptors and six sale summaries for a product. Each positive competes with 64 uniform active draws with replacement, masking historical customers and known training positives. Train 24 passes, AdamW .002, 512 examples per batch, seeds 17, 29, 43. No early stopping, primary ensemble averages logits, show individual retrieval and direct counts. Tied GPU scores follow torch topk behavior.
4. Use the same historical boosted scorer fitted as before on the original candidate distribution. No expansion-specific tuning. Compare top-100 net and displaced hits and users entering. Verify every baseline per product before interpreting changes. Report periods separately and product-only paired resampling as sensitivity ignoring shared customers. A retriever could supply positives the old scorer cannot recognize. Avoid inferring an absence of signal if D1 holds and D3 fails.
5. Local packet preparation and local evaluation. Only indexed features, training positives, eligibility and old pool indices go to a separate GPU. No protected outcomes, free text, customer identifiers, paid API or external LLM. Project cap 20 compute units across this sprint. Do not launch overlapping runtimes. Save prediction arrays outside git. No parameter search, record failures and technical retries.

Run discovery_pack.py, transfer only p0.npz through p4.npz and discovery_gpu.py into a new working directory. Run the latter on an approved GPU. Return out2.npz through out4.npz to runs/sprint/d16. Run discovery_score.py on the local frozen history environment.

### Scoring (written after the run) • 35c5c1e

**D1 holds. D2, D3 and D4 fail.** All eligibility and existing per-product hit count checks passed. Each expansion adds 364,000 candidate positions across 728 products. Units are counts of product–buyer pairs. The following table fixes the old ranking model.

| Source | Extra positives available | Changed top-100 positions | Entering hits | Displaced hits | Final hits |
|---|---:|---:|---:|---:|---:|
| Original |0|0|0|0|341|
| Activity |341|3650|25|21|345|
| Department |404|8714|38|33|346|
| Two-tower |517|4926|33|35|339|

Direct two-tower serving produced 221 hits. Seeds 17,29,43 gave 194,199,242 direct hits and 481,505,540 incremental retrieval hits. Learned expansion vs unchanged had 20 product wins and 24 losses, paired mean −.00275 with product-only 95% bootstrap interval [−.02335,.01786]. Versus activity −.00824 [−.02747,.00962], versus department −.00962 [−.03022,.01099]. Do not infer harm or equivalence from the point loss. The incremental count of 517 is the number reachable, not the number scored in the top 100.

| 2020 period | Direct | New retrieved | Original | Activity | Department | Two-tower extension |
|---|---:|---:|---:|---:|---:|---:|
| February |71|153|98|101|99|97|
| March |106|237|141|142|139|137|
| May |44|127|102|102|108|105|

T4 reported 1.32 units/hour. Model wall time 22.18 s, peak allocated GPU 4.37 GB. A second SSH status check hit a concurrent-connection limit, so we used file transfer to retrieve logs. Three predictions verified locally before terminating the runtime. No runtime failure or rerun.

## Registration 17 • is candidate distribution mismatch the problem?

The old scorer never trained on the expanded pool. Fit new scorers using the same two historical launch periods with an extension of 500 candidates per product selected using only older periods. Score the identical 728 products and reuse the identical evaluation candidates from registration 16. Do not reselect GPU models.

* Rolling training. Same tower settings and seeds. Train on 2019-11-01 launches to retrieve for December, and November plus December to retrieve for January. November has a truncated 55-day observed shopping history. Every 28-day outcome window used in retrieval training closes before the next origin. In particular the December retrieval predictions do not use December outcomes. The second December packet includes the labels for January retriever training. The prediction call receives features only.
* D5. With original 20 features, fitting on expanded historical sets gives >339 hits on expanded pools. D6. Adding source flag and log(1+rank in added set) with zero for original candidates exceeds both D5 and 346 hits, the best prior extension result. D7. The source-aware scorer beats itself when restricting it to the original pool, i.e. allowing its additional candidates increases hits. Point predictions pooled with identical historical boosting settings and three seeds, period counts and product-only intervals. This separates changing the training population from changing the candidates at inference.
* Run discovery_rolling.py prepare locally, then retrieve on GPU with discovery_gpu.py, p5 from d17, p0 from d16, and stripped p1 from d17. Copy out0/out1 to d17 and run discovery_match.py locally. Earlier index keys remain local. Do not access the reserved half.

### Scoring (written after the run) • aa131c3

**D5 holds. D6 and D7 fail.** Training on expanded sets with the same features raises hits from 339 to 357 (+.0247 per product, product-only paired 95% interval −.0082 to +.0591). The same refit restricted to the original candidate pool scores 361. The point gain relative to 339 can therefore be accounted for by refitting. The extra candidates themselves cost four hits at this operating point.

| Model | Feb 1 | Mar 15 | May 1 | Original pool only | Expanded | Positions changed | Entering hits | Lost hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Refitted |104|141|112|361|357|7,081|37|41|
| Plus source and rank |97|122|99|364|318|19,046|68|114|

Dates show expanded service. Original pool by date was 112,142,107 and 114,140,110 respectively. Individual seed totals 350,356,350 and 319,320,304. The source-aware ensemble fell short of 357 and the prior department result of 346. Against its own original-pool score, mean change −.0632 [−.1058,−.0206]. Against 357, −.0536 [−.0907,−.0220]. Against the original 341, −.0316 [−.0728,+.0110]. These product resamples ignore common buyers and time shocks. Source and rank changed jointly. The three dates do not establish general harm or identify a particular cause. Only 230 additional positive training examples were available across the two earlier origins.

The shared decision is whether to replace someone on a full list. Asking for more candidates alone misses this opportunity cost. Report both lists with the same fitted weights, and keep a refit-only control.

## Registration 18 • where can twenty audits help?

Reused development predictions, known aggregate gains and losses. No new ranking, outcome collection or tuning. Compare the two lists from each row above, with and without expansion. An audit reveals a fixed retrospective purchase indicator perfectly. No contact effect, missingness or customer response process is modeled. The target is the difference in total hits across the 728 pairwise comparisons, not either list's absolute utility. Sample independently across products, even for shared buyers.

For a product with m replacements, sample without replacement from either the 100+m union or only the 2m disagreements. Cap sample size at the available number. Unused labels are saved. Estimate the per-product sum of signed labels using inverse inclusion probabilities, then sum. Common accounts contribute exactly zero. Compute exact design variance and probability of seeing at least one nonzero signed label. Report n=5 and 20, products with changed hits, labels spent and signal-free markets. Check moments by exhaustive enumeration on a small fixture.

* E1. At n=20 the disagreement design more than halves the standard deviation of the pooled difference for **both** models.
* E2. Under this design at n=20, fewer than 10% of products on average reveal a nonzero signed label for the plain refit and fewer than 20% for source-aware.
* E3. At n=20 absolute observed net exceeds twice the design standard deviation for the source-aware model only. This is a signal-to-noise diagnostic using known labels, no hypothesis test. E2 is bounded by known totals, so treat these as design calculations.

Run scripts/discovery_audit.py on the registration 17 output.

### Scoring (written after the run) • 04fe4ce

**E1 fails, E2 holds, E3 fails.** The estimated difference has lower design noise when sampling disagreements. Neither comparison clears the two-standard-deviation diagnostic at twenty. All numbers below are exact under the specified audit design up to rounding. SD is in pooled hits. Revelation is the expected fraction of products where at least one nonzero signed label is found.

| Refit | Limit | Union SD | Disagreement SD | Union revelation | Disagreement revelation | Labels used on disagreements |
|---|---:|---:|---:|---:|---:|---:|
| Plain |5|44.06|28.99|0.41%|1.44%|2,548|
| Plain |20|20.66|12.43|1.52%|4.13%|7,772|
| Source-aware |5|74.02|62.23|0.79%|1.67%|3,041|
| Source-aware |20|35.12|28.89|2.88%|5.19%|10,726|

Union costs 3,640 or 14,560 labels. For the two models respectively, even a census finds zero signed nonzero labels in 675 and 620 products. Only 50 and 99 have unequal hit totals. A product with exactly offsetting hits can reveal a purchase without changing net utility. This diagnostic concerns evaluating fixed lists, a different problem from using early feedback to make a subsequent decision.

## Registration 19 • early signals and later decisions

Reused development data. The within-window timing split has not been scored for these lists. Recreate registration 17 exactly and require the same full-window signed counts for each comparison. For each product freeze both lists at launch. Among the m entrants and m displaced buyers, audit k=min(m,floor(n/2)) uniformly without replacement independently per side at budgets n=0,5,20. One spare at five. Reveal only whether each selected buyer purchased the product in days 0–6. Switch from the original-pool list to the expanded one only if audited entrant successes strictly exceed audited displaced successes. Remove audited accounts from both alternatives. No refilling. Score remaining first purchases in days 7–27. Unobserved earlier purchases earn zero. Common slots cancel. When k=m the choice is immaterial.

Compute exact expectation over audits using a hypergeometric count per side. Given x early hits among k, the expected late hits left on that side are L(1−(k−x)/(m−E)) for E early and L late hits, zero when m=E. This works because first hits are mutually exclusive over the two windows. Report switches with a decision left, expected signed hits relative to never switching and the corresponding always-switch difference. Also compute a ceiling that grants a chooser the actual early and late group counts and the two observed early hit counts, but hides the late labels of the sampled accounts. This is an upper bound for count-only policies. A chooser observing identities can do better.

* E4. At twenty, fewer than 5% of products switch with any positions left under either model.
* E5. At twenty, for both models the switch rule gains fewer than .01 hits per product over the better fixed choice under the same audit.
* E6. At twenty, even the privileged count-only chooser gains less than .05 per product over the better fixed choice for each model.

Predictions concern realistic delay in offline replay. No contact intervention or real expert. With the same data, finding a successful alternative rule afterwards would be exploratory. Run scripts/discovery_delay.py.

### Scoring (written after the run) • 18c3ecd

**E4, E5 and E6 hold.** All 728 full-window product comparisons reproduced. The table reports expected **totals over 728 products**, including fractional numbers of switches because we integrate over every possible audit. Each performance column is relative to keeping the original pool on the same remaining accounts. Always expanding loses in all six pooled rows, so keeping that pool is the better fixed choice.

| Refit | Budget | Labels | Actionable switches | Always expand | Switch rule | Privileged chooser |
|---|---:|---:|---:|---:|---:|---:|
| Plain |0|0|0|−6|0|21|
| Plain |5|2,098|1.06|−6.61|−.17|17.92|
| Plain |20|7,772|3.87|−4.68|−.46|11.10|
| Source-aware |0|0|0|−34|0|32|
| Source-aware |5|2,466|1.26|−32.30|−.38|30.11|
| Source-aware |20|10,726|4.77|−26.18|−1.03|24.06|

Plain entrant and displaced first purchases were 10 and 8 early, 27 and 33 late. Source-aware counts were 20 and 32 early, 48 and 82 late. At twenty the switch rule changed later hits by +.19, −.90, +.25 across dates for plain, +.30, −1.40, +.06 for source-aware. One period drives the negative direction. The count-only ceiling per launch was .0153 and .0331. Auditing removes options, so comparing those ceilings across budgets mixes information with lost opportunities. These are design expectations on a fixed development panel. They say little about higher-frequency responses, different policies, a real founder, or the effect of contacting someone.

## What to claim after this sprint

**Lead with the test of advice.** For each proposed change record who leaves the list. Ask whether an expert can identify replacements that improve on the strongest unassisted choices, including the same text and a fit trained on the enlarged pool. The easiest empirical trap here was the 18-hit improvement after refitting. Keeping the original pool recovered 22. The second trap was to treat the number of extra positives as attainable by our fitted ranker.

**Put per-launch learned trust on hold for this endpoint.** One week of purchases reveals too little in these paired alternatives. Start with a time-stamped, zero-feedback choice. If that works, test pooled learning across earlier launches and score later launches. Keep a separate sample outside the two frozen lists if evaluating discovery or either policy's absolute utility. Disagreement-only sampling gives zero support elsewhere.

### Novelty and competing explanations

This is a targeted check of adjacent work, supplemental to the earlier literature review. It cannot establish priority.

* [MetaHeac](https://nlp.csai.tsinghua.edu.cn/~xrb/publications/KDD-2021_MetaHeac.pdf) already expands audiences from seed users. A product-to-customer prediction direction or a small seed set is a weak novelty claim. Its experts are learned components. An ex ante human belief needs independent measurement.
* [Huang et al.](https://arxiv.org/abs/2206.14649) directly address cooperation between retrieval and ranking. [Dong et al.](https://arxiv.org/abs/2606.29947) diagnose retrieval bottlenecks under realistic cold-start candidate generation. A missed candidate count or ranker mismatch alone will not distinguish this work.
* [ContextGNN](https://arxiv.org/abs/2411.19513) combines local pair information with global scoring. [Subbaraman et al.](https://arxiv.org/abs/2511.21989) use selected histories and generated users to help new items. The small tower here cannot rule out stronger relational or semantic competitors. A history gap is a reason to run these controls, not evidence that the information is absent.
* [Sawade et al.](https://proceedings.neurips.cc/paper/2012/hash/92fb0c6d1758261f10d052e6e2c1123c-Abstract.html) study active model comparison under a labeling budget. [Kossen et al.](https://proceedings.mlr.press/v139/kossen21a.html) develop active testing with bias correction. The sampling idea has prior art. The value here is measuring how many delayed decisions could actually change in this setting.

The narrow open question is whether independently recorded, target-specific advice earns its slot against a competitive table-plus-text baseline and an equal number of matched replacements. A positive result would support incremental decision value in that domain. Establishing that the source contains information unavailable to any model, or that contacting a prospect causes a purchase, would require different evidence. See the [prospective protocol](../docs/paired-advice-pilot.md).

## Registration 20 • is a last-slot pilot worth someone's time?

Planning screen on the same 728 development products. Earlier totals known. No elicitation and no inference about the existence of expertise. Freeze registration 17's plain expanded-training refit on its **original pool** (361 hits). Take incumbents in positions 81–100 in order. Pair them in order with the top 20 new accounts proposed by the two-tower, sorted by this same refit. Use frozen customer-key tie breaks. Benchmark the same protocol with original ranks 101–120 instead. Twenty pairs per launch, no score caliper, no pair exclusions. Common customers across the two experiments do not constitute independent observations. Verify the refit's original and enlarged results against registration 17. The other 80 slots never change.

Write W for entrant-only first purchases within 28 days and L for incumbent-only purchases. A perfect expert can improve by W. An idealized chooser with the same accuracy p on each kind of discordance gains p(W+L)−L, with break-even L/(W+L). Report the equivalent values for a 60% chooser, discordant product counts, periods and the fraction of all questions that could affect performance. This sensitivity assumes symmetry conditional on which side wins. No accuracy is inferred. No claim of formal power.

* F1. For both pairings fewer than 1% of comparisons change hits even with full outcomes.
* F2. Even perfect overrides gain less than .1 hits per product in both designs.
* F3. At 60% symmetric accuracy predicted net is nonpositive for tower offers and positive for nearby ranks. Undefined break-even means the corresponding direction fails.

Run scripts/discovery_pairs.py. These rank pairs approximate a last-slot choice. Card quality, matching calipers, independent clusters and human judgment are outside this screen.

### Scoring (written after the run) • 13dbb25

**F1 and F2 hold. F3 fails.** All 728 earlier comparisons reproduced. Each design asks 14,560 questions and keeps 80 original slots fixed. The last twenty incumbents generated 40 hits. The two designs share the same incumbents.

| Offers | W | L | Different outcomes | Products with any difference | Products with a possible gain | Perfect extra hits per product | Break-even | Expected extra hits at 60% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Tower |40|38|78 (0.54%)|67|38|.0549|48.72%|8.8|
| Ranks 101–120 |49|40|89 (0.61%)|75|43|.0673|44.94%|13.4|

Tower W/L by date were 10/17, 16/13 and 14/8. Nearby ranks gave 8/18, 21/13 and 20/9. Two tower pairs had purchases on both sides. Always replacing gains 2 or 9 hits respectively, which is why performance against keeping alone is insufficient. The 60% sensitivity is positive for both and measures gain against keeping. It assumes equal accuracy in both directions among discordant cases. It says nothing about whether a practitioner could reach that level, what they would do on ties or how many changes a matched placebo would make.

**Decision.** Skip manual elicitation on these retail pairs. Even perfect judgment would improve at most 40 or 49 of 14,560 slot decisions. For a future partner, run the same feasibility screen on earlier launches before requesting expert time. Check the relative cost of an override and a missed opportunity, how many independent units contribute wins and whether more frequent endpoints answer the same business question. The paired workflow is available for a better setting. The reserved products remain untouched.

## Sprint decision • 15 December 2026

**Spend the next expert hour on identifying a higher-information outcome and verifying its historical coverage.** A partner with naturally recorded outcomes on both chosen and unchosen accounts is the priority. First ask for a data dictionary and approximate counts of independent launches, active accounts, positive events and response delay. No customer records are needed for that first check. Then run the paired feasibility screen locally on earlier launches. If the realistic ceiling clears a meaningful cost threshold and projected precision is adequate, freeze the [paired protocol](../docs/paired-advice-pilot.md) before any outcomes or answers are known. Skip a learned per-launch controller until incremental advice is established.

| Question | Finding | Consequence |
|---|---|---|
| Can the existing shortlist suffice? | 95.06% of missed attainable hits lie outside it. | Evaluate retrieval and ordering separately. |
| Does better retrieval deliver more buyers? | 517 extra positives, 33 entering and 35 leaving with the old model. The refitted control also fails to gain from expansion. | Require net gains against the same fitted scorer on the original list. |
| Can twenty early labels choose a list? | Fewer than five expected actionable switches in 728 launches for each model. | Test zero-feedback value first and investigate pooling across previous launches. |
| Should a practitioner label retail pairs? | At most 40 gains in 14,560 tower comparisons. | Reject that elicitation plan on this endpoint. |
| Does repeat competition explain the Wiki gap? | Masking closes 7.35% under overall checkpoint selection and 80.45% at epoch 26 for both. | [Report both comparisons](sprint48.md). The original prediction failed. |

All six discovery registrations and the two Wiki registrations are development analyses. The TG result uses the supervised setup from the CS224W code. It does not test pretraining. We have no empirical result about real expert value. The account read 88.38 compute units at the beginning and 85.87 after shutdown, a displayed decrease of 2.51. Summed T4 lifetimes at 1.32 units/hour suggest roughly 2.65 including setup. Metering can lag. No sessions remained active.
