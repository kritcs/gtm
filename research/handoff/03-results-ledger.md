# 03: Results ledger (every round, verdicts and numbers)

Metric is **lift@100** (positives in the top 100 ÷ expected under random) unless stated. "Gain" = method − labels-only
(L), paired. "Harm" = L − method. n = number of labelled entities. All source files are under `../results/` and are
the ground truth; this ledger summarises them. When numbers here and there disagree, trust the result files and fix
this ledger.

**Important caveat:** results from before Tier C1x on **Bank** used train-standardised features in which test
columns reach 999 SD, and most rankings used predictive probability p (which rewards uncertainty). Treat older Bank
numbers as contaminated (see `07-lessons-and-tacit-knowledge.md`).

---

## Part I: Founder-prior models (CPR-LP, PC-RFM), 2026-11-24 → 11-26

| Result | File(s) | Takeaway |
|---|---|---|
| M0 sanity ladder | `m0_sanity.md`, `m0_hier*.md` | Oracle founder helps CPR-LP at n = 0–20 (gate passes) |
| M1 PC-RFM v0 | `m1_pfn_v0_final.md` | H1/H2 hold in simulation; ties CPR-LP with good founders, ahead with bad ones |
| M2 (PC-RFM v1/v2) | `m2_preregistration.md`, `m2_pfn_v*.md` | P2, P4, P6 hold; P1 (founder value larger in new categories), P3 (worst −0.33), P5 fail |
| Founder tokens | `m2_pfn_tok.md`, `bank_noise_control_tok.md` | T2/T4/T5 hold, T1/T3 fail; Bank edge is learner quality, not founder use |
| Round 2 | `round2_preregistration.md` | Q1c/Q2/Q3b/Q4 hold; Q1a/b fail (random-seg closes ~35% of the S2 gap); Q3a fails positively (ρ-min −1 model learns to invert inverted founders) |
| Round 3 | `round3_preregistration.md` | Seg-cross embedding doesn't change the S2 gap; verdicts stable across training seeds |
| Relational baselines / CPR-LP-rel | `rel_baselines.md`, `rel_cprlp.md` | Learned coefficient on similar adopters 0.59 for near-clones, 0 for new categories |
| H4 exploration | `explore_h4*.md`, `robust_ladder.md`, `theory_check_h4.md` | Greedy never fixes a wrong belief about an avoided segment; Thompson partly does; Student-t prior halves error (washout 7/10 vs 5/10) but greedy still stuck → "robust prior + exploration" |
| Real outcomes (UCI Bank) | `real_bank*.md` | R1–R3 hold: gains +0.7 to +2.5 with good founders, ≤ 0.2 loss with bad ones once n ≥ 5 (**pre-C1x features; contaminated**) |
| Real outcomes (Hillstrom) | `real_hillstrom_v01*.md` | H1 fails (3–4/5 cells), H2 fails narrowly (−0.21 at ρ = −0.5, n = 5), H3 holds 24/24 (sim-to-real gap ≤ 0.10) |
| Placebo priors | `placebo_bank.md`, `diag_placebo_selection.md` | CPR-LP passes; **PC-RFM gains ~0.3 even with shuffled beliefs** → its bad-founder edge is few-label learning, not trust |
| Sim-to-sim stress | `stress_sim*.md` | PC-RFM robust to most shifts; weak when segments are pure interactions |
| Fine-tuning on real outcomes | `finetune_preregistration.md` | F1/F2/F3/F5/F6 hold, F4 fails; +0.61 in-domain; no cross-dataset transfer (size–rate relation flips sign: Bank −0.36, Hillstrom +0.37) |
| Round 4 graph-aware PC-RFM (v0g) | `round4_preregistration.md`, `eval_v0g.md`, `diag_graph_regime.md` | G1–G5 fail; v0g ignores its graph; neighbour-label signal corr ≈ 0.05; CPR-LP gains nothing from the graph at n ≤ 20 in the simulator → no simulated result may be credited to the graph |
| SBIR (government first customers) | `sbir_eval.md`, `../docs/sbir-pipeline.md` | SB1 fails (keyword beliefs add nothing), SB2 partly fails, SB3 holds on point estimate; popularity best on new-agency purchases; base rate ~9× below simulator range; 0/50 hand-checked purchases were R&D |
| Cohort power | `cohort_power.md`, `../docs/cohort/` | Founder-chosen contacts give ~15% power even at 50 companies; a 40-account randomised slice gives 56%/76% at 30/50 companies |
| Bank no-label lift | `diag_bank_nolabel.md` | Explained by rare-category preference |

## Part II: Benchmark audit ("Gap"), 2026-11-25

