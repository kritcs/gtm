# Round 5 pre-registration: where to inject an expert prior into a relational predictor

Written 2026-12-05, **before any round-5 run**. Theory and derivations: `docs/injection-theory.md` (cited as §n).
The only computation so far is the Tier A sanity check of the exact-risk formula
(`scripts/theory_injection_check.py`, 12 cells, Gaussian, BO only). It checks the derivation, not a hypothesis below.

## Question

Given a relational representation H and an expert's segment-level beliefs l, which injection mechanism
(how the prior enters the model) gives the best ranking, across expert types and label counts n?
Where does each one fail, and do the theory's predictions (§1–§8) hold beyond the Gaussian case?

## Design

**Methods** (§1 table): L, FT, BO (global trust, μ_b = 0.5), BO-D (per-dimension trust), BO-R (BO on
rank-Gaussianised beliefs), FX, LF (β = 1), GE (τ = 0.5 logit), PL (w = 1), KI (Tier B only), and OR (oracle:
Bayes with the true prior mean and covariance; ceiling). All but KI are Bayesian logistic regression on an
augmented design, fitted by one IRLS/Laplace solver (`fprior/inject.py`, to be written). That way the
comparison varies only the injection. Hyperparameters are fixed above, before running, and are not tuned per cell.
Sensitivity: s_b ∈ {0.25, 0.5, 1} reported for BO in an appendix table, not used for scoring.

**Experts** (each built to trigger one theory prediction):

| Code | Expert | Construction | Tests |
|---|---|---|---|
| E1 | reliable, novel | beliefs on a dimension **hidden** from H, ρ = 0.9 | §3 novel regime |
| E2 | reliable, redundant | beliefs on dimensions present in H, ρ = 0.9 | §3, §4 |
| E3 | novelty sweep | mixture θ ∈ {0, π/8, π/4, 3π/8, π/2} of E2 and E1 beliefs, ρ = 0.9 | §3 statistic ν_n |
| E4 | wrong | ρ = −0.5 | §5 washout |
| E5 | partially right | dimension 1 ρ = 0.9, dimension 2 ρ = −0.5 | §6 |
| E6 | right order, wrong spacing | E1 passed through g(x) = sign(x)·\|x\|³, then through g(x) = 0.3·x + 0.7·tanh(x) | §7 |
| E7 | relational (Tier B) | names the smooth relation (right) or a non-informative one (wrong) | §8 |

Reliability ρ is the correlation between stated and true segment logits across segments (as in `fprior/sim.py`).

**Label counts** n ∈ {0, 5, 20, 100, 500}. Labels are a uniform random sample of entities: selection bias is
deliberately off (see `docs/injection-theory.md`, "does not cover").

**Tiers.**
- **A: linear-Gaussian, exact (CPU, minutes).** N = 2000, d = 16. Reports exact risk (§2) and lift@100 by
  simulation, 20 seeds.
- **B: Bernoulli, sim_rel (CPU, hours).** `fprior/sim_rel.py` extended with: a hidden account attribute
  (generates E1), two account–account relations (one smooth, one noise; generates E7), and two belief dimensions.
  H = the simulator's public features. N = 3000, 20 seeds per cell.
