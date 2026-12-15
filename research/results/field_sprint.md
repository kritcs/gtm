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


## Scoring (written after the run) • 35–36, e295638

### 35 • Earlier MovieLens release

P1, P3, P4 and P5 hold. P2 fails. **Neither rule advances.** Following the early leader with K on ties scored 70 late first ratings versus 82 from K and 59 from R. The two windows had unequal counts simultaneously in 30 of 955 cases. Signed transfer was negative on both populated activity bands. This is a reversal relative to the pooled sign on MovieLens 1M. It is a same-platform stress test with different activity and eligibility, without independent replication of a deployment effect.

Here Δ is the total over the better fixed option on the same rows. Matched Δ uses a different product on the same date. The two split columns score only the other ten people per arm after ten labels per arm. Their primary default is K for registration 35. References are recomputed within each row, so contrasts need not add.

| Prior raters or date | n | Early K/R | Late K/R | Differ twice | T | Shuffle | Late hindsight Δ | Late Δ | Split matched Δ | Split fixed Δ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|All|955|187/115|82/59|30|-16|0.777|51|-12|1.096|-2.229|
|5–50|500|74/33|26/32|14|-10|-0.090|25|-12|-1.134|-1.618|
|51–500|455|113/82|56/27|16|-6|1.935|20|-6|1.532|-0.611|
|501+|0|—|—|—|—|—|—|—|—|—|
|1997-11-01|155|14/23|7/9|1|-1|0.052|7|-3|1.678|-3.368|
|1997-12-01|200|46/42|45/20|19|-11|0.750|14|-9|-2.360|-3.934|
|1998-01-01|200|52/17|19/18|6|-4|0.165|16|-2|-1.551|-2.868|
|1998-02-01|200|16/15|8/8|1|1|0.000|8|1|1.112|1.053|
|1998-03-01|200|59/18|3/4|3|-1|-0.190|3|-2|2.217|1.389|

**Prespecified sensitivities.** Expected fair ties and R ties respectively change the pooled late gain to −19.5 and −27, split gain over fixed to −24.875 and −47.521, and split gain over matched to −3.191 and −7.477. Hindsight advantage over fixed for the split was 73.203. In particular the modest matched improvement with K on ties does not hold for a fair tie, which was the original registration 31 rule. All checks passed. The command above emits the complete per-band and per-date sensitivities.

### 36 • The finite checks passed

All three verification families passed with exact fractions, including the counterexample to weakening mutual conditional independence to three-wise independence for a nonlinear decision rule. The [proof](../docs/field-theory.md) and [review](../docs/field-proof-review.md) specify the assumptions. No real panel was shown to meet them.

## Registration 37 • Can a chronological default rescue early decisions?

15 December 2026. Development follow-up to the field screens, proposed before scoring this analysis. Existing development summaries and the motivating concern about ties make this exploratory. The designer did not inspect the new rows. The lead knew the preceding aggregate results, including registration 35. Freeze this text and scripts/field_fallback.py before scoring.

**Predictions.** For each of movies, ml100k, nearby and tower separately, let F be the pooled late hits from following the early winner with historical fallback. F1 predicts F ≤ the chronological rule on all rows. F2 predicts F ≤ the larger of the two pooled fixed totals. F3 predicts F ≤ the expected total with another decision's advice matched as below. Each holds exactly under the stated inequality. Report all 12 outcomes, no source selection, pooling or voting.

**Decision.** Advance a source to fresh investigation only when all three predictions fail there, the pooled agreement count exceeds disagreement, pooled signed transfer is positive, and each of the following also beats all three references strictly.

* Retain only the earliest row per product and replay the whole analysis.
* Omit each origin in turn. Check both subtracting its contributions with later choices unchanged and replaying the remaining origins without the omitted history. Recompute the better fixed total each time.

Empty comparisons fail the gate. No alternate tie choice or single favorable date can rescue a failure. All comparisons use exact integers or rational expectations before JSON rounding. This gate does not supersede any earlier stopping rule.

### Procedure

Use the existing source,date,product,K0,R0,K1,R1 panels under runs/field. Require all four sources and unique keys, canonical ISO dates, nonnegative integer counts, K0+K1 and R0+R1 each at most 20, and identical retail incumbent keys and counts across alternatives. Stop on malformed input. Rely on the upstream roster checks for exactly 20 disjoint accounts per side, complete horizons and earliest events. Counts alone cannot certify identities. Retain zeros. Each product-date gets one decision. Never replace an early success.

For a given source at origin d, sum R1−K1 over all rows from origins at least 28 days earlier. Freeze this total at launch. Historical choice is R if strictly positive and K otherwise, including the initial origin. No earlier training cohorts. Use this choice for every row in the chronological baseline. At day 14 the proposed policy instead takes R when R0>K0, K when K0>R0 and the historical choice on ties. Count only late first events on days 14–27. This is a replay assuming full feedback on both sides and no effect of observation on outcomes.

Report hits and differences against fixed K, fixed R, historical choice and follow with ties always K, always R and a fair coin in expectation. The better pooled fixed arm uses hindsight. The tie variants are descriptive. Report rows, ties, late net on ties, decisions differing from history, nonzero gains and losses versus history, and replacement volume by origin and pooled.

