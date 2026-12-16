# Do specialists know which individual will act?

[Plan](../docs/third-party-plan.md) · 16 December 2026 KST

### Commercial sources screened first

The [B2B consulting study](https://www.mdpi.com/2571-9394/2/3/15) compares salespeople with a model on closed opportunities. We found no public deal-level forecast release. [GitLab describes snapshots](https://handbook.gitlab.com/handbook/enterprise-data/marketing-analytics/marketing-analytics-data/marketing-analytics-data-l2r/) with [controlled access](https://handbook.gitlab.com/handbook/enterprise-data/data-governance/data-management/). [Maven's company is fictional](https://mavenanalytics.io/data-playground/crm-sales-opportunities). [Olist](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist) does not document a human forecast of a later lead outcome. This screen does not establish that no such release exists.

## Registration 61 · Is the court archive usable?

The [Supreme Court Forecasting Project](https://wusct.wustl.edu/) recorded legal specialists' predictions for new justice–case pairs. [Ruger et al., pp. 1168–71](https://wusct.wustl.edu/media/man2.pdf#page=20) describe posting before oral argument, later coding outcomes and exclusions for ambiguity. The authors attest to timing. We have no independent time receipt. The authors [corrected an input bug after the term](https://wusct.wustl.edu/data.php.html). The archive's machine therefore serves as a retrospective reference. Expert slots are anonymous and local to a case. The published comparisons are known. No pristine holdout, actual probabilities, stable expert ID or claim about customers.

Before registration we read the paper's methods, website notices, archive headers, an example feature row, one historical row, HTML structure on the first two cases with disposition words masked, and the membership lists in a template. No accuracy calculation or association screen. The command-line HTTP client received a 403 for the data description, available via the public web page and Python requests. No sign-in. Use public static pages only, no scripts executed from them. Keep all raw inputs private. No redistribution license established.

**Roster.** All numeric case links in [the case index](https://wusct.wustl.edu/cases.php.html). Parse each posted model, expert and actual division into disjoint reverse and affirm sets covering all nine distinct members. Abstention, recusal, ambiguous text or missing membership makes that column unknown. Require a displayed argument date, a complete model and at least two complete experts for eligibility. A fully linked case adds all nine known actuals. Preserve unknowns. Check optional matching to the authors' final input dockets separately. Never add replication-only cases. Two readers independently reconstruct all vectors. Count expert variation within eligible cases from their fraction predicting reversal.

| Intake prediction | Hold iff |
|---|---|
| D1 | At least 65 cases listed |
| D2 | At least 60 fully linked cases |
| D3 | Every page fetched, parsed and both readers agree exactly |
| D4 | At least 40 eligible cases with some variation across justices in the fraction predicting reversal |

Require D1–3 for model scoring. D4 is a warning about scope. Report every failure. Fix technical problems with a fresh registration before re-running. No predictive comparisons here. From research/ run `.venv/bin/python -m scripts.court_intake` after publication. Cache once under ignored runs/third/court/. [Reader](../scripts/court_intake.py) and [independent implementation](../scripts/court_check.py).

## 61 · Scoring (written after the run)

D1 and D4 hold. 76 cases listed and fetched, 61 varying panels. **D2 fails** with 59 complete out of 66 eligible cases. **D3 fails.** 75 pages agreed, covering 324 complete vectors. The one discrepancy was a model column. The split-on-whitespace reader treated two comma-joined surnames as one token. Inspection of out-of-vocabulary tokens also found a single-letter error in one surname. Stopped before scoring. Original local vectors digest `7f9e2b4542fd741b31f80187489b1a7a4e817314a67b2691c2bf13ca65881c64`.

## Registration 61a · Text corrections only

Recognize the comma between Souter and Thomas as a delimiter and the unique typo Ginsbug as Ginsburg. A corrected ballot must still be a disjoint partition of all nine justices. Apply uniformly before checking complete ballots. Keep incomplete votes, recusals, split opinions and unexplained text unknown. No reconstruction from a majority count or another ballot. D1–4 and all thresholds unchanged. Reuse cached pages and the same command, preserving the prior result separately. Add a count of eligible docket links for the optional historical comparator. The initial index and final replication archive have respective SHA-256 digests `f777cae561c0e03c30d6cda5173bb45aa8b732028f47bfc4e41d4fee1c22b56c` and `f6227c64177fa9188ceeb4ea703fa46e94a49e691037642270e0c045a88c253a`.

## 61a · Scoring (written after the run)

All four rules hold after repair. 76 dated pages, 329 complete vectors with exact reader agreement. 74 model and 68 actual columns complete. Respectively 41, 29 and 6 pages had three, two or one complete specialist forecasts. 68 eligible, including 61 fully linked, seven unknown outcomes, 63 varying panels and 63 exact docket matches for the optional baseline. Across the whole roster 71 dockets link. Neither threshold nor outcome coding was relaxed. New local vectors SHA-256 `36bda1c8970d618b09afb4d19b5c421a409f6f4f1565ad9cee622a6751624805`.

## Registration 62 · Does advice identify the individual or just the case?

[Ruger et al.](https://wusct.wustl.edu/media/man2.pdf) already compare legal experts and a statistical method. [Katz et al.](https://arxiv.org/pdf/1712.03846) study combining crowd and statistical predictions for this court. We make no priority claim for hybrid forecasts. The contrast here is between the value of forecasting **how many** members reverse and **who** reverses in the same new case. Published aggregate comparisons were known during design. The time split is historical, with no fit or outcome tuning on the 2002 term.

**Unit.** Select three of nine members per eligible case for a hypothetical review of likely reversal votes. One hit is one selected vote for reversal as coded by the project. This is an artificial constant budget. Use fractional inclusion for uniform ties at the boundary. Keep all 68 cases. The seven without complete vote vectors each have nine unknown binary values, irrespective of whether a standard vote occurred. These hypothetical completion bounds stress selection. They cannot recover an actual ballot where no vote existed. Report the 61 complete cases separately. Use equal case weights and leave out one displayed calendar month at a time for sensitivity. Cases and justices do not represent independent draws.

**Controls.** M is the corrected project tree's binary forecast. R is the add-one historical reversal rate for each justice given the lower court direction. Use the [replication file](https://wusct.wustl.edu/media/final.tar.gz), exact unique docket in 2002 final5 and only the direction field. Never admit a replication-only row into the roster. As in forecasting.R, reversal means a conservative vote (1) on a liberal lower court decision or a liberal vote (0) on a conservative one. In training.csv use terms 1994–2001, exact lctdir conser or liberal, own direction 0 or 1. Ignore other entries including liberalxxx. On unmatched or invalid target direction pool both valid historical directions. B averages M and R.

E is the per-member fraction of complete expert ballots voting for reversal. These are derived scores. C averages B and E. Flat substitutes the nine-member case mean of E for every member, preserving C's mean and B's ordering. W exchanges E across adjacent members within each case and M group, sorted by R then alphabetical surname. Leave an odd last member in place. Blend with B as in C. This preserves the case total and the model vote group while testing assignment specificity. It cannot prove exchangeability. No local weight learning and zero labels from the target term.

**Scoring.** For each alternative report C minus reference in expected total hits, fractional positions changed (sum of positive inclusion differences), known hits gained and lost, and reference minus C in observed Brier loss. Compute both full-roster ranges by summing signed differences once per shared unknown, minimizing or maximizing each term over the same binary value for both policies. Divide squared loss by all votes. Split observed loss into error of the case mean and error on deviations from that mean. Assert C and flat have equal means and flat and B have identical selection.

| Prediction | Frozen rule |
|---|---|
| T1 | C improves observed Brier over B, strictly positive gain on the 61 cases and after dropping any one month of them. |
| T2 | C improves observed Brier over flat on complete cases. Strictly positive. |
| T3 | C gains strictly over B in paired total hits on all 68. |
| T4 | C gains strictly over W in paired total hits on all 68. |
| T5 | C does no better than E alone in paired total hits on all 68. |
| T6 | All scores reproduced independently. Every inclusion and both paired intervals for every comparison agree exactly with exhaustive triples and outcome completions. All decomposition identities hold. |

For T3–5 hold only when the entire range supports the prediction, fail when the entire range contradicts it, otherwise unresolved. T1, T2 and T6 fail unless all their conditions hold. For even a narrow recommendation require T1, T2 and T6 plus strictly positive full lower hit bounds over B, M, R, E and W, including every one-month omission. Otherwise stop. With one court, no claims about private knowledge, founders or a general preference for combining forecasts.

Run `.venv/bin/python -m scripts.court_score >runs/third/score.json` after publishing. [Scorer](../scripts/court_score.py) · [Independent probabilities](../scripts/court_reference.py) · [Enumeration](../scripts/court_ties.py)

## 62 · Scoring (written after the run)

**The blend changed the list and gained eight known votes. The registered recommendation fails.** Prior commit `754a060`. 183 slots across the 61 complete cases, 204 across all 68. Five cases used the pooled historical fallback. The score columns use 549 observed votes. Smaller squared errors are better.

| Forecast | Observed Brier | Case mean error | Within-case error | Hit count on complete cases |
|---|---:|---:|---:|---:|
| B automatic average | .226493 | .091069 | .135425 | 145 |
| M corrected binary machine | .327869 | .108075 | .219794 | 134.73 |
| R historical direction | .209469 | .098049 | .111420 | 145 |
| E specialist vote fraction | .255920 | .116643 | .139277 | 146.54 |
| W assignment exchanged | .201768 | .085687 | .116081 | 150 |
| Flat case mean substituted | .200501 | .085687 | .114813 | 145 |
| C full blend | **.195260** | .085687 | .109572 | **153** |

The next table compares C to each reference. Changes are positive selection mass across all 204 slots. Known gains and displacements include fractional selections under uniform ties. The last column gives the smallest lower endpoint after dropping any one of seven argument months.

| Reference | Changes | Known gained | Known lost | Hit range | Brier improvement range | Worst omitted-month hit lower |
|---|---:|---:|---:|---:|---:|---:|
| B | 35 | 23 | 15 | +2 to +14 | +.01383 to +.04562 | −4 |
| M | 104.60 | 77.25 | 58.98 | +6.40 to +30.15 | +.10757 to +.16493 | +.12 |
| R | 37 | 27 | 19 | +2 to +14 | −.00997 to +.02447 | −4 |
| E | 66.90 | 49.79 | 43.33 | +.40 to +12.52 | +.04401 to +.07580 | −2.20 |
| W | 36 | 27 | 24 | 0 to +6 | −.00106 to +.01255 | −1 |
| Flat | 35 | 23 | 15 | +2 to +14 | −.00989 to +.01298 | −4 |

**T1 holds.** Improvement .031234 and minimum .019052 on month deletion. **T2 holds** on the specified observed set by .005241, but the worst deletion gives −.000361 and missing votes can reverse it. **T3 holds** across the roster. **T4 unresolved** because equality remains possible against the exchanged forecast. **T5 fails** in the favorable direction for the blend, with a lower endpoint only .405 votes above the specialist fraction. **T6 holds** across every input vector, exhaustive choice of triples and completion interval. No claim of independent temporal authentication. Re-running a corrected machine actually posted after the term cannot reproduce what a real user saw at forecast time.

### The key confound

A case-wide number can improve squared error without changing a single choice. Substituting a case mean for each named forecast shrinks the nine automatic deviations by half. The observed within-case loss falls from .135425 to .114813 from this operation alone. It would fall by exactly the same amount using **any** common number for that case. The remaining changes are in the case mean (.091069 to .085687) and the additional effect of using the individual answers (.114813 to .109572). Attributing the whole gain to expertise would substantially overstate the evidence.

## Registration 63 · A post-result attribution check

The previous finding motivates an algebra check and two automatic controls. This is **exploratory reuse** of the same outcomes. It cannot confirm a new hypothesis out of sample. Keep the failed recommendation. No search over weights, cases or alternative budget.

Start with B. Define S = (B + mean(B))/2 within each case. S needs no expert and preserves B's mean and its top-three order. For every binary completion the gain of C over B decomposes exactly into B→S (shrinkage), S→Flat (expert case mean) and Flat→C (individual deviations). Compute a separate sharp range for each step. Do not add unrelated interval endpoints. As a second automatic comparator use D = (B + R)/2, which further weights pre-term historical tendencies. It needs no expert and can change order across machine groups. Compare C directly to D. No counterfactual assertions about the effect of eliciting advice.

| Prediction | Rule |
|---|---|
| U1 | The expected algebraic consequences of 62 hold. S exactly reproduces Flat's deviations, B's case means and selections on every case, accounting for 60–70% of observed Brier improvement. |
| U2 | The case-mean step improves Brier over S for the full roster. Strictly positive lower endpoint holds, nonpositive upper fails, else unresolved. |
| U3 | C improves Brier over D across the full roster. Same interval rule as U2. |
| U4 | C improves hit yield over D even after deleting any one calendar month. Hold if all seven omitted-month lower bounds exceed zero. Fail if any upper bound is nonpositive. Otherwise unresolved. |
| U5 | Every pair of Brier and hit intervals equals the result of exhaustive enumeration within each case. Every observed component and total telescopes exactly. |

U1 and U5 require all equalities and stated limits. U1 is a known-answer check. Use the locked vector feeds from 62 and run `.venv/bin/python -m scripts.court_shrink >runs/third/shrink.json` after commit.

## 63 · Scoring (written after the run)

**U1 and U5 hold. U2, U3 and U4 remain unresolved.** Frozen in `29907c6`, [code](../scripts/court_shrink.py). The mechanical step alone recovers **65.99%** of the observed reduction in Brier loss at the specified fixed weights. Neither it nor the case-mean step changes a ranking. This was a post-result check on the original term. The fraction is an arithmetic description of this path through the controls. It is sensitive to the chosen reference and weights.

| Change | Brier reduction, 61 complete cases | Full range under binary completions | Complete hit gain | Full hit range |
|---|---:|---:|---:|---:|
| B → S · shrink toward automatic case average | .020611 | +.012699 to +.033581 | 0 | 0 |
| S → Flat · substitute expert case average | .005381 | −.004854 to +.014929 | 0 | 0 |
| Flat → C · use the individual answers | .005241 | −.009892 to +.012983 | +8 | +2 to +14 |
| B → C · whole change | .031234 | +.013830 to +.045616 | +8 | +2 to +14 |
| D → C · compare with added historical weight | .012178 | −.006583 to +.022543 | +8 | +2 to +14 |

For D → C the minimum lower hit bound after deleting one month was −4. The minimum upper bound was +8. These minima need not occur in the same month. The reference reconstruction, paired scoring and direct enumeration agreed. Separate interval endpoints need not be jointly attainable. The exact sum of the three observed components uses unrounded values. Ranges describe missing-outcome uncertainty only.

## Decision

The specialists' answers gave the combined policy a better top three than the fixed automatic reference on the complete-case total. This advantage survives the specified full-roster completion sensitivity, conditional on eligibility. The predeclared assignment control and stability requirements remain unmet. **Keep the failed gate.** One historical court and corrected machine forecasts cannot establish a live operational benefit. We learned how to distinguish three reasons a blend can appear effective.

1. The initial scores were too extreme. Check an equally shrunk automatic baseline with the same ranking.
2. The group average became more accurate. Compare it with giving every person the same group-level advice.
3. Different individuals were selected. Count the new hits and subtract the positives lost, then compare against assignment to a different similar individual.

For a firm, passing on some cards can itself change which accounts move. The [founder diagnostic](../docs/automatic-pilot.md#separating-the-sources-of-a-gain) adds that fourth step. A separate [randomized identity design](../docs/identity-study.md) tests a narrower information contrast. Neither has real participant results.

### Reproduction

Use a clean ignored directory under research/ and the existing CPU environment. The intake reruns the corrected reader on the current public pages if the files are absent. The scorer stops if the canonical vector or replication archive digest changes. Preserve the original local inputs and investigate any drift. No ballots are published. An installation returning different pages may be unable to reproduce the historical snapshot.

```sh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
umask 077
mkdir -p runs/third
.venv/bin/python -m scripts.court_intake
.venv/bin/python -m scripts.court_score
.venv/bin/python -m scripts.court_shrink
```
