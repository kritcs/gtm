# Codex brief: blind re-implementation of the Bank pseudo-label result

Boss: Claude. You implement and run; you don't commit. Read `AGENTS.md` first.

## Purpose

An earlier experiment found that turning an expert's beliefs into pseudo-labels badly hurts ranking when the expert
is wrong, while injecting the same beliefs as a Bayesian prior with learned trust does not. Before that result goes
into a paper, it must be reproduced by **independent code written from this description alone.**

**Do not open, import or grep these files:** `fprior/inject.py`, `scripts/round5_tierC1.py`, `scripts/round5_tierC1x.py`,
`scripts/score_round5_tierC1.py`, any `results/round5_tierC1*` file, `docs/injection-theory.md`,
`docs/brief-codex-tierC*.md`. You may use `fprior/real_bank.py` only to locate and load the raw Bank CSV. Write
everything else yourself with numpy, scipy and pandas. Another agent is working in this folder at the same time, so
touch only the files listed below.

## The setup (implement exactly)

- **Data:** the UCI Bank Marketing "additional" CSV (bank-additional-full, `;`-separated), in source row order (the
  rows are date-ordered). The outcome is y = 1 when `y == "yes"`. The first floor(N/2) rows are the *train half*; the
  rest are the *test half*.
- **Hidden attribute:** `job`. Nulls count as their own category.
- **Features H** (computed for test-half rows):
  - Categoricals `marital`, `education`, `default`, `housing`, `loan`, `contact`, `poutcome`: one indicator per level
    among the 20 most frequent train-half levels (ties broken by level name), plus an "other" indicator.
  - Numerics `age`, `campaign`, `pdays`, `previous`, `emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`,
    `nr.employed`.
  - Never use `job`, `duration`, `month`, `day_of_week` or `y`.
  - **Standardise every column with the train half's mean and population variance; if that variance is 0, divide by 1
    instead.** (This replicates the original pipeline on purpose, including its behaviour on columns that are constant
    in the train half.)
  - Then run a second time with "pool" standardisation: test-half mean and SD, zero-SD columns dropped, values clipped
    to ±10.
- **Expert beliefs about `job`.**
  - True segment logits: logit((positives + 1) / (count + 2)) per job level on the train half.
  - An expert with reliability ρ states s = ρ·z + √(1−ρ²)·ξ, where:
    - z is the standardised true logit vector over levels;
    - ξ is a standard normal vector over levels, made mean-zero and orthogonal to z, then scaled to unit SD;
    - s is then re-standardised.
  - The stated per-level logit is sd_true · s, where sd_true is the test-half-frequency-weighted SD of the true logits.
  - Each test entity gets its level's stated logit, centred to mean 0 over the test half: that is l.
  - Experts: **E1** ρ = 0.9; **E4** ρ = −0.5.
- **Model:** Bayesian logistic regression, logit = b0 + Hβ (+ extra terms below).
  - Priors: b0 ~ N(logit(train-half base rate), 1.5²); β_j ~ N(0, 1/d) independently, where d = number of columns.
  - Fit the MAP with Newton's method and use the Laplace approximation for the posterior covariance.
  - **L:** labels only.
  - **BO:** add the column l with coefficient t ~ N(0.5, 0.5²).
  - **PL:** labels only, plus a soft-label cross-entropy term on every test-half entity that is not labelled. The target
    is expit(l) and the weight is 1 per entity.
  - **PL-cal:** the same, with target expit(logit(train base rate) + l).
- **Ranking:** score the unlabelled test-half entities two ways:
  - (a) by the predictive probability, using the probit approximation p = σ(m / √(1 + π v / 8)), where m and v are the
    posterior mean and variance of the logit;
  - (b) by m alone.
  Break ties with a fixed random order.
- **Metric:** lift@100 = (positive rate in the top 100) / (positive rate among all unlabelled test entities). Also
  report AUROC.
- **Design:** n ∈ {0, 20, 100, 500} labels drawn uniformly at random from the test half. Use 10 label draws × 3 expert
  draws, with seeds of your choice (record them). Report method − L, paired within draw, as mean ± SE over label draws
  (average the expert draws within each label draw first).

## Deliverables

- `scripts/replicate_pl_bank.py`.
- `results/replicate_pl_bank.md`:
  - a table for each (standardisation × ranking) combination: rows L (raw lift), BO − L, PL − L, PL-cal − L, for E1 and
    E4, with n as columns;
  - runtime and peak memory.
  **Numbers only; Claude compares them with the original.**
- `tests/test_replicate_pl_bank.py`: the Newton MAP matches `scipy.optimize` on a tiny problem, and the expert's
  correlation with the truth is ρ.
- Don't edit `docs/status.md`. Claude will log your work.

## Limits

`export OMP_NUM_THREADS=2`. Peak RAM under ~4 GB. No Colab, no commits. If anything above is ambiguous, choose the
most literal reading, list it under "Interpretations" at the top of the md, and carry on.