For the matched reference use the proposed binary action of a uniformly drawn **different** product within source, date and exact K0+R0. If a stratum of size n has b replacements and own action a, expected late hits are K1 + (R1−K1)(b−a)/(n−1). Singletons retain their action and contribute zero excess. Expected replacement volume is preserved. Report singleton counts, rows in mixed-action strata and those with unequal late hits. This controls for observed early volume and origin, without conditioning on future activity.

For D0=R0−K0 and D1=R1−K1, count agreements when D0 D1>0 and disagreements when negative. Also report T = sum sign(D0) D1. Zero gaps contribute neither agreement nor disagreement. A positive count difference can mask losses of many hits. Even T>0 measures twice the gain over random choice on decisive rows, while the actionable increment over history is sum (a−historical action) D1. Report distinct products, repeated products and excess appearances. First-appearance and omitted-date analyses probe sensitivity to concentration. Shared active users can persist even across products and origins. These aggregate comparisons cannot isolate those users, give independent replications or warrant significance claims. The retail sources reuse launches. Ratings measure recording behavior. None of these outcomes establishes influence of advice or outreach.

### Commands from research

Synthetic checks only before freeze.

```sh
OMP_NUM_THREADS=2 .venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_field_fallback.py
```

After registration and completion of movies.csv, ml100k.csv and retail.csv only, run once and retain the full local output.

```sh
OMP_NUM_THREADS=2 .venv/bin/python scripts/field_fallback.py > runs/field/fallback.json
```


## Registration 38 • Shared accounts and sensitivity to individual histories

Existing results motivate this diagnostic. For each source separately, O1 predicts a strictly positive mean number of shared accounts per unordered pair of launches on the same date, unavailable without pairs. O2 predicts that the minimum expected fair-tie temporal gain over the stronger fixed list, over the original panel and every single account deletion, is nonpositive. Each holds exactly as stated. Reconcile 20 unique members on each side and first-event days with all four counts. Stop on integrity failure.

Keep every roster frozen and remove each account's observed successes in turn everywhere in the source. Recompute early decisions, late differences and the better fixed total. Report membership and late-hit concentration, signed transfer contributions and deletion ranges. This isolates sensitivity to the recorded hits. It cannot recover counterfactual lists, rule out group dependence or certify statistical precision. Run `.venv/bin/python scripts/field_overlap.py` after registration.

## Registration 39 • Independent ledger audit

The second implementer saw neither inputs nor other implementations. The lead has seen the earlier results. After registration, run
`.venv/bin/python -B scripts/field_independent.py` in research for JSON Lines, one record per source.
Optional positional CSV paths override the three defaults. Values are exact fractions until JSON conversion.
Compare counts exactly and common statistics to absolute tolerance 1e-10 hits per launch.
Any mismatch requires reconciliation before using that statistic. This checks arithmetic only.

### Score definitions

A launch is a source, date and product. K and R each contain 20 people. Each person can hit once across the two periods.
The split pools both periods, draws ten people independently per arm without replacement and scores the remaining ten.
The temporal rule observes early counts and scores late first hits among the same original twenty per side.
Thus early hits reduce later opportunities. These designs have different denominators and neither estimates outreach effects.

For each arm with h pooled hits, count subsets yielding x probe hits by choosing x of h and 10−x of 20−h.
Sum over pairs of subsets using products of these counts. On each pair score the selected remainder directly.
Fair splits a tie equally. The other two policies always take K or R on a tie.
The coin ignores the probe. Fixed is the larger source-wide mean of the two unconditional arm scores.
Hindsight is the mean of the larger realized evaluation count within each launch, including expectation over splits.

Let D be the probe gap K minus R and G the evaluation gap. The fair gain over coin is E[sign(D)G]/2.
The extra gain from taking K on ties is E[1{D=0}G]/2. Taking R subtracts the same amount.
In temporal mode signed_persistence is E[sign(D)G]. In split mode write H for the pooled gap.
Then G=H−D, so fair gain equals E[sign(D)H]/2 − E|D|/2. The first term is the split signed_persistence field,
using the unconditional half-population gap. The second is hindsight_vs_coin by complement symmetry.
The split tie shift uses the entire H on tied probes. A positive gain with deterministic ties alone does
not establish that the sign predicts the later winner.

Matched comparisons average only launches with another product on the same date in the same source.
A uniform derangement sends each target a uniformly chosen other launch's decision in expectation.
An independent split on the donor leaves the target's expected remaining count at half its pooled count per arm.
The suffix vs_matched compares own to swapped on that subset. vs_fixed_matched refits the stronger
fixed arm on that subset. Singleton fractions by launch and by date are separate.
For sensitivity, vs_swap_singleton_coin assigns a coin to singleton controls and vs_swap_singleton_self
keeps singleton decisions unchanged, both averaged over all launches. Missing matched statistics are null.

### Checks before interpreting scores

- Reconcile source and date counts, repeated product IDs across dates, singleton weighting and arm sizes.
  Inspect upstream construction separately for disjoint people, first-hit deduplication, leakage and time coverage.
