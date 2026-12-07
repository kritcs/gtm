# Codex brief: Amendment 8, projected-expert injection (BO+proj)

Boss: Claude. You implement and run; you don't commit. **Spec: `results/round5_preregistration.md` → "Amendment 8".
Don't change any rule. If one is ambiguous, stop and write the question at the top of `results/round5_proj.md`.**
Read `AGENTS.md` first.

## Build

- `scripts/round5_proj.py`, reusing `scripts/round5_tierC1x.py` / `round5_tierC1.py` machinery: the same pools, label
  draws, tie orders and pool standardisation, and the same expert generator. Expert draws 0–2 must reproduce Tier
  C1x's expert draws exactly (the seeds are extended to 30). CLI: `--dataset {trial,bank,hill} --expert-draws 30
  --out results/round5_proj_<key>`.
- Methods, all scored by the **posterior mean** logit (evidence-weighted for mixtures), with pool features:
  - L, BO, BO-MIX, PL-cal-10, PL-cal-100, PL-cal-1000, exactly as in Tier C1x;
  - BO+proj, BO+proj-MIX and PROJ, as defined in Amendment 8.

  Build the `Model` objects in the script; don't edit `fprior/`.
- Projection: Hc = the pool-standardised H minus its column means (all pool rows, no labels). Ĥl = Hc (Hcᵀ Hc + I)⁻¹
  Hcᵀ l, rescaled to l's SD (leave it at zero if its SD is 0, and report that). Compute it once per (label draw, expert
  draw), on the pool.
- Output: gzipped JSON rows (dataset, expert, n, label_draw, expert_draw, method, lift, auroc). Write
  `results/round5_proj_<key>.json.gz`.
- `results/round5_proj.md`: for each dataset and method, and each n, report B, Bnet, W, W90 and the spread across
  experts, as defined in Amendment 8, with SEs over expert draws. **Numbers only; Claude scores.**
- `tests/test_proj.py`: the projection uses no labels; Ĥl matches a direct least-squares computation; and expert
  draws 0–2 for E1 equal Tier C1x's.
- A work-log line in `docs/status.md`.

## Limits

`OMP_NUM_THREADS=2`, peak RAM under ~8 GB, no Colab, no commits, no edits to `fprior/`. Run Trial first as a smoke
test, then Bank and Hillstrom. Report runtimes and peak memory. If the projected run of any dataset would exceed ~90
minutes, stop and tell me.
