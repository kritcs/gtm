# Can an apparent opportunity survive a second observation?

15 December 2026 • Development exploration. [Previous results](audience_sprint.md) showed that assigning real purchases randomly across competing lists reproduces most of the improvement available to an observer who knows the outcomes. A new test needs independent evidence for the choice. We look in three places. First use other people in the same audience. Then use a later time window. Finally use earlier launches to learn what to do before anyone responds. Measure improvement above both simple choices and above informative alternatives.

The main tasks use the same retail launches as before and a separate MovieLens panel. First ratings are a record of rating behavior. They cannot establish adoption, purchases, or the value of outreach. Human judgments have not been collected. All new research stays on CPU and uses no reserved markets.

## Registration 31 • Does a decision carry over to other people?

Reuse 20 existing accounts K and 20 alternatives R, disjoint within launch. Development retail full-window totals are known. No split totals have been examined for this registration. Let k,r be total successes over 28 days. Draw ten people without replacement independently from each side. Choose the group with more observed successes, breaking ties by a fair coin. Score only the other ten on the chosen side. Compare with keeping, replacing, the better pooled fixed action, a fair coin, a different launch's answer from the same date and a perfect chooser on the remaining people. The choice between ten people on each side consumes twenty labels and leaves ten eligible per side. Report five per side separately. Never compare raw hits across different remaining list lengths as a learning effect.

For each launch integrate all possible observed counts x,y under two hypergeometric distributions. For action probability a = 1[y>x] + 0.5 1[y=x], net gain over keeping is the expectation of a times ((r−y)−(k−x)). A uniformly chosen different launch on the same date supplies the wrong answer control, preserving expected replacement volume. Report the conditional finite-panel comparison, not a population test. Accounts and launches need not be independent for this calculation of the expected result of an independent sampling design. It assumes that seeing labels does not alter remaining outcomes. Same-window labels are hypothetical, so timing must be tested separately.

**A useful invariant.** When only one person in the union succeeds, either the support draw sees that person and the rest are tied, or the rest contain that person and the support is tied. The expected gain over a coin is exactly zero for this rule on those launches. Nevertheless all such launches contribute one unit to the sum of absolute outcome gaps. This limits label-based generalization on that panel. It does not bound the value of external information.

* X1. For each retail source, more than 70% of the total absolute difference comes from one-success launches. X2. For each, the ten-per-side choice gains no more than zero against the better fixed list. Report each separately.
* X3. The analogous share in MovieLens is below both retail shares. X4. On MovieLens the ten-per-side choice gains strictly above within-date wrong answers. A gain below the best fixed list is not sufficient for deployment even if X4 holds.
* Use 1e−9 numerical tolerance for zero, no hypothesis tests. Reconstruct the development counts from the registered retail and MovieLens scripts below, then run `.venv/bin/python scripts/field_split.py > runs/field/split.json`. All rows and dates retained, duplicates or malformed counts stop analysis. Only the exact within-market sampling expectation is claimed.

## Registration 32 • Rolling decisions from the same card

Reused H&M development cohorts only. Freeze scripts/field_cards.py before scoring. No claim about actual expert knowledge. Each prediction applies separately to nearby and tower on pooled March and May launches, using total first buyers among 100 slots. Date rows are descriptive. Each prediction holds exactly under its stated condition and fails otherwise.

* C1 predicts card hits at or below the rolling prior-only leader.
* C2 predicts card hits at or below the maximum pooled total of the five legacy policies.
* C3 predicts no positive gain over the matched random switch expectation at one-sided p ≤ .05. Fail only if gain exceeds 1e−10 hits and p ≤ .05.
* C4 predicts at least 75% correct identification of the alternative side on tower and below 75% on nearby. Count probe ties as half correct. Report share with fitted probability at least .80 for either side and share both confident and correct, each over all cards. These are model diagnostics. Confidence is uncalibrated and cannot establish what a human could infer.

