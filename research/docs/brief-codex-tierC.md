# Codex brief: round 5 Tier C1 (real outcomes, simulated experts, aggregated features)

Boss: Claude. You implement and run; you don't commit. Spec: `results/round5_preregistration.md` (Tier C in "Design";
Amendments 2–4) and `docs/evaluation-protocol.md` (controls, hidden-attribute rule). **Do not change any rule. If one is
ambiguous or impossible, stop and write the question at the top of `results/round5_tierC1.md`.**

## What this tests

The Mechanism claim on real outcomes: how each injection method (from `fprior/inject.py`, unchanged) uses a simulated
expert whose beliefs come from *past* outcomes, on entities whose outcomes are *current*. It does not test whether real
experts exist (that is the Existence claim, not this tier).

## Datasets (development panel only; never load rel-amazon or rel-f1, they are the lockbox)

| key | task | entity | notes |
|---|---|---|---|
| trial | rel-trial/study-outcome | study | data is on disk |
| hm | rel-hm/user-churn | customer | subsample 20,000 test customers per label draw |
| stack | rel-stack/user-engagement | user | subsample 20,000 per draw if larger |
| bank, hill | UCI Bank, Hillstrom | client | loaders in `fprior/real_bank.py`; outcomes as there |

Fetch the missing RelBench task tables through the `relbench` package into `data/` (gitignored).

## Construction per dataset

1. **Entity attributes:** use only columns of the entity table itself (no future rows), plus the RelBench-style aggregates
   below. List them in the md.
2. **Hidden attribute (E1), mechanical rule:** among entity-level categorical attributes with 3–20 categories (missing
   values count as a category), take the one with the largest Cramér's V against the outcome on the **train** split.
   Remove it, and any column that determines it, from H. Record the choice and the V values of all candidates.
   **Public expert dimension (E2):** the attribute with the next-largest V that stays in H. If no qualifying attribute
   exists, the dataset skips the corresponding experts; record why.
3. **H (public features):** one-hot of the remaining categoricals (top 20 levels plus an "other" level); standardised
   numerics; and per-entity aggregates computed from related-table rows with timestamp ≤ the task row's timestamp
   (count, recency in days, and mean of up to 5 numeric columns). Standardise. Cap d at 64 by dropping the lowest-variance
   columns. The prior variance per coefficient is 1/d; the intercept prior is N(logit(train base rate), 1.5²).
4. **Expert beliefs:** the true segment logits are the train-split outcome rates per category, smoothed
   (Beta(1,1) on counts), on the logit scale. Corrupt them to reliability ρ exactly as `fprior/sim_tierB.stated` does,
   using those empirical logits as "true". Experts:
   - E1: hidden attribute, ρ = 0.9.
   - E2: public dimension, ρ = 0.9.
   - E4: hidden, ρ = −0.5.
   - E5: hidden with ρ = 0.9, plus public with ρ = −0.5.
   - E0: hidden, ρ = 0.
   - E1sh: E1's category values permuted across categories (placebo).
5. **Labels:** draw n ∈ {0, 5, 20, 100, 500} entities uniformly from the **test** split (a few current customers);
   evaluate on the remaining test entities. 10 label draws × 3 expert draws per (dataset, expert, n).
6. **Methods:** every method in `fprior.inject.method_specs` (L, FT, BO, BO-D, BO-H, BO-MIX, BO-R, FX, LF, GE, PL),
   ranked by predictive probability, plus these controls:
   - **HIST:** labels-only with an extra H column holding the train-split smoothed rate of the expert's dimension. Only
     for public dimensions; for E1 this column would leak the hidden attribute and is excluded by design (say so).
   - **POP-SEG:** rank by the train-split segment rate of the *public* dimension (label-free).
   - **RARE:** rank the rarest category of the hidden attribute first (label-free; the Bank lesson).
7. **Metrics:** lift@100 (for hm and stack, lift@1% of the evaluated entities) and AUROC on realised test outcomes.

## Deliverables

- `scripts/round5_tierC1.py` (CLI `--dataset {trial,hm,stack,bank,hill} --out results/round5_tierC1_<key>`). It writes JSON
  rows (dataset, expert, n, label_draw, expert_draw, method, lift, auroc, n_eval, n_pos_labelled).
- `results/round5_tierC1.md`: per dataset, the attribute choices, base rates and sizes, and tables of method − L (paired
  mean ± SE over draws). **Numbers only; Claude scores.**
- `tests/test_tierC1.py`: point-in-time aggregates (no row after the cutoff is used), and that the hidden attribute is
  absent from H.
- A work-log line in `docs/status.md`.

## Limits

`OMP_NUM_THREADS=2`, peak RAM under ~8 GB, subsample as stated. No Colab. No edits to `fprior/inject.py` or any other
shared module (if one is needed, stop and ask). No commits. Report runtimes and peak memory.