- **C: real RelBench outcomes, simulated experts.**
  - Tasks: `rel-trial/study-outcome` (clinical trials: a domain where expert intuition is natural and data is small)
    and `rel-hm/user-churn` (subsampled to 20k customers per draw).
  - H: (C1) RelBench-style aggregated features, CPU; (C2) frozen GNN embeddings trained on a *different* task of the
    same database, Colab, computed once.
  - E1's hidden dimension: one categorical attribute removed from the tables before building H
    (trials: phase; H&M: age band).
  - Expert beliefs: segment rates estimated on the training period only (the expert's "experience"), then corrupted
    to the stated ρ. Evaluation entities and labels come from the test period (time split, no overlap).
  - 10 label draws × 3 expert draws per cell.
- **C3 (neural arm): Corollary 1.1.** MLP head on C2 embeddings trained by Adam, with FT (belief as input) vs BO
  (belief as a frozen offset with a learned scalar). Same early-stopping rule for both. CPU.

**Metrics.** Primary: lift@100 over unlabelled entities (lift@1% for H&M). Secondary: AUROC; Tier A also squared-error
risk. Seed-level paired mean ± SE. **Thresholds are scored on the point estimate** (rounds 2–4 convention).

## Predictions

Each prediction names the tiers it is scored on. "Gain" means the method minus L, paired.

- **P1 (theory is exact).** Tier A: exact risk lies within 3 MC standard errors of simulated risk in ≥ 95% of
  (method, expert, n) cells. *If P1 fails, stop and fix the theory code before anything else.*
- **P2 (feature = offset in the model, not in training).** (a) Tier A: FT and zero-mean BO agree to 1e-6.
  (b) Tier B and C1: |FT − BO(μ_b = 0)| ≤ 0.05 lift in every cell. (c) C3: neural BO beats neural FT by ≥ 0.2 lift
  at n ∈ {5, 20} for E1 (the optimisation gap), and they are within 0.1 at n = 500.
- **P3 (only a trust prior uses zero labels).** Tiers B and C: at n = 0 for E1, BO gains ≥ 0.5 lift while FT gains
  ≤ 0.1.
- **P4 (two regimes).** Tiers B and C: E2's BO gain at n = 500 is ≤ 0.1; E1's BO gain at n = 500 is ≥ 50% of its
  gain at n = 20.
- **P5 (ν predicts value).** Across the E3 sweep × n ∈ {5, 20, 100, 500}: Spearman(ν_n(l), BO gain) ≥ 0.6 in
  Tier B and in Tier C1.
- **P6 (late fusion double-counts).** Tiers B and C: for E2 at n ≥ 100, LF is worse than BO by ≥ 0.2 lift.
  For E1 at n ≥ 100, LF is within 0.2 of BO.
- **P7 (washout ordering).** Tiers B and C: for E4 at n = 500, harm relative to L (L minus method) is
  ≤ 0.1 for BO, ≤ 0.2 for GE and ≥ 0.5 for PL.
- **P8 (per-dimension trust).** Tier B: for E5, BO-D beats BO by ≥ 0.2 lift at n ∈ {100, 500}. For E1 (one
  dimension right), BO-D costs ≤ 0.1 at n = 5. The crossover n* computed from §2 (Tier A) falls within a factor of 2
  of the crossover observed in Tier B.
- **P9 (rank transform).** Tiers B and C: for E6, BO-R beats BO by ≥ 0.2 at n ∈ {5, 20}. For E1 (undistorted),
  BO-R costs ≤ 0.05 at every n.
- **P10 (relational beliefs).** Tier B, in the strong-and-smooth graph regime from round 4 (w_graph = 0.7, γ = 50):
  at n = 20, KI with the right relation reaches ≥ 50% of the oracle-relation gain, and evidence-weighted relation
  selection without the expert reaches ≤ 25%. KI with the wrong relation costs ≤ 0.1 relative to no graph.

**What would sink the framing.** If, in Tier C, every injection method (excluding FX, LF and PL) is within 0.1 lift
of every other in every cell, the choice of injection does not matter on real data. That will be reported as the
headline negative result.

## Order, stopping rules and budget

1. Tier A (minutes, local). P1 must pass.
2. Tier B (local CPU, OMP_NUM_THREADS = 2, ≤ 70% RAM). P2(b) must pass; if it fails, the solver is wrong.
3. Tier C1 (local, after downloading the two tasks; H&M subsampled).
4. Tier C2 embeddings (Colab, once per database) and C3 (CPU).
5. Only if a cell shows a gap between BO and OR larger than 0.3 lift: consider a PC-RFM arm (Colab, round 6).

Every run is reported. Deviations go in a "Deviations" section with the reason, written before the affected results
are looked at.

## Amendment 1 (2026-12-05, still before any round-5 run)

After the novelty check and failure analysis in `docs/price-of-trust.md`, three methods are added. None is run yet.

- **BO-MMR:** BO with the trust prior (μ_b, s_b) chosen per problem by the label-free minimax-regret programme
  (`price-of-trust.md` §3A), over ρ ∈ [−0.5, 1].
- **BO-MIX:** BO with a two-component trust prior, w = 0.5, N(μ_b, s_b²) + N(0, 0.1²), combined by Laplace evidence (§3B).
- **BO-H:** hierarchical per-dimension trust, τ integrated over {0.05, 0.15, 0.3, 0.6} by evidence (§3C).

Added predictions (same scoring conventions):

- **P11 (minimax-regret trust fixes the weak-signal failure).** Tier C1 and the existing Hillstrom/Bank harness
  (`scripts/real_bank.py`, CPR-LP with BO-MMR's trust prior): on Hillstrom, BO-MMR's worst harm across ρ = −0.5 cells
  at n ∈ {0, 5} is at most half of current CPR-LP's (−0.40 and −0.20), while it keeps ≥ 70% of CPR-LP's ρ = 1 gain on
  Bank at every n.
- **P12 (mixture washes out faster).** Tier B, E4: BO-MIX's harm at n = 100 is ≤ 50% of BO's. At n = 5, E1's gain
  under BO-MIX is ≥ 80% of BO's.
- **P13 (hierarchy removes the per-dimension cost).** Tier B: BO-H is within 0.05 of BO on E1 at n = 5, and within
  0.05 of BO-D on E5 at n = 500.
- **P14 (overlap shapes the frontier).** Tier A and B: for wrong experts (ρ = −0.5) at n = 100, BO's harm is
  increasing in ν along the E3 sweep (Spearman ≥ 0.6). A wrong redundant expert is cheap; a wrong novel one is
  expensive.

## Amendment 2 (2026-12-05, still before any round-5 run)

Adopts `docs/evaluation-protocol.md`. Changes to this pre-registration:

- **Tier C panel.** Development: rel-hm/user-churn, rel-trial/study-outcome, rel-stack/user-engagement, UCI Bank,
  Hillstrom. **Lockbox**, not loaded until code is frozen at a git tag: rel-amazon/user-churn and rel-f1/driver-top3.
- **Hidden attribute (E1)** chosen by the mechanical rule in the protocol, not by hand.
- **New controls** for every method: shuffled-belief placebo, a "history as a feature" baseline, and label-free trivial
  baselines (popularity, rarest-segment-first).
- **Effect measure** added: label-equivalent value. **Generalisation** is judged by the random-effects 80% prediction
  interval for a new dataset, not by counting wins.
- **Kill criteria K1–K4**, as in the protocol.
- This round scores C2 (the mechanism) only. No claim about real experts is made from it.

## Scoring (written after the run)

*(empty)*