Use registration 26 exports under runs/next. Check 728 unique products per source, complete joins, frozen choices, 361/357 incumbent/expanded totals and matching incumbent cards. February 1 trains March 15. Both earlier origins train May 1. Require 28 days of follow-up before using any historical target. Fit independently by source. The selector never sees policy indicators, probabilities, product identifiers, unrounded inputs or current outcomes. The source determines which model runs. The packet hash randomizes A/B as in the illustration. Use the static packet category lookup only to reproduce displayed type and department strings, including fallback labels. These retrospective names have no guaranteed historical vintage.

Fit no-intercept ridge with penalty equal to training launch count on A minus B first buyers. Use four A minus B differences rounded at the input exactly like the packet (one decimal, shares in percentage points, recency in days). Divide differences by training RMS or one if zero. Multiply each by a constant, each standardized numeric context (days from February 1, early buyers, four side means, clipped after scaling to ±3) and each one-hot category. Unseen categories get zero indicators. Choose A on a zero margin. The separate side probe uses the same design with both orientations per historical card and no-intercept logistic regression with C = 1 / original training count. Probe results never influence choices.

Rolling leader maximizes cumulative prior hits with ties in order keep, replace, summed, previous, learned. Compare also with the registration 26 winners previous for nearby and summed for tower. Both can be executed at decision time but their selection used these cohorts. Report every legacy policy, the hindsight maximum across these five over both scoring dates together and the perfect per-launch ceiling.

Within source, origin, displayed type and early buyer band (5–10, 11–20, 21–50), permute decoded switches preserving exact volume. Report exact uniform expectation and exact expectation under forced different donors (uniform derangements, singletons unchanged). Ordinary permutations may retain a card. Use 9,999 independent ordinary permutations and (1 + number at least as good) / 10,000 for a descriptive exchangeability check. Seed 20261215 plus 0/1/2 for March/May/pooled and 10 for tower. Report counts in nonsingleton strata, mixed decision strata and nonzero differences in mixed strata. Sparse or homogeneous strata supply little evidence. Comparing two sources across reused dates is exploratory.

From research run `OMP_NUM_THREADS=2 .venv/bin/python -m pytest -q tests/test_field_cards.py` on synthetic cases. After commit run `OMP_NUM_THREADS=2 .venv/bin/python scripts/field_cards.py`. Outputs are runs/field/cards_predictions.csv and runs/field/cards_summary.csv. Append scoring after the run.

## Registration 33 • Does the same retail audience win twice?

Reused H&M development launches only. The 28-day totals and the near-random hindsight opportunity are already known. The new question concerns timing within that horizon. No elicitation, external model, extra list, later origin, reserved product evaluation or claim about expert information.

### Predictions and decision

Score the following separately for nearby ranks and the tower. No combining sources because they share products and incumbent accounts.

- R1 predicts fewer than ten launches per source with nonzero signed differences in **both** windows. Ten is a minimum screening count, not a power guarantee.
- R2 predicts failure of the recurrence test. Passing requires positive T and all three inclusive upper-tail Monte Carlo probabilities ≤ 0.025. This uses a two-source Bonferroni threshold and requires agreement of all controls.
- R3 predicts that following the early winner, breaking ties with the existing learned decision, gives at most as many late hits as the highest observed total among the five frozen policies.

Each prediction holds on the stated condition, otherwise fails. Retire the direction on this panel unless all three predictions fail on the **same** source. A pass only motivates a fresh study. Any failed integrity check stops scoring for investigation. Report both sources and all dates even if overlap is zero. No alternate split, tie rule or threshold on seeing results.

### Time accounting

Reuse the original roster and saved tower additions. Rank by the three frozen training seeds 17, 29 and 43 and the original user tie order via audience_auto.train, plans and freeze. Train the January selector on decisions scored from December training alone. Refit the ranker on December and January. Their label windows were December 1–28, 2019 and January 1–28, 2020. The previous-origin policy starts with January and updates only after a complete 28 days. At each origin, profiles use days −60 through −1. Eligible products debuted within the preceding 30 days, traded in the preceding seven and had 5–50 early buyers. Exclude prior product buyers. Freeze all lists before extracting that origin's outcomes.

