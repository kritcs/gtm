# 08: File map (paths relative to `research/`)

## Top level
- `CLAUDE.md`: project rules + thesis (applies to all agents). `AGENTS.md`: agent rules. `PLAN.md`: original
  PC-RFM plan (partly superseded). `README.md`: public overview (results table is from 11-26, pre-round-5).
- `pyproject.toml`: package `fprior`. `handoff/`: this transfer.

## Library `fprior/`
- `inject.py`: **round-5 core**: one IRLS/Laplace Bayesian logistic solver; injection methods as priors /
  pseudo-data (L, FT, BO, BO-D, BO-H, BO-MIX, FX, LF, GE, PL…).
- `cprlp.py`, `cprlp_hier.py`: CPR-LP (closed-form Bayesian graph posterior with founder prior).
- `sim.py`, `sim_rel.py`, `sim_shift.py`, `sim_tierB.py`: simulators (markets, founders, relational, shifts, Tier B).
- `real_bank.py`: loaders for UCI Bank and Hillstrom (+ pool splits). `metrics.py`: lift@k, AUROC, etc.
- `explore.py`: exploration policies (H4). `pfn/`: PC-RFM data generators and transformer models.

## Scripts `scripts/` (main ones)
- Round 5: `round5_tierA.py`, `round5_mmr.py`, `round5_tierB.py`, `c1_learning_curves.py`, `round5_tierC1.py`,
  `round5_tierC1x.py` (pool features, PAST baselines, PL family), `round5_proj.py` (Amendment 8),
  `replicate_pl_bank.py` (blind replication). Scorers: `score_round5_*.py`.
- Theory checks: `theory_injection_check.py`, `theory_check_h4.py`.
- Audit: `audit_relbench.py`, `audit_relbench_ext.py`, `audit_models.py`, `idgnn_slices.py`, `audit_stack_ownthread.py`.
- PC-RFM: `train_pfn.py`, `eval_pfn*.py`, `finetune_pfn.py`, `score_m2.py`, `score_round4.py`, `eval_v0g.py`.
- Real-outcome founder tiers: `real_bank.py`, `real_bank_hier.py`, `placebo_bank.py`, `bank_noise_control.py`,
  `stress_sim.py`, `compare_real.py`. SBIR: `data_sbir_*.py`, `sbir_eval.py`. Cohort: `cohort_power.py`,
  `cohort_scrub.py`. Diagnostics: `diag_*.py`, `scripts/diag/`.

## Tests `tests/`
`test_inject.py`, `test_tierC1.py`, `test_tierC1x.py`, `test_proj.py`, `test_replicate_pl_bank.py`, `test_c1.py`,
`test_sim_rel.py`, `test_m0.py`, `test_cohort_scrub.py`.

## Results `results/`
- Pre-registrations: `round5_preregistration.md` (**current; Amendments 1–8 + scoring**), `round2/3/4_preregistration.md`,
  `m2_preregistration.md`, `finetune_preregistration.md`.
- Round 5 outputs: `round5_tierA.md`, `round5_mmr*.md`, `round5_tierB.md`, `c1_learning_curves.md` + `c1_rel-*.json`,
  `round5_tierC1*.md/json`, `round5_tierC1x*.md` + `.json.gz`, `round5_tierC1x_scoring.md`, `replicate_pl_bank.md`,
  `round5_proj*.md` + `.json.gz`, `round5_proj_scoring.md`.
- Earlier: see `03-results-ledger.md`.

## Docs `docs/`
- State & process: `status.md` (status + **work log, append only**), `highlights.md`, `prediction-log.md`.
- Theory: `injection-theory.md`, `theory-h4.md`, `price-of-trust.md`, `method-cprlp.md`.
- Protocol: `evaluation-protocol.md` (C1–C4 = the four claims; kill criteria), `evaluation-brainstorm.md`.
- Paper: `paper/narrative.md` (**current story**), `paper/writing-checklist.md`, `paper/sec-audit.md` (claim 1 draft),
  `paper/sec-real.md` (**stale/contaminated**), `paper-outline.md` (**stale, PC-RFM-era**).
- Literature: `research-map.md` (big map; some constants marked "verify"), `novelty-check.md` (11-24, outdated for
  current claims), `docs/papers/` (local PDFs, not in git).
- Next experiment: `existence-pilot.md`. Data notes: `datasets-real-outcomes.md`, `benchmark-audit.md`,
  `sbir-pipeline.md`. Cohort study: `cohort/`.
- Implementer briefs: `brief-codex-c1.md`, `brief-codex-tierC.md`, `brief-codex-tierC1x.md`,
  `brief-codex-replicate-pl.md` (blind template), `brief-codex-proj.md`, `handoff-codex.md` (old, superseded).
