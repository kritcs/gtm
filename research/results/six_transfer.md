# When do twenty target labels change a decision?

[Survey, clock and prior studies](six_purchase.md) · [terms](https://www.newyorkfed.org/privacy/termsofuse)

> Source: Survey of Consumer Expectations, © 2013-26 Federal Reserve Bank of New York (FRBNY). The SCE data are available without charge at [www.newyorkfed.org](https://www.newyorkfed.org/microeconomics/sce) and may be used subject to license terms posted there. FRBNY disclaims any responsibility or legal liability for this analysis and interpretation of Survey of Consumer Expectations data.

## Registration 54 · Zero target training labels, then local evidence

**Why.** A calibrated score may improve probability forecasts without moving the right names across a decision threshold. Within any fixed roster, a strictly increasing recalibration preserves the list exactly. For two proposed lists that exchange m names out of k, no outcome completion can change yield by more than m/k. Both implications are elementary. [Sun and Morwitz §4.5](https://english.ckgsb.edu.cn/wp-content/uploads/2017/12/intention.pdf) already discuss transfer between related products. [Juster, Tables 6–7](https://www.nber.org/system/files/chapters/c1535/c1535.pdf#page=15) distinguishes specific purchases and pooled outcomes. The research question here is whether a transferred forecast can select people under a fixed quota, and whether fitting trust improves it.

**Scope.** Development data from 51 again, through December 2023. No 2024 scores. This is a new simulation of a restricted information set on known categories. We have already seen other outcomes from these categories in 51–53, so the exercise is not a blind test of genuinely new products. The models get no supervised target-category labels unless explicitly allotted. A person's own recent purchase flag is still used for eligibility and current probabilities are observable. Access to the forecasts may be costly. There is no independent expert or transaction ground truth.

### Roles and clocks

Hash decimal respondent ID with SHA-256 modulo four. Residues 0 and 1 are sources, 2 support and 3 test, fixed across all folds, years and budgets. Use the first observed spending row in the pinned intake only, panel month 2–8 as before. Each of six stable categories is target in turn. No housing forecasts. For source rows remove the target checklist and probability fields before validation at both dates. Require all five remaining forecasts, an answered visible checklist without a none conflict and no recent purchase for the source category. The four other probabilities are context. The remaining checklist includes other, none and housing. A target-only selection thus becomes unobserved and a hidden target plus none looks like none. This may distort the source population. Field masking prevents direct use of a target column, not statistical dependence through other answers. Verify invariance after replacing the hidden fields with missing and deleting all other roles.

For support and test use the original checklist validation and require the six stable forecasts, plus recent nonpurchase for the target. Keep nonresponders on the test list. All targets have a distinct source training set of five categories. Expand training only on follow-ups strictly before the test wave. Evaluate April 2019 to August 2023 inclusive with valid outcomes on the next calendar wave only. The latest matured support cohort originates eight months before test and ends four months before test. Assume knowledge of report **availability** for free, query 0, 5, 10 or 20 labels from that cohort without replacement. No search for positives or older cohorts. Reset at each origin. For adaptation keep calendar waves with at least 20 eligible observed support people in every fold. Zero-label results retain all dates. Stop or abstain on fewer than three supported waves, empty decision sets, one-class source training, fewer than 100 training rows, roster errors or optimizer failures. A single outcome class in local support is allowed.

### Fixed learners

Use source category-balanced logistic ridge (unit slope penalty on summed loss with total observation weight equal to training rows, unpenalized intercept, source-weighted standardization). No category code or person ID enters the fit. B sees the four sorted other fractions, mean, spread, fraction zero and fraction rounded to tens of percentage points. F adds own probability, logit clipped to [.01,.99], endpoint flags and own minus other mean. Only sees the four own transforms alone. Average probabilities over the five ways of selecting four of the target's other five answers. Clip learned scores to [.01,.99] for every arm. Keep raw probabilities as reported. For a negative control, exchange own answers within support and separately within test using 51's fixed calipers and B with the other-five mean. The source fit stays unchanged. This is a deliberately damaged assignment, not a naturally mistaken founder.

At zero labels compare F with B, Only, Raw and Exchange. As a second decision test, apply 52's Simple conservative update to B using F, with common return rate equal to the unweighted mean of the five source categories' observed fractions among all matured eligible source rows. Also compare this with the exchange-based update. This source return estimate inherits the masked-checklist limitation.

Let b be B log odds and d be the log odds difference F−B. Predict using logistic(a+s b+w d), refitting from scratch to queried outcomes with unit ridge towards (0,1,1) on summed negative log likelihood. Compare free w to fixed one, fixed zero, static F, Raw and a common intercept and slope on b+d with a single slope penalty. Fixed zero centers only the free coefficients at (0,1). Recompute for exchange inputs on both support and test using the same rule. The raw comparator still has the correctly assigned original answer. For positive s ranking depends only on w/s. Refitting s with w fixed to one already spans every positive relative weight. A difference cannot by itself establish identification of trust. Report negative slopes and mean w, including mixed or one-class label draws.

### What to query

100 nested orderings per cell and signal. Uniform orders observations by SHA-256 of `draw:{seed}:{userid}`. For three alternative designs explore uniformly at probability 1/4 per step, otherwise maximize the chosen score. Hash `explore:{seed}:{step}`, compare first byte with 64. Ties by `tie:{seed}:{userid}` then integer ID. Seeds and steps count from one. The conditional draw probability is .25/N plus .75 for the greedy name. These are conditional draw probabilities, not inclusion weights. The unweighted conditional likelihood can still be misspecified. All query orders are frozen without reading answers.

1. High chooses largest F. Gap chooses largest absolute d.
2. Information targets uncertainty in w. For x=(1,b,d), v=F(1−F), start with A=I. Maximize v(e₃ᵀA⁻¹x)²/(1+v xᵀA⁻¹x), then add vxxᵀ to A for each queried example. By rank-one inversion this is the local reduction of the inverse-curvature entry for w. It does not guarantee lower test loss or guard against confident errors.

### Evaluation and decisions

Same top-decile quota, tie order, combined missingness bounds, equal weighting of dates and categories, and circular three-wave diagnostics as 51. Within each budget average the signed selection change over seeds **before** taking unknown signs. The same missing report cannot take a different value for every seed. Also save mean actual turnover per seed and the looser separate bounds. Give equal weight to each positive budget for the adaptation summaries. Averaging separate budget bounds is conservative. No claim of 100 independent replications. For each contrast a joint win requires positive fifth percentiles for observed Brier improvement and the lower endpoint of per-slot gains. Use uniform draws on correctly assigned answers as the primary adaptation test.

| Prediction | Hold rule, otherwise fail except where expressly unresolved |
|---|---|
| T1 Transferable specificity | Zero F improves observed Brier over B, Exchange and Raw, each fifth percentile positive. Report Only separately. |
| T2 Informed reference | Zero F vs Raw lower endpoint ≤0. Absence of certification does not show equivalence. |
| T3 Selective zero-label transfer | Simple vs B mean lower endpoint strictly positive with at least 5% changed and same sign fifth percentile. Nonpositive upper or below-minimum turnover fails. Otherwise unresolved. |
| T4 Free trust cannot clear all controls | With positive budgets it misses a joint win against at least one of fixed one, fixed zero, recalibration, static F and Raw. Report every comparison. |
| T5 Misassignment can be discounted but protection is partial | With exchanged answers under uniform draws, free w improves mean observed Brier over static Exchange and mean w falls below 1, while it misses a joint win over the off model. |
| T6 Local curvature does not guarantee better decisions | With correct answers, information sampling misses a joint win against at least one of uniform, Gap and High for free w. |
| T7 Checks | Exact source roster equality under poisoning and separate SciPy score-equation solver within 1e−6 of fitted free coefficients, first uniform seed at 20 labels for both signals and every supported cell. Fail and stop on disagreement. Arithmetic helpers checked by exhaustive synthetic completions. |

The other combinations and per-budget estimates are prespecified diagnostics. Do not rescue any failed prediction using a different budget. Run under two threads after committing.

```sh
.venv/bin/python -m scripts.six_transfer
```

## 54 · Scoring (written after the run)

Registration `5fde944`. The zero-label analysis is unchanged by the implementation issue below. Across 14 dates and 84 cells there are 6,691 eligible test pairs, 5,528 with observed outcomes, 647 known positives and 635 slots. All dates support every budget, with 44 to 109 usable people per support set. Source fits have 1,149 to 3,472 distinct earlier people, sometimes represented in multiple non-target categories.

| Action vs reference | Observed Brier gain | Known per 100 slots | Missing-report range per 100 | Changed |
|---|---:|---:|---:|---:|
| F vs B | .006821 | +11.35 | −4.55 to +24.67 | 73.95% |
| F vs Exchange | .011526 | +10.91 | −1.53 to +25.69 | 79.91% |
| F vs Raw | .021992 | −.66 | −3.28 to +1.85 | 12.04% |
| F vs Only | −.000003 | −.92 | −3.34 to +1.29 | 10.87% |
| Raw vs B | −.015171 | +12.02 | −3.97 to +25.52 | 74.64% |
| Simple vs B | — | +4.83 | +1.57 to +8.41 | 17.29% |
| Simple vs Exchange revision | — | +4.29 | −.90 to +10.21 | 27.71% |

**T1–3 hold in development.** The first three Brier gain fifth percentiles are .00538, .01036 and .01944. Simple's lower endpoint fifth percentile is +.50 per 100. The focal-only model is practically tied on observed Brier. We cannot attribute better selection to combining several questions, to a model over Raw, or to the matched person comparison at zero labels. **T7 holds.** Replacing the hidden fields and removing all nonsource records left every donor roster intact. Maximum discrepancy across 168 independent three-parameter solves was 2.90 × 10⁻¹¹. Runtime 23.07 s, about 281 MB peak.

**Implementation discrepancy after scoring.** The original code capped transferred probabilities but passed uncapped local logistic outputs to scoring. The written protocol calls for caps on all learned arms. Reconstructing tied F probabilities from a baseline and a difference can also disturb exact tie priorities through floating point rounding. A synthetic equal-score example changed the winner. The original positive-label results are retained and superseded for decision purposes. With equal weights for the three positive budgets, initial free vs static observed Brier gains were −.008804 for correct forecasts and −.005194 for exchanged ones. Under correct assignment the respective gains over fixed one, fixed zero, common recalibration and Raw were −.001288, +.003737, −.002704 and +.013188. Information sampling vs uniform, Gap and High gave −.000575, −.001058 and −.001953. Free w fell from .889 at five labels to .634 at twenty with exchanged inputs. T4 and T6 would hold and T5 would fail. All original outputs remain reproducible using the 54 command.

## Amendment 54a · Before correcting the run

Apply the original T1–7 gates and all dates, roles, seeds and query designs unchanged. Clip all local probabilities to [.01,.99] before scoring. Evaluate the local linear predictor as a+w logit(F)+(s−w)b to preserve tied inputs when slopes coincide. Use the stored probability directly in High and local curvature. Keep Raw unchanged. Limit the target roster constructor to roles 2 and 3, treat any convergence warning as an error, and save counts and sums of w for single-class and mixed support. Known support availability may itself be informative and is assumed to cost nothing. These are simulated queries against a historical archive.

A1 expect identical zero-label cells, A2 unchanged decisions on T4–6 and A3 free adaptation still loses to static on observed Brier for both signals. Each holds only as stated. A1 failure stops the corrected interpretation. No new method or revised hypothesis selection.

```sh
.venv/bin/python -m scripts.six_transfer_amend
```

## 54a · Scoring (written after the corrected run)

Commit `f57008b`. **A1–3 hold.** Every zero-label cell is identical. T1–3 and T7 still hold, T4 and T6 hold, T5 fails. The correction did not resolve the poor performance of the local refit. The run took 23.68 s and peaked at approximately 291 MB. No convergence stop.

| Uniform labels | No purchases | Correct mean w | Exchanged mean w | Free vs static observed Brier gain, correct | Same gain, exchanged |
|---:|---:|---:|---:|---:|---:|
| 5 | 53.63% | .995 | .889 | −.011768 | −.009803 |
| 10 | 29.94% | .983 | .782 | −.008693 | −.004987 |
| 20 | 10.17% | .963 | .634 | −.005949 | −.000788 |

Each budget uses 8,400 correlated support draws with the same uniform labels in both assignments. Exactly one all-positive five-draw and none at larger budgets. At 5, 10 and 20 labels, exchanged mean w among all-negative supports was .968, .954 and .942, and among mixed supports .797, .709 and .599. Correct mean w was .983, .975 and .967 among all-negative supports, 1.009, .987 and .963 among mixed. The free baseline slope was negative on at most .18% of draws in either assignment at any budget. Negative weights on d occurred on .63%, 1.12% and 1.89% for correct and 1.36%, 3.95% and 8.80% for exchanged. A falling coefficient is insufficient evidence of a useful update.

| Free vs comparator, equal positive budgets | Correct Brier gain | Correct hits range per 100 | Exchanged Brier gain | Exchanged hits range per 100 |
|---|---:|---:|---:|---:|
| Fixed w=1 | −.001289 | −1.63 to +.75 | +.002075 | −1.48 to +2.84 |
| Fixed w=0 | +.003737 | −3.82 to +23.90 | −.004178 | −12.73 to +10.46 |
| Common recalibration | −.002709 | −2.18 to +2.19 | +.000290 | −2.18 to +3.86 |
| Static transferred forecast | −.008803 | −2.22 to +2.16 | −.005193 | −2.13 to +3.88 |
| Correctly assigned Raw | +.013188 | −3.58 to +2.10 | +.005273 | −25.95 to +2.11 |

Information sampling vs uniform, Gap and High has correct observed Brier gains of −.000574, −.001057 and −.001952. Its lower endpoints per 100 are −3.29, −1.74 and −2.33. Under exchange the gains are +.002437, −.000847 and −.001038 with lower endpoints −4.32, −2.94 and −4.40. The design is determined before answers and does not adapt to their values. The shared exploration schedule and repeated people matter for uncertainty. No active sampling claim.

## Registration 55 · Freeze both predictors and learn which to use

**Follow-up driven by 54.** Use the very same 14 dates, six categories, eligibility, source masks, responder support, four-way role split, 100 nested draws and corrected F and B models. No access to later outcomes. Change the learning task. Each support sample now supplies one scalar weight for two frozen probability forecasts. Give equal weight to two paired conditions, correctly assigned inputs and deliberately exchanged inputs. The algorithm never sees the condition label. A 50/50 stress test says nothing about the prevalence of unreliable advisers.

**Two models.** A prior of one half on F and one half on B gives weight w = sigmoid(log L(F)−log L(B)), then predict B+w(F−B). Primary likelihood is a product of independent Bernoulli probabilities for the observed support labels. The alternative conditions on the number m of positive labels. For each model with logits z, subtract the log of the sum of exp(sum of logits) over every m-subset from the sum of logits at the observed positives. The code uses a log-space recurrence. Any common shift in log odds cancels. All-positive or all-negative support returns w=.5. This removes an intercept from the evidence calculation only. Both models can be misspecified and dependent survey responses can undermine the likelihood interpretation.

**Sampling.** Primary sampling prioritizes the Bernoulli Jensen–Shannon divergence H((F+B)/2)−(H(F)+H(B))/2, with H binary entropy in nats. This is the expected one-observation information about an equally likely model index under the two-model assumption. The score remains fixed. Use the same 25% exploration, hash order, Gap, High and uniform controls as 54. Freeze an entire order before looking at any labels, including for count-conditioned likelihood. Fit every model at 5, 10 and 20 labels. Compare the same queried labels to the corrected free logistic fit.

**What the controls distinguish.** Let M=mean((Y−B)(F−B)) and D=mean((F−B)²) on observed test outcomes in one condition. Squared loss of the mixture is R(B)−2wM+w²D. Average M and D equally over conditions, categories and dates. The best single hindsight weight is their ratio clipped to [0,1], or zero if D=0. This benchmark has privileged test labels and is never deployed. Re-optimize it within every resampled block sequence. Also compare swapping the two fitted weights across paired conditions and sharing their mean in both. These controls preserve the task-specific average weight. A win over the shared mean requires useful assignment despite additional variation. Neither paired control can be run in a single real-world deployment.

**Scoring.** Primary method is unconditioned likelihood and divergence sampling. Use the 54 rules for pairing and weighting, with equal weight to both conditions. Report each condition, average each positive budget separately then equally, and bound the changes in the selected list relative to the fixed half blend. Averaging separately attained bounds across conditions and budgets is conservative because the underlying reports coincide. The block fifth percentiles are stability summaries on reused development data. Keep every combination in the private audit.

| Prediction | Hold rule |
|---|---|
| J1 Local evidence improves over all fixed weights | Mean observed Brier gain vs hindsight optimum and block fifth percentile both positive. |
| J2 Assignment matters | Same two criteria vs each of swapping fitted weights and sharing their mean. |
| J3 Ranking remains uncertain | Mean lower endpoint vs half blend nonpositive. |
| J4 Divergence sampling beats uniform at the same uniform prior | Positive mean and fifth percentile Brier gains. Also report Gap and High. |
| J5 Conditioning protects against shifts | Count-conditioned vs primary Brier gain strictly positive in the mean. |
| J6 One weight beats free refitting | Positive mean and fifth percentile observed Brier gains over free on the same support. |
| J7 Arithmetic | Max error of direct Brier vs the quadratic identity ≤1e−10 in all cells. Stop on failure. |

All other cases fail their respective prediction. Do not claim robust improvement in decisions without a positive lower endpoint in each condition and persistence in the reserved time check. Record any harm to either condition relative to always using B or F.

**Precedents.** [Hoeting et al., equations 1–3](https://www.stat.colostate.edu/~jah/papers/statsci.pdf#page=2) give Bayesian model averaging. [Reid and Tibshirani, equation 1.2](https://arxiv.org/pdf/1405.3344#page=2) derive conditional logistic likelihood. [Houlsby et al., equation 2](https://arxiv.org/pdf/1112.5745#page=3) give information-based acquisition. [EXNEX, abstract](https://doi.org/10.1002/pst.1730) mixes exchangeable and nonexchangeable components. Here even B borrows source data. The ingredients have clear predecessors. The test targets reliance with limited labels.

```sh
.venv/bin/python -m scripts.six_mix
```

## 55 · Scoring (written after the run)

Registered in `a525075`. **J1 fails.** The primary mixture gets observed Brier .1027108. A constant hindsight weight of .56419 gives .1026283. The measured gain is −.0000825, block fifth percentile −.0005500. Even an equal blend improves by .0000485 over the proposed adaptation. The improvement over always using F is .0014824, but the damage tests matter.

| Stress condition | Mean w | Observed Brier | Gain over always B | Gain over always F | Gain over 50/50 |
|---|---:|---:|---:|---:|---:|
| Correct assignment | .61574 | .099824 | +.005427 | −.001394 | −.000033 |
| Exchanged assignment | .37119 | .105598 | −.000347 | +.004359 | −.000065 |

**J2 holds.** Correctly assigning weights instead of exchanging them gains .0017466, or .0004810 against sharing the mean. Fifth percentiles are .0014337 and .0003685. These are algebraically linked controls, not independent confirmations. The assignment comparison is informative even though it fails to show a reason to deploy. **J3 holds under its conservative rule.** Relative to the equal blend, known net is −.73 per 100, and the averaged bounds are [−3.02,+2.51]. Separate conditions have [−3.05,+.79] and [−3.00,+4.23]. Averaging bounds may obscure cancellations across conditions, so these do not identify the exact pooled range. Floating point evaluation of the mixture may also break near ties. We infer no ranking benefit.

| Support design | Product likelihood Brier | Count-conditioned Brier |
|---|---:|---:|
| Divergence | .102711 | .102556 |
| Uniform | .102588 | .102564 |
| Gap | .102759 | .102537 |
| High | .102682 | .102539 |

**J4 fails.** Primary minus uniform in gains is −.0001228. Gains vs Gap and High are +.0000485 and −.0000284. **J5 holds by the mean rule.** Conditioning gains .0001547 over the primary. No variant clears the hindsight control on the block diagnostic. **J6 holds.** Primary gains .005802 over refitting, fifth percentile .004776. Gains at 5, 10 and 20 labels are .008986, .005333 and .003087, while gains over a half blend are +.000022, −.000114 and −.000053. No case for calling this a useful improvement over a cheap baseline. **J7 holds.** Maximum absolute quadratic discrepancy 1.11 × 10⁻¹⁶. Runtime 15.29 s, peak 272 MB.

## Registration 55b · Why did a discriminating weight lose?

One final development diagnostic. No grid or choice of a best weight. Repeat only 55's fixed primary design. For a single date, category, condition and budget, let u=w−.5. Set H to observed Brier of B minus F and D to the observed mean of (F−B)². Let μ and v be the mean and population variance of u across the 100 support draws. By expanding the square, the observed gain over a fixed half blend is exactly

    μ H − D μ² − D v.

The first term measures whether average moves point toward the better endpoint. The second charges for the size of that average move. The third isolates the cost of variation across support draws. The mean-weight risk is a diagnostic relying on many support draws, not a predictor available from one small sample. This is a retrospective identity, independent of the likelihood assumptions.

Fix a single practical rule in advance. Take **half the step** toward the fitted mixture, using .5+.5u. This halves the directional term and quarters both costs. No other multiplier will be tried. Evaluate Brier exactly. For this new rule only, round decision probabilities to twelve decimals before hash ties and compute an additional sharp pooled yield range by combining signed inclusion weights across both conditions, all positive budgets and all draws for each binary outcome before taking signs. Keep condition-specific bounds separate. Earlier results stand.

| Prediction | Hold criterion, otherwise fail |
|---|---|
| H1 Useful direction, expensive moves | Aggregate directional term strictly between zero and aggregate total cost. |
| H2 Support-draw variation erases the gain | Mean-weight gain positive and full gain nonpositive. |
| H3 Half step improves over constant half | Mean Brier gain positive with positive block fifth percentile. Record hindsight and both conditions separately. |
| H4 No certified shortlist benefit | Pooled sharp lower endpoint vs constant half at most zero. |
| H5 Replay | Independently recompute 55 primary weights from realized label probability ratios. Mean weights, losses and identities agree to 1e−10 in every cell. Stop on discrepancies. |

```sh
.venv/bin/python -m scripts.six_half
```

## 55b · Scoring (written after the run)

Commit `8b4c941`. **H1 holds.** The average directional benefit is .00071179. The cost of the mean move is .00072228, and the cost of varying the move across support samples is .00003804. The net gain is −.00004853. **H2 fails.** Even replacing the fitted weight with its mean across 100 draws would lose .00001050. Simply stabilizing the weight does not resolve overreaction here.

**H3 fails.** The fixed half step gains .00016581 on average over the half blend. The least favorable wave deletion remains positive at .00012469, but the block fifth percentile is −.00004072. Against the best hindsight constant the gain is .00013186 with fifth percentile −.00013275. With correct inputs the half step beats the equal blend by .00019625 but still loses .00116490 to always using F. With exchanged inputs it gains .00013538 over the equal blend but loses .00014663 to always using B.

**H4 holds.** The sharp pooled range per 100 slots is [−1.25,+.48], with a −.66 known contribution. Correct-input averaged bounds [−1.38,−.13] lie entirely below zero, even though observed Brier improves. Exchanged-input bounds are [−1.12,+1.10]. **H5 holds.** Replay error at most 3.34 × 10⁻¹⁶. 7.76 s and approximately 270 MB. No more development variants.