| Origin in 2020 | Early days 0–13 inclusive | Late days 14–27 inclusive | Last resolved origin |
|---|---|---|---|
| February 1 | February 1–14 | February 15–28 | January 1 |
| March 15 | March 15–28 | March 29–April 11 | February 1 |
| May 1 | May 1–14 | May 15–28 | March 15 |

Within each product and buyer take only the minimum purchase day across articles, with −1 for no event. No replenishment after early successes. Keep ranks 81–100 (K) versus original ranks 101–120 or the top 20 additions (R). Score only the marginal 20, since the first 80 are common. At day 14, assume complete reporting through day 13. This gives the early-winner policy 14 days of extra information. It has no claim to be available at launch. Count only future first purchases, never early hits as rewards. Repeated users across products can induce dependence.

Verify 728 unique products per source, incumbent and expanded totals 361 and 357, identical retained buyers across sources and 40 distinct accounts per decision. Match every source/date/product to runs/next/auto_launches.csv on W, L, old, offer, discordance, gain possibility, incumbent, expanded and all five policy flags. Also require K0+K1 = old and R0+R1 = offer on every row. This checks reconstruction against saved observations. The saved summary alone cannot establish individual nonbuyer identity.

### Analysis

For window t let Dt = Rt − Kt in first-hit counts. Sum sign(D0) × D1 over launches for T. Report early and late nonzero counts, their intersection, agreements and disagreements, T, all four cell sums and policy totals by date and pooled. Compare always keep, always replace, summed score, previous origin and frozen January ridge. The best observed total is a hindsight hurdle. Only score gates on pooled results within source.

Use NumPy seed 20261215 reset per source. In order, simulate 9,999 replicates per control. Report null mean and (1 + number at least observed) / 10,000.

1. Shuffle D1 within origin.
2. Shuffle D1 within origin and pre-origin buyer bands 5–10, 11–20, 21–50. Singleton strata stay fixed.
3. Conditional on K0, R0 and total late hits L, allocate L without replacement among 20−R0 replacement and 20−K0 incumbent survivors within launch. This yields expected D1 = −L × D0 / (40−K0−R0) when survivors exist, zero otherwise. This diagnostic isolates depletion under equal residual risk. The shuffles assume exchangeability and the depletion draws assume independent allocation across products. Shared shoppers and unmeasured heterogeneity can violate these assumptions.

As a descriptive disjoint-account check, sort stable account hashes within product and side and split into two sets of ten. Score sign(D0 on A) × D1 on B plus the reverse, summed over launches. Different buyers supply the early signal and late score in each direction. Neither the small halves nor this single partition create independent replications.

### Commands from research

Synthetic only before registration. After registration use the second command. Record training, per-origin planning and extraction, verification and analysis, total wall time and peak RSS. No timing estimates substitute for measurements.

```sh
OMP_NUM_THREADS=2 .venv/bin/python -m pytest -q tests/test_field_retail.py
OMP_NUM_THREADS=2 /usr/bin/time -l .venv/bin/python scripts/field_retail.py
```

Outputs stay local and ignored. runs/field/retail.csv contains source,date,product,K0,R0,K1,R1. runs/field/retail_accounts.csv contains source,date,product,side,account,first. The deterministic SHA-256 pseudonym uses the prefix field-retail-v1/ and the original identifier. It permits local joins across origins and sources and is not anonymization.

## Registration 34 • MovieLens first recorded rating screen

15 December 2026. Frozen before any rating inspection or scoring. Only the archive listing, README and checksum were checked. Run once from research after committing the script and registration.

```
OMP_NUM_THREADS=2 .venv/bin/python scripts/field_movies.py
```

### Source and scope

