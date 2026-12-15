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