| Result | File(s) | Takeaway |
|---|---|---|
| RelBench audit | `audit_relbench.md`, `../docs/benchmark-audit.md` | Repeat+popularity = **93% (rel-hm) / 88% (rel-avito)** of best published MAP; only 3.8%/6.6% of positives are repeats; on the 82%/93% novel pairs everything ≈ 0. Pre-registered A1 ("most positives memorisable") **failed**, reported |
| Audit extension | `audit_relbench_ext.md` | repeat+pop = 63%/107% (rel-trial), 40%/76% (rel-stack) of best published; E1–E3 fail, E4 holds |
| Learned models per slice | `audit_models_subsample*.md` | No learned model beats repeat+pop overall; all score 0.10–0.26 on novel slice, below plain popularity (0.60); lightly tuned (caveat) |
| ID-GNN reproduction (rel-hm) | `idgnn_slices*.md` | Reproduced exactly (MAP 2.81); **99.8% of hits are repeats; novel MAP 0.00**; I1–I3 hold |
| ID-GNN extension (rel-stack) | `idgnn_ext_scoring.md`, `audit_stack_ownthread.md` | Reproduced (13.38, 10.89); 91% of hits on user-post-comment are the user's own threads; own-thread heuristic = 78% of ID-GNN. rel-trial could not be reproduced (NaN loss) |
| C1 learning curves | `c1_learning_curves.md`, `c1_rel-*.json` | Novel-slice MAP flat with more data (H&M 0.10/0.14/0.14; Avito 0; Stack noisy) **but weak evidence**: candidate generation recalls only 8.6% / 0.01% / 6.8% of novel positives, H&M pool capped at 20k users. Needs C1b (full-catalogue model on Colab) |

Paper section draft: `../docs/paper/sec-audit.md` (v0.1, 11-25; re-check numbers before use).

## Part III: Round 5: where to inject an expert prior (2026-12-05 → 12-06)

Pre-registration with all amendments and scoring: `round5_preregistration.md`. Theory: `../docs/injection-theory.md`.
Method code: `fprior/inject.py` (one IRLS/Laplace solver; every method is Bayesian logistic regression on an augmented
design, so comparisons vary only the injection). Methods and experts: see `09-glossary.md`.

### Tier A (Gaussian, exact risk): `round5_tierA.md`
- P1 holds (98.9% of 16,000 cells within 3 MC SE). P2a holds (FT = zero-mean BO to 1e-12).
- P14 fails, informatively: **a wrong (anti-correlated) expert is not useless**; learned trust flips sign, so E4
  helps BO at n ≥ 100 (+0.10).
- Previews: redundant expert's gain fades (+0.41 → 0.00), novel persists (+0.35 at n = 500); FX/LF never wash out
  (−0.76); PL slow (−0.43). **New:** GE can't inject novel directions (Prop 9.1); **PL overwrites the features**
  (Prop 9.2: hurts even a reliable novel expert, −0.43 at n = 20).

### P11 minimax-regret trust: `round5_mmr*.md`. **Fails**
n = 0 threshold unreachable by construction; the programme picks μ_b ≈ 0.25 everywhere (not domain-adaptive). It
just moves the consistency–robustness trade by a constant. BO-MMR is not a contribution.

### Tier B (Bernoulli simulator, `fprior/sim_tierB.py`): `round5_tierB.md`. 4 hold, 8 fail
- Holds: P4 (two regimes), P7 (washout ordering; PL harm 0.85), **P12 (mixture trust BO-MIX halves wrong-expert harm,
  keeps 97% of right-expert gain; strongest positive method result)**, P13 (hierarchical trust).
- Fails: P3 (**ranking by predictive p leaks the expert's spread at zero trust**), P5/P14 (ν useless as predictor,
  retired), P6 (no double counting at n ≤ 500), P8 (crossover at n = 20 not 5), P9 (rank transform does nothing,
  dropped), P10 (right relation recovers 72% of oracle gain; selection threshold mis-specified), P14′ (useless experts
  cost 0.18–0.37 at n = 20, only ~1.6 positives).
- n here counts entities at 8% base rate: n = 20 ≈ 1.6 positives.

### Tier C1 (real outcomes, simulated experts): `round5_tierC1*.md`
Datasets Trial (rel-trial), H&M (rel-hm churn), Bank, Hillstrom; Stack ran L only.
- P3 fails everywhere; P4 holds on 3/4; P6 fails everywhere; P7 holds on Bank/Hillstrom; K2 triggers on H&M (lift
  ceiling 1.21: nothing to find).
- Single-attribute experts worth little once labels arrive (+0.20 to +0.40 at n = 0, ≤ 0.05 by n = 20).
- **Placebo experts "gain" at n = 0** (E0/E1sh: Trial +0.17/+0.23, Bank +0.09/+0.11). Expert value since then is
  reported **net of placebo**: E1 − E1sh (BO) = Trial +0.10, Bank +0.29, Hill +0.12, H&M 0.00.
- PL harm with wrong expert at n = 500: 1.45 (Bank), 0.65 (Hill); BO within ±0.05. (Later withdrawn, see C1x.)

### Amendment 7 / Tier C1x + blind replication (2026-12-06): `round5_tierC1x*.md`, `replicate_pl_bank.md`
Fixes: pool standardisation (label-free, clipped ±10), posterior-mean ranking primary, past-outcome baselines
(PAST-LR, PAST-GBM, PAST+L/BO/BO-MIX), fair PL family (PL-cal, PL-cal-λ).

