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
