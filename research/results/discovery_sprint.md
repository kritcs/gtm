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
