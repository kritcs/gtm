# Codex brief: Tier C1x (red-team rerun of Tier C1)

Boss: Claude. You implement and run; you don't commit. **Spec: `results/round5_preregistration.md` → "Amendment 7".
Do not change any rule there. If one is ambiguous or impossible, stop and write the question at the top of
`results/round5_tierC1x.md`.** Read `AGENTS.md` first.

## What and why

Tier C1 (your earlier work, `scripts/round5_tierC1.py`) is being red-teamed. Three problems were found: predictive-p
ranking rewards uncertainty; Bank's train-standardised features reach 999 SDs in the test half; and the pseudo-label
baseline may be a strawman. Also the labels-only baseline never uses the training split's outcomes. Amendment 7 fixes
the design. You build and run it.

## Deliverables

1. `scripts/round5_tierC1x.py`, a new script that imports from `scripts/round5_tierC1.py`. CLI
   `--dataset {trial,bank,hill,hm} --out results/round5_tierC1x_<key>`. You may refactor `round5_tierC1.py` (for
   example so `public_features` can also return the training matrix), but its default outputs must stay identical. Add
   a test showing one Tier C1 draw reproduces bit-for-bit.
2. JSON rows like Tier C1's, plus fields `rank` ("p" or "mean") and `features` ("pool" or "train").
3. Methods, all with the same pools, label sets, tie orders and expert draws as Tier C1 (same seeds):
   - pool features: L, FT, BO, BO-MIX, PL, PL-cal, PL-cal-10, PL-cal-100, PL-cal-1000, PAST-LR, PAST-GBM, PAST+L,
     PAST+BO, PAST+BO-MIX, plus the controls RARE and POP-SEG;
   - train features (registered): L, BO, PL.
   Experts E1, E1sh, E0, E4, E2. Each Bayesian method is scored under both rankings. PAST-GBM, RARE and POP-SEG have one
   score each (store it with rank = "p").
4. Implementation notes:
   - **Posterior-mean ranking for a mixture:** Σ_k w_k · mean_logit_k, with the evidence weights `fit_mixture` returns.
   - **PL-cal:** the same as PL, but with targets expit(intercept_prior_mean + l). **PL-cal-λ:** also sets the per-entity
     pseudo-label weight to λ / N, where N is the number of entities in the draw's pool. If you need `fprior/inject.py`
     to expose a hook, don't edit it. Build the `Model` objects yourself in the script (the `Model` dataclass takes
     `pl=(targets, weight)`, and the weight may be a scalar; check whether an array works and say so).
   - **Pool standardisation:** per label draw, use the evaluation pool's column mean and SD (all pool entities, no
     labels). Drop zero-SD columns. Clip to ±10. Keep the cap of 64 columns, and keep the same columns as Tier C1 where
     possible. Report which columns were dropped or clipped, and by how much, per dataset.
   - **PAST-LR:** the L model (prior N(0, 1/d) on slopes, intercept N(logit(train base rate), 1.5²)) fit by MAP plus
     Laplace on the full training split's H. Use train standardisation, clipped to ±10, for both its training and its
     test features. Subsample H&M to 200,000 training rows (seeded) and report it. **PAST-GBM:** sklearn
     `HistGradientBoostingClassifier(max_iter=200, early_stopping=True, validation_fraction=0.1, random_state=0)` on
     the same training features, scored by predicted probability.
   - **PAST+X:** method X with PAST-LR's posterior-mean logit as a fixed `offset` and the intercept prior N(0, 1.5²). It
     uses the pool-standardised H for the residual.
5. `results/round5_tierC1x.md`. **Numbers only; Claude scores.** Per dataset:
   - the standardisation and clipping report;
   - tables of method − L (paired mean ± SE, as in Tier C1) for each expert, under both rankings;
   - a table of each PAST method's raw lift and AUROC;
   - a max-|h| table per column for train versus pool standardisation.
6. `tests/test_tierC1x.py`: the bit-for-bit reproduction test; pool standardisation uses no labels; PAST features use
   training rows only; and the PL-cal-λ total weight equals λ.
7. A work-log line in `docs/status.md`.

## Limits

`export OMP_NUM_THREADS=2`. Peak RAM under ~8 GB. Run datasets one at a time if memory needs it. No Colab, no commits,
no edits to `fprior/`. Report runtimes and peak memory. If the bank run would take more than ~1 hour, tell me
before cutting anything.

## Done means

All four datasets run, `.venv/bin/pytest -q` passes, and your final message lists files changed, runtimes, peak
memory, and anything you were unsure of.