[MovieLens 1M](https://grouplens.org/datasets/movielens/1m/) from GroupLens, [official archive](https://files.grouplens.org/datasets/movielens/ml-1m.zip) saved as data/field/ml-1m.zip. [Publisher MD5](https://files.grouplens.org/datasets/movielens/ml-1m.zip.md5) c4d9eecfca2ab87c1945afe126590906 verified. Local SHA-256 a6898adb50b9ca05aa231689da44c217cb524e7ebd39d264c56e2832f2c54e20. Credit Harper and Konstan (2015), [The MovieLens Datasets](https://doi.org/10.1145/2827872). Follow the bundled README license. Keep all records and row-level outputs local, research use only. No endorsement implied.

The endpoint is the earliest recorded rating of a movie by an existing user, regardless of stars. A submission may reflect a viewing long ago or a batch of retrospective ratings. No purchase, exposure, viewing date, acquisition, advice or causal inference. The dump selects users who joined in 2000 and eventually had at least 20 ratings and supplied demographics. The cohort therefore has retrospective selection even though the algorithm sees only history. Static genre tags in the dump may have changed since the event. The archive endpoint and an observed late record cannot establish complete follow-up for every user. A miss means no recorded event in the window.

### Design

Use movie and user IDs and timestamps in ratings.dat and genre tags from movies.dat. Collapse duplicates to earliest timestamps. Origins are all 24 UTC month starts July 2000 through June 2002, inclusive. At each origin use strictly earlier first pairs for all features. Recent means the preceding 28 days including its lower boundary. Require at least one recent rater and group by lifetime previous distinct raters, 5–50, 51–500 and 501 or more. Per group take up to 100 movies with the most recent-window raters, breaking ties by ascending movie token. No backfill. At most 7,200 movie-dates. Neither future activity nor future movie popularity enters selection.

Exclude prior raters of the target. Require 40 remaining users with at least one recent first pair, otherwise skip before scoring. K takes the 20 with most recent-window first pairs. R takes 20 from the remainder with the most recent-window first pairs sharing at least one target genre, counting each shared movie once. Break R ties by K's ordering, K ties by ascending user token. Tokens are the first 24 hex digits of SHA-256 of ml-1m/user/ID or ml-1m/movie/ID in ASCII decimal notation. These local pseudonyms permit matching and are not secure anonymization. Freeze both lists for 28 days. Report K0,R0 for days 0–13 and K1,R1 for days 14–27. No replacements and no repeat successes for the same pair. Retain all-zero rows.

### Predictions and decisions

Pool all eligible movie-dates equally. Predictions are independent directional checks. Also report each history group separately without changing the pooled decision.

1. Hindsight opportunity is positive. Sum of max(K1,R1) exceeds max(sum K1, sum R1). A tie fails.
2. Earlier wins do not transfer above the same-date reference. Sum of sign(R0−K0) × (R1−K1) is at most the exact mean under uniformly permuting later differences within each date. Within each history report, shuffle only within that group and date. A positive excess fails this prediction.
3. Choosing R when R0>K0 and K otherwise gains at most zero later hits above the better pooled fixed list. Report differences against both fixed lists. Positive gain fails this prediction.

Stop and document invalid archive, absent follow-up through the final horizon, invalid lists or no usable markets. Report the number of rows with unequal totals in both halves. If none, treat recurrence as unsupported even if the numerical checks hold. Advance the temporal rule only if opportunity, excess above shuffle and gain over both fixed lists are all strictly positive with at least one such informative row. Otherwise stop. No changing the dates, history bands, ranks or tie rule after inspection. Shared users, repeated movies, unequal activity and depletion of first raters limit interpretation. The shuffle mean is descriptive, with no independence or significance claim.

## Scoring (written after the run) • registrations 31–34, 24f3b02

### 31 • Learning from one half and scoring the other

**X1 and X2 hold for both retail comparisons. X3 and X4 hold.** The difference between the lists came largely from launches with exactly one success among their forty distinct accounts. Those launches contribute zero to the fair-tie rule's gain above a coin. This is a deterministic statement about that rule and sampling design. A person with other information could still make a valuable prediction.

| Decision panel | Launches or movie-dates | No hits | One hit | Two or more | Sum of absolute hit differences | Share from one-hit decisions |
|---|---:|---:|---:|---:|---:|---:|
| Retail, learned retrieval |728|660|58|10|66|87.9%|
| Retail, nearby ranks |728|653|64|11|79|81.0%|
| MovieLens 1M |6,879|4,868|1,367|644|2,150|63.6%|

**Expected additional hits** after sampling ten accounts per side. The totals are expected values across all possible support draws. The hindsight column lets a chooser see the remaining labels and compares it with the stronger pooled fixed action. A wrong answer means borrowing the decision from another launch or movie on that date.

| Panel | vs keep | vs replace | vs coin | vs wrong answer | vs better fixed | Hindsight over fixed |
|---|---:|---:|---:|---:|---:|---:|
| Learned retrieval |−.43|−1.43|−.93|−.94|−1.43|17.61|
| Nearby ranks |3.25|−1.25|1.00|.90|−1.25|18.55|
| MovieLens 1M |−46.23|78.77|16.27|6.79|−46.23|552.50|

Five per side also lost to the stronger fixed list by 1.44, 2.58 and 78.60 hits respectively. It scored −.70, +.73 and +7.01 relative to wrong answers. In movies, a positive comparison with the wrong answer coexists with a substantial loss to simply keeping the activity list. A matched control detects targeting. It does not establish practical value.

### 32 • Can the source be distinguished, and can the winner be predicted?

**C1 fails on both. C2–C4 hold on both.** The prior leader kept the current list throughout. The card model beat this deployable rule by six or ten hits but lost to the best fixed or automatic policy measured over the two later dates. These are distinct hurdles.

| Source and period | Decisions | Keep | Replace | Sum | Prior cohort | Earlier ridge | Rolling leader | Card | Perfect |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tower March |238|142|145|146|142|143|142|145|154|
| Tower May |250|107|113|114|113|113|107|110|120|
| Tower pooled |488|249|258|260|255|256|249|255|274|
| Nearby March |238|142|150|142|142|142|142|147|160|
| Nearby May |250|107|118|107|118|106|107|112|126|
| Nearby pooled |488|249|268|249|260|248|249|259|286|

The learned-retrieval card switched on 244/488, scoring −.86 vs the exact matched expectation and −.97 vs forced wrong donors. Nearby switched on 228/488 and gained 1.42 and .83 respectively. Ordinary permutation upper-tail frequencies were .7282 and .3828. Of the 404 movable observations per source, only 26 and 34 respectively had nonzero hit differences in strata with mixed actions. The two historical reference choices from registration 26 scored 260 each.

**Blinding matters.** A separate classifier inferred which side came from the alternative generator on 84.0% of tower cards and 57.2% of nearby cards. Its predicted probability reached .80 for one side on 23.0% and .61% respectively, with confident and correct fractions of 23.0% and .20% of all cards. Side recognition remained 85.7%/82.4% and 57.1%/57.2% on the separate dates. These are diagnostic accuracies for a classifier. No human was tested. Randomizing A/B and removing labels can leave distinctive distributions visible. Any prospective study should test whether a source-aware automatic baseline can explain the observed benefit.

### 33 • Little evidence that the early winner repeats on retail

All six directional predictions hold. The 728 products, first-purchase identities, legacy policy flags and original 361/357 scores passed the frozen checks. No source met the rule to advance. The 20 slots differ per audience and the common 80 are excluded here.

| Source | Early K/R | Late K/R | Non-tied early / late | Non-tied twice | Same / opposite | Signed T | Cross-person T |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tower |17/25|23/17|36/35|5|1/4|−4|2|
| Nearby |17/32|23/17|45/37|8|5/3|2|0|

For tower, the date, matched and depletion reference means were −.033, −.085 and −.125, with upper-tail frequencies .9993, .9982, .9812. For nearby the means were .083, .215 and −.196 with frequencies .1642, .2140, .3379. The test has little opportunity to distinguish effects. The decision uses all early events over forty accounts and therefore asks a different question from a twenty-label audit.

| Source | Keep | Replace | Sum | Previous | Ridge | Follow early | Follow by date | Best single policy by date, chosen separately |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Tower |23|17|21|19|20|18|7, 6, 5|12, 8, 6|
| Nearby |23|17|23|27|20|23|10, 8, 5|12, 9, 7|

Tower date overlaps were 1,2,2 with T −1,−2,−1. Nearby overlaps were 1,5,2 with T −1,1,2. The decision hurdle is the best single pooled policy. Training 22.91 s, origin planning 2.51/2.48/2.63 s, outcome extraction .065/.068/.064 s, checks and export .51 s, total process time 33.01 s, maximum RSS 1.59 GB on this run.

### 34 • Transfer and decision value differ on first ratings

M1 holds, M2 fails and M3 holds. The pooled signed comparison exceeded its same-date expectation. The direct tie-to-K policy **tied** the stronger pooled fixed action at 504 late ratings. The preregistered rule to advance fails. The 438-hit hindsight advantage is over the late fixed list and has a different denominator from registration 31.

| Earlier raters | Movie-dates | Early K/R | Late K/R | Differ twice | T | Same-date mean | Hindsight gain | Follow vs keep / replace |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|5–50|2,292|83/67|49/21|9|−4|−2.84|21|−6 / 22|
|51–500|2,400|359/284|139/173|63|10|2.89|125|5 / −29|
|501+|2,187|672/511|314/310|167|24|3.31|260|3 / 7|
|All|6,879|1,114/862|502/504|239|30|4.23|438|2 / 0|

**An unexpected dependency.** T ignores early ties. Giving each tie a fair coin would change the expected gain above best fixed to (T−|ΣD1|)/2 = 14. Always using R for ties instead gives +28. This is post-run arithmetic for this panel. It neither reverses the original gate nor licenses selecting the favorable default. A future evaluation should report how many decisions actually came from feedback and what the fallback contributed. Tests on a second dataset and a historical fallback must keep all results.

## Registration 35 • MovieLens 100K replication

15 December 2026. Frozen before inspection of any 100K outcomes. Only archive hashes and publisher documentation consulted. The known 1M results motivate the predictions. This earlier collection tests a fixed rule on a different release of the same platform. It cannot establish independence of users or platforms.

### Data and permitted use

[GroupLens MovieLens 100K](https://grouplens.org/datasets/movielens/100k/), [archive](https://files.grouplens.org/datasets/movielens/ml-100k.zip) in data/field/ml-100k.zip. Verified [publisher MD5](https://files.grouplens.org/datasets/movielens/ml-100k.zip.md5) 0e33842e24a9c977be4e0107933c0723. Local SHA-256 50d2a982c66986937beb9ffb3aa76efe955bf3d5c6b761f4e3a7cd717c6a3229. Credit F. Maxwell Harper and Joseph A. Konstan (2015), [The MovieLens Datasets: History and Context](https://doi.org/10.1145/2827872). The [bundled README](https://files.grouplens.org/datasets/movielens/ml-100k/README) permits research, requires acknowledgment in publications and forbids implying endorsement. No redistribution without separate permission. Commercial or revenue-bearing use needs prior GroupLens faculty permission. Keep raw data and row outputs local. No endorsement implied.

### Frozen design

The publisher gives September 19, 1997 through April 22, 1998. Use every UTC month start with both complete 28-day windows on the calendar, November 1 and December 1, 1997 and January 1, February 1 and March 1, 1998. Require 100,000 valid unique rating pairs, 943 users with at least 20 ratings each, 1,682 movies, binary metadata for all 19 genre fields (including unknown), stars 1–5, timestamps covering the analysis horizons and within the published dates allowing April 23 UTC for local time. Stop on failed validation, duplicate pairs, invalid lists, no usable markets or missing same-date donors in the pooled analysis. Never shift dates or backfill.

Reuse registration 34's list builder and tie order unchanged. At each origin count distinct prior raters with timestamps strictly before origin. Require activity in the preceding 28 days including the lower endpoint. Within each of 5–50, 51–500 and 501+ select up to 100 movies by descending recent distinct raters before checking list feasibility. Exclude prior target raters and require at least 40 remaining recently active users. K takes the 20 most active by recent distinct movies. R takes the next 20 by recent count sharing any target genre, breaking ties by K order. Movie and activity ties use the original ml-1m token order for reproducibility. Account exports use the first 24 hex digits of SHA-256 of ml-100k/user/ID to avoid cross-file ID confusion. Pseudonyms do not anonymize users.

Freeze before matching future events. Count first recorded ratings of any stars in days 0–13 and 14–27, no replenishment, retaining zeroes. Outcomes measure submissions only. Retrospective selection for total ratings and demographic completeness, static tags of uncertain vintage, possible batch submissions, incomplete follow-up, depletion and shared people and movies limit inference. No claims about purchases, exposure, expert advice or causality.

### Predictions and gates

Pool movie-dates equally. Report dates and bands separately, with controls recomputed in each subset. Empty subsets give count zero and singleton dates in a subset make its matched comparison unavailable. Use K on ties for both primary rules. Report a fair coin in expectation (registration 31's original split rule) and R on ties as sensitivities. No changing the primary after scoring.

1. P1 predicts positive late hindsight gain, sum of per-movie-date maxima minus the better fixed total.
2. P2 predicts T = sum sign(R0−K0) × (R1−K1) above its exact date permutation mean, the sum over dates of summed early signs times mean late difference.
3. P3 predicts at most zero gain following the early winner on late outcomes over the better fixed total.
4. P4 predicts positive cross-person gain above matched answers.
5. P5 predicts at most zero cross-person gain above the better fixed total.

For cross-person comparisons use all 28 days. Independently sample ten of twenty people on each side without replacement and choose by observed successes. Score only the other ten on the chosen side. Integrate both hypergeometric counts exactly as in registration 31. Compare against each fixed side on the same held-out people and the expected action of a uniformly chosen different movie on the same date, preserving expected switch volume. Within a support tie the held-out difference equals the original difference. This is a hypothetical information test, unavailable at launch.

Each prediction holds exactly as stated and otherwise fails, treating differences within 1e−9 of zero as zero. Advance the temporal rule only with positive late opportunity, positive signed excess, a row with unequal sides in both windows and strictly positive late gains over both fixed lists. Advance the hypothetical cross-person rule only with strictly positive gains over matched and both fixed lists. Otherwise stop each respective direction. These descriptive screens do not test statistical significance.

From research run synthetic tests with `OMP_NUM_THREADS=2 .venv/bin/python -m pytest -q tests/test_field_replication.py`. After registration run `OMP_NUM_THREADS=2 .venv/bin/python scripts/field_replication.py`. Outputs are a JSON report on stdout plus runs/field/ml100k.csv and runs/field/ml100k_accounts.csv in registration 34 format with source ml100k. Append scoring separately.

## Registration 36 • mathematical verification

The [split theory](../docs/field-theory.md) and [independent audit](../docs/field-proof-review.md) distinguish what can be inferred about conditional value from observed labels. Synthetic verification only. No real predictions. Run `.venv/bin/python scripts/field_proofcheck.py` with exact fractions. Require that (i) for all two-sided binary vectors with 2–4 people per side and every proper nonempty balanced support, the moment, means and coin formula reproduce explicit partition averages, (ii) for 2 or 3 per side on independent Bernoulli grids with risks 0, .5 or 1, the heterogeneity penalty and conditional value inequality hold at every monotone threshold, and (iii) the moment bounds hold on the enumerated latent mixtures and the counterexamples have their stated values. Any discrepancy fails the check. Small unit tests ran in development. Passing finite examples cannot prove the general theorem.