| prediction | verdict | numbers |
|---|---|---|
| C7.1 fixed features remove most of Bank's zero-label skill | holds | L at n = 0 by p: 3.58 → 2.07 (by mean 1.12) |
| C7.2 mean ranking reveals more expert content | holds 4/4 | BO(E1) − BO(E1sh), n = 0, mean vs p: Bank +1.05 vs +0.44; Hill +0.26 vs +0.13; Trial +0.12 vs +0.08; H&M +0.02 vs +0.01 |
| C7.3 past data dominates the simulated expert | holds 3/4 | PAST+L ≥ BO(E1) at every n on Trial, Hill, H&M. Bank: PAST fails at n ≤ 20 (period shift; PAST-LR raw lift 0.50) |
| C7.4 expert adds little beyond past | holds | +0.03, −0.01, −0.06, −0.00 |
| **C7.5 best PL still harms ≥ 0.3** | **fails** | best PL harm Bank −0.03, Hill −0.05 → **"fake labels crowd out the data" withdrawn** |
| C7.6 no PL beats BO by > 0.1 at n ≥ 100 | fails (1 cell) | Hill n = 100: +0.18 ± 0.09 |
| Replication (blind, independent code) | partly | L 3.58 exact, BO reproduces; PL −0.56 vs −1.45 (3 draws); over 30 draws mean −1.01, SD 0.96 |

Consequences: PL is a fixed-trust method (no single λ works at every n; large λ harms with wrong expert once labels
arrive: Bank n = 20 PL-cal-1000 harm 0.76, PL-cal 1.67). Learned trust (BO) harm ≤ 0.22 at every n on all four
datasets. **Simulated experts add nothing beyond past outcomes.** All Tier C1 SEs understated uncertainty (ignored
expert-draw variation). PL gains more than BO at n = 0 (Bank +2.4–2.6 vs +1.07) because it projects the expert onto
the features (within-job AUROC 0.60–0.645 vs 0.5).

### Amendment 8: BO+proj (2026-12-06, 30 expert draws): `round5_proj*.md`
Method: BO-D with columns [l, Ĥl], Ĥl = ridge projection of the belief onto the features (= l_∥ in the theory).

| prediction | verdict | numbers |
|---|---|---|
| A8.1 gain ≥ BO + 0.2 at n = 0 | holds | Bank +1.56 vs +1.10; Hill +0.70 vs +0.42 |
| A8.2 harm ≤ 0.15 at every n ≥ 20 | **fails** | Bank n = 20: 0.22 (BO 0.12) |
| A8.3 the n = 0 price exists | holds (barely) | |
| A8.4 not dominated by PL-cal-λ | fails (1 cell) | Hill n = 20 |
| A8.5 half PL's expert spread | fails | |
| A8.6 both columns earn their place | fails | PROJ alone: Bank 1.77, Hill 0.75 |

**Decision (pre-registered): BO+proj dropped.** It moved *along* the gain–harm frontier, not outward. The Le Cam limit
held: at n = 5–20 every method that gained more with a good expert lost more with a wrong one. The motivating
3 × 4-draw exploration was optimistic.

**Post-hoc hypothesis (not registered):** under posterior-mean ranking, only the prior's *direction* matters at n = 0;
strength matters only once labels arrive. PL-cal-10 gains +2.59 on Bank at n = 0 with harm ≤ 0.11 at every n, but its
benefit is gone by n = 5. Small-weight PL's n = 0 direction ≈ H Hᵀ(t − p₀), a feature-similarity smoother of the
belief. Design splits into "what direction to inject" and "how fast to yield to labels".

## Part IV: Theory status

`../docs/injection-theory.md`: §1 every injection = (prior mean, prior covariance, pseudo-likelihood) [proven];
§2 exact risk under misspecified prior [proven, checked]; §3 redundant vs novel regimes [proven limits]; §4 late
fusion double-counts [proven, asymptotic; not observed at n ≤ 500]; §5 washout rates [proven, Gaussian];
§6 per-segment vs per-dimension trust [proven]; §7 monotone distortion [invariance proven]; §8 relational beliefs
[proposed]; §9 Props 9.1 (GE can't inject novel directions) and 9.2 (PL overwrites features) [sketches, observed].
Known needed revision: Corollary 1.2 under probability ranking (variance leak). Possible §10: small-n value of the
redundant part l_∥ (from Amendment 8; partly refuted as a method, still interesting as theory).

`../docs/theory-h4.md`: P1 greedy never corrects an avoided segment [proven]; P2 Thompson escape time; P3 stratified
η-exploration gives consistency [proven]; P4 Gaussian vs Student-t washout; P5 combined statement. Simulation check:
prediction −0.59 vs observed −0.62 logits.

`../docs/price-of-trust.md`: consistency–robustness framing, F1 diagnosis (trust should shrink when attainable gain
is small).