- Compare both unconditional arms, coin, fixed, hindsight, match eligibility and each tie policy before comparing gains.
  Report sign and tie contributions separately and scrutinize concentration by date and repeated products.
  Shared people across launches cannot be diagnosed from counts alone.
- Five synthetic tests passed, including all 441 pooled count pairs and explicit enumeration of four-launch derangements.
  The first grid run caught a factor of two in the split tie identity, corrected before any empirical scoring.
  Rerun with `.venv/bin/python -B -m unittest discover -s tests -p test_field_independent.py`.

## Scoring (written after the run) • 37–38 and first attempt at 39, b6a1c1e

### 37 • A historical default still misses at least one hurdle

F1, F2 and F3 predict nonpositive increments against history, fixed and matched respectively. A tick means the prediction held. Every source failed the advance rule. Condition the matched exchange on date and the number of early hits. Denominators are all decisions, including singletons whose actions stay fixed.

| Source | Ties / n | Agree / disagree | Changed from history | Follow | History | Best fixed | Matched | F1 / F2 / F3 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Tower |692 / 728|1 / 4|23|20|23|23|21.462|✓ ✓ ✓|
| Nearby |683 / 728|5 / 3|31|25|23|23|25.053|✗ ✗ ✓|
| Movies 1M |5,583 / 6,879|128 / 111|626|485|457|504|475.541|✗ ✓ ✗|
| Movies 100K |710 / 955|7 / 23|92|52|57|82|59.543|✓ ✓ ✓|

The two retail alternatives use the same launches. Registration 33 used a ridge fallback. With historical ties the nearby gain of two hits is fully reproduced by exchanging choices with another product with the same early volume. In MovieLens 1M, targeting improves on both the lagging historical policy and the matched control but loses 19 to replacing everywhere. These are different diagnostics and can lead to opposite judgments.

The 1M and 100K releases had 2,268 and 503 unique films. Retaining first appearances gives respective increases of +9 and −8 above history, −26 and −10 above fixed, −.04 and −5.65 above matched. Retail has no repeated products. Leaving out each date with later policies frozen cleared the three hurdles on 0/3, 0/3, 0/24 and 0/5 deletions in table order. Replaying from scratch cleared them on 0/3, 1/3, 0/24 and 0/5. Full per-date and deletion results are emitted by the registered command.

### 38 • The favorable sensitivity depends on one account

O1 and O2 hold for each source. The six files reconciled with exactly twenty distinct accounts on each side and no overlaps between sides on a decision. The two lists **together** have forty members. For each source we count the intersection of these sets across pairs of decisions made on the same date.

| Source | Mean shared / 40 | Distinct people | Late hits / people | T | T range after deletion | Fair gain | Fair range after deletion |
|---|---:|---:|---:|---:|---:|---:|---:|
|Tower|.575|12,429|40 / 39|−4|−5 to −2|−5|−5.5 to −4|
|Nearby|.323|15,109|40 / 40|2|0 to 4|−2|−3.5 to −1|
|Movies 1M|21.264|2,293|1,006 / 219|30|22 to 36|14|−10 to 17.5|
|Movies 100K|20.583|583|141 / 40|−16|−17 to −9|−19.5|−22.5 to −10|

**One** of 2,293 single-person outcome deletions erased the positive fair-tie comparison in 1M. All single deletions preserved the positive sign of T there. The fixed reference is recomputed each time. Removing a person's recorded hits from lists chosen with their history intact measures sensitivity to that person's outcomes. It says nothing about what a refitted policy would do. The script emits the full concentration table, excluding identifiers.

### 39 • Input stop and amendment before any independent scores

The first invocation stopped on “duplicate launch” before emitting any independent scores. The evaluator expects one source per input. Retail stores two designs in one file and intentionally shares product-date keys. Registration 39 defines the key as the triple including source. The CLI now partitions by source before calling the unchanged single-source evaluator. A regression test admits the two designs and still rejects true duplicates. Retry on the same files with the same predictions, tolerances and denominators. The [report CLI](../scripts/field_report.py) also accepts multiple sources for external users.

### Scoring (written after the run) • 39 retry after 8c30887

All four sources agree, all dates have peers, no singletons in the date-only exchange. The independent rational calculation matched all 75 comparisons in [the reconciliation script](../scripts/field_reconcile.py) to within 1.4 × 10⁻¹⁷ per decision. This includes 14 checks each on tower, nearby and 1M and 33 on 100K across both designs. The input correction left every per-source calculation unchanged. This tests the arithmetic conditional on the panels. Unknown exposures, overlapping people and measurement timing remain limitations.

From research/ save the standard outputs of field_split.py, field_replication.py and field_fallback.py in runs/field/split.out, runs/field/replication.out and runs/field/fallback.json respectively. Then run the following.

```sh
.venv/bin/python scripts/field_independent.py > runs/field/independent.jsonl
.venv/bin/python scripts/field_reconcile.py
.venv/bin/python scripts/field_report.py --example > runs/field/example.csv
.venv/bin/python scripts/field_report.py runs/field/example.csv
```
