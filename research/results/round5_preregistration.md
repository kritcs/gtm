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

## Amendment 3 (2026-12-05, before any round-5 run): ν corrected, Tier A specifics, deviations

- **ν redefined.** ν_n(l) = 1 − κ_n(l), the share of a true signal along l that the labels-only model fails to recover on
  unlabelled entities (`injection-theory.md` §3, corrected). The old variance-based definition contradicted the theory.
  P5 and P14 use the new definition; thresholds unchanged.
- **P1 scope.** The exact-risk formula applies to estimators linear in y: L, FT, BO, BO-D, BO-R, FX, LF, GE, PL, OR.
  BO-H and BO-MIX average over components by evidence, which is nonlinear in y, so they get Monte Carlo only and
  are excluded from P1.
- **P2(a) check.** FT is computed by the weight-space (Woodbury) solver, and BO(μ_b = 0, same variance) by the dense
  function-space formula. Agreement checks both the corollary and the solver.
- **Tier A world.**
  - N = 2000, d0 = 12 Gaussian features, three categorical dimensions A, B, C with 6 categories each. A's one-hot is
    in H; B and C are hidden.
  - Truth: f = Xβ + u_A + u_B + u_C + r, with u fixed per seed (effect sds 0.71, 0.7, 0.5), β ~ N(0, 0.05 I),
    σ_r = 0.3, observation noise σ = 1.
  - Expected lift uses p = σ(−2.2 + f).
  - Experts:
    - E1 = B with ρ = 0.9; E2 = A with ρ = 0.9; E4 = B with ρ = −0.5.
    - E3(θ) = (cos θ · A, sin θ · B), both ρ = 0.9; E3w(θ) is the same with ρ = −0.5 (for P14).
    - E5 = (B with ρ = 0.9, C with ρ = −0.5).
    - E6a / E6b = E1 with the two distortions.
  - Defaults: μ_b = 0.5, s_b = 0.5 (CPR-LP's trust sd), FT s = 1. 20 seeds, 100 Monte Carlo draws per cell.
- **OR in Tiers B and C:** ranking by the true probability where it is known (Tier B); no OR in Tier C.

## Scoring (written after the run)

### Tier A (2026-12-05; `results/round5_tierA.md`, 20 seeds × 100 draws, 127 s)

| prediction | result | verdict |
|---|---|---|
| P1 exact risk matches simulation | 98.9% of 16,000 linear cells within 3 MC SE (median z 0.71) | **HOLDS** |
| P2(a) FT = zero-mean BO | max difference 1.4e-12 (Woodbury vs dense formula) | **HOLDS** |
| P14 (Tier A part) harm from a wrong expert increases with ν | Spearman −0.43 | **FAILS** |

**Why P14 failed, which matters more than the verdict.** At n = 100 a ρ = −0.5 expert does not harm BO; it *helps*
(L − BO = −0.09 to −0.11 for θ > 0). An anti-correlated expert carries information with the sign flipped, and learned
trust flips b once there are enough labels. "Wrong" is not "useless": harm from a ρ = −0.5 expert is confined to small
n (E4: −0.38 at n = 0, −0.33 at n = 5, ≈ 0 at n = 20, **+0.10 at n ≥ 100**). The prediction conflated the two. The
useful version is about the *useless* expert (ρ = 0), or about harm at small n, and has to be re-registered for
Tier B before it is run, not re-scored here.

**Exploratory observations (Tier A previews of predictions scored in Tiers B and C; not scored here):**

- *Two regimes* (P4): a redundant expert's BO gain falls from +0.41 (n = 5) to +0.01 (n = 100) and 0.00 (n = 500),
  while ν falls 0.82 → 0.13 → 0.03. A novel expert's gain stays at +0.35 at n = 500 (ν = 1).
- *Only a trust prior uses zero labels* (P3): at n = 0, FT gains 0.00 and BO gains +0.49 (novel) and +0.80 (redundant).
- *Washout* (P7): for the wrong expert at n = 500, BO **gains** +0.11, FX and LF lose 0.76 to 0.77 (never wash out),
  and PL loses 0.43 (slow).
- *Per-dimension trust* (P8): on E5 (one dimension right, one wrong), BO-D beats BO by +0.30 at n = 100 (+0.44 vs +0.14).
  The hierarchical BO-H matches BO-D at n ≥ 100 but recovers only part of BO-D's advantage at n = 5 to 20.
- *Rank transform* (P9): BO-R does not beat BO on the distorted experts E6a/E6b (+0.35 vs +0.37 at n = 100) and costs
  0.06 on E1. Monotone distortion of 6 segment values is mostly absorbed by the learned slope.
- *Mixture trust* (P12): the expected trade. At n = 5, BO-MIX loses less to the wrong expert (−0.19 vs −0.33) and gains
  less from the right one (+0.36 vs +0.42).
- **New, not predicted: constraint injection (GE) cannot add what the model cannot represent.** GE gains +0.81 from the
  redundant expert at n = 0 but ≈ 0.00 from the novel expert at every n. Its pseudo-observations act through K_H, which
  has almost no variance along a hidden dimension.
- **New, not predicted: pseudo-labels overwrite the features.** PL hurts even a *reliable* novel expert at n = 20
  (−0.43). Fake labels assert that the expert's belief is the whole function, so they suppress what the features learn
  about the other dimensions.
- ν preview (P5): Spearman(ν, BO gain) over the E3 sweep = 0.37. That is weak; ν alone ignores how strong the signal along
  l is.

### P11: minimax-regret trust (2026-12-05; `results/round5_mmr.md`, 30 seeds per dataset)

| part | rule | result | verdict |
|---|---|---|---|
| Hillstrom ρ = −0.5, n = 0 | harm ≤ 0.20 | −0.39 ± 0.06 | fails |
| Hillstrom ρ = −0.5, n = 5 | harm ≤ 0.10 | −0.06 ± 0.04 (CPR-LP −0.20) | holds |
| Bank ρ = 1, every n | ≥ 70% of CPR-LP's gain | 75% (n = 1) to 101% (n = 0) | holds |

**P11 FAILS** (the n = 0 part).

**Why, and what was actually learned:**

1. **n = 0 cannot be fixed by any positive trust mean.** With no labels the ranking depends only on the sign of μ_b, so
   every μ_b > 0 gives the same ranking. The harm at n = 0 is the price of the +2.35 gain on Bank, as Corollary 1.2
   already said. Including n = 0 in P11 was a pre-registration error: the threshold was unreachable by construction.
2. **The programme does not adapt to the domain.** It picks μ_b ≈ 0.25 on both datasets at almost every n. Regret
   measured in units of the stated spread c² is scale-free, so a weak-signal domain (Hillstrom) and a strong one (Bank)
   look the same to it. The F1 diagnosis in `price-of-trust.md` (trust should shrink when the attainable gain is small)
   is **not** captured by a symmetric Gaussian surrogate. Hillstrom's harm > gain asymmetry comes from its actual
   segment structure, which is invisible without labels.
3. **The effective finding is about the default, not adaptivity.** μ_b = 0.25 instead of 0.5 cuts wrong-expert harm at
   small n (Hillstrom n = 5: −0.20 → −0.06; Bank ρ = −0.5 n = 5 to 10: MMR − CPR +0.34 and +0.42) and costs right experts
   up to 0.27 (Bank n = 1). That is the consistency–robustness trade, moved by a constant, and it is exactly what the
   minimax criterion gives at n = 0: the midpoint of ρ ∈ [−0.5, 1].

**Consequence for the method.** BO-MMR as designed is not a contribution. Making trust adapt to the domain needs
information the surrogate lacks, either labels (empirical Bayes across experts, or BO-MIX's evidence) or a model of the
attainable gain that uses the relational features. Logged for redesign; not re-run under the same prediction.

## Amendment 4 (2026-12-05, after Tier A and P11, BEFORE any Tier B run): Tier B operational details

- **World:** `fprior/sim_tierB.py` wraps `make_rel_market` (unchanged) and adds:
  - a hidden attribute R (6 levels, effect sd 0.7 logit) and a hidden attribute C (6 levels, sd 0.5), both absent
    from H;
  - two account–account relations: R1, a 10-NN graph on a hidden 2-D "supply-chain" location, and R2, a random graph
    of the same degree. A smooth field on R1, g = (I + γL₁)⁻¹ξ (standardised), enters the true logit with share w_graph.
    w_graph = 0 in the default markets; w_graph = 0.7 and γ = 50 in the E7 regime markets (round 4's strong-and-smooth
    regime).
  - The intercept is re-solved so the base rate stays 0.08.
- **H (public):** industry one-hot (8), size one-hot (4), similar-adopter score, log degree, top-8 SVD components of the
  adoption matrix. Standardised; prior variance 1/d per coefficient; intercept prior N(logit 0.08, 1.5²).
- **Experts:** E2 = industry (in H); E1 = R (hidden); E3(θ) mixes industry and R; E4 = R with ρ = −0.5; E5 = (R with ρ = 0.9,
  C with ρ = −0.5); E6a/b distort E1; **E1sh** = E1's beliefs shuffled across segments (placebo); **E3z(θ)** = the E3 sweep
  with ρ = 0 (useless experts).
- **Labels:** n uniformly sampled entities, n ∈ {0, 5, 20, 100, 500}. Metric: expected lift@100 on unlabelled entities
  (true p). OR = ranking by true p. 20 seeds.
- **ν in Tier B:** computed from the linear-Gaussian surrogate of the labels-only model (prior as above, working noise
  1/(p̄(1 − p̄)) with p̄ = 0.08). It depends only on label positions.
- **KI (E7 markets only):** top-64 Laplacian eigenvectors of the named relation as extra columns, prior variances
  s_r²/(1 + γλ_i)². Components over γ ∈ {5, 50} × s_r ∈ {0.5, 1, 2} are averaged by evidence.
  - KI-right names R1; KI-wrong names R2.
  - Evidence-selected (no expert) averages over {R1, R2} × the same grid.
  - Oracle-relation: R1 with γ = 50 and s_r matched to the truth.
  - Gains are measured against L.
- **Scoring rules fixed now:**
  - P8 crossover: n* = smallest grid n where BO-D − BO ≥ +0.05. Tier A gives n* = 5 (E5: +0.09 at n = 5). Tier B holds
    if n* ∈ {5} (the next grid point, 20, is more than a factor of 2 away).
  - P12 harm = max(0, L − method). If BO's harm is 0, BO-MIX's must be 0.
  - P14 is scored as registered (Tier A suggests it will fail).
  - **New P14′:** for useless experts (E3z, all θ), BO's harm relative to L at n = 20 is ≤ 0.1 for every θ.
  - P2(b) compares FT with BO(μ_b = 0, s = 1) fitted by the same solver as separate models.

## Amendment 5 (2026-12-05, BEFORE any C1 run): the C1 learning-curve test

C1 (does the gap close with more data of the same kind?) is about *new pairs*, so it runs on the three link tasks
already audited, not the entity tasks listed for Tier C. This corrects `evaluation-protocol.md`, which named the
entity tasks; those stay in Tier C.

- **Tasks:** rel-hm/user-item-purchase, rel-avito/user-ad-visit, rel-stack/post-post-related.
- **Learned model:** a gradient-boosted reranker (sklearn HistGradientBoosting) over candidates: the user's repeat
  items, their top co-items and the recent-popular items. Features are point-in-time (no future rows): repeat
  count/recency, co-item score, global and recent popularity, user activity.
- **Learning curve:** the reranker is trained on 10%, 30% and 100% of the training-split users (3 seeds each for 10% and 30%).
  Scoring-time history is the full history up to the cutoff for every user, so only the amount of supervision varies.
- **Slices** (MAP@12 × 100, test split):
  - strict novel: not repeat and not among the top-20 co-items, as defined in `audit_relbench.py`;
  - cold user: no history;
  - category-novel: the item's category never appears in the user's history (rel-hm product_type; marked "n/a"
    where a task has no item category).
- **K1 operational rule:** the gap is "closing with data" on a task if novel-slice MAP is monotone over 10% → 30% → 100%,
  is ≥ 1.5× its 10% value at 100%, **and** rises by ≥ 0.2 (MAP@12 × 100). K1 triggers if this happens on ≥ 2 of the 3 tasks.
- **Pre-registered expectation:** K1 does **not** trigger. Novel-slice MAP stays below 1.0 and roughly flat while the
  repeat slice improves with more training users.
- A GNN family (ID-GNN on Colab) follows as C1b only after this result. The published ID-GNN novel-slice numbers already
  measured (`idgnn_slices.md`) are reported alongside.

### Tier B (2026-12-05; `results/round5_tierB.md`, 20 seeds, 339 s)

**4 hold (P4, P7, P12, P13); 8 fail (P3, P5, P6, P8, P9, P10, P14, P14′).** Verdicts follow the mechanical rules. The
reasons follow.

**A design fact behind several failures: in Tier B, "n" counts labelled *entities* at an 8% base rate.** At n = 20 that
is ≈ 1.6 positives, at n = 100 ≈ 8. In Bank/Hillstrom, n counts *customers found*. So "small n" here is far more
starved than anywhere else in the project, and harms persist longer.

- **P3 fails because of the ranking rule, not the model.** FT gains +0.34 at n = 0. Its posterior mean logit is constant
  (Corollary 1.2 holds), but methods rank by the predictive probability E[σ(f)], which grows with posterior variance
  when the base rate is low. FT's variance is larger for entities with large |l|, so it ranks extreme segments first,
  and in this world extreme segments buy more on average. Corollary 1.2 is a statement about the mean logit; under
  Bayes-action ranking, the expert's *spread* leaks in even with zero trust. To add to the theory.
- **P4 holds:** two regimes on Bernoulli data. A redundant expert's gain falls to −0.00 at n = 500; a novel expert's grows
  (+0.82 at n = 20, +0.94 at n = 500).
- **P5 and P14 fail (Spearman 0.23 and 0.13): ν is not a useful predictor here.** Consistent with Tier A (0.37). ν captures
  overlap with the features but not signal strength or label scarcity. Retire it as a headline statistic; keep it as a
  descriptive one.
- **P6 fails: no double counting visible by n = 500.** LF ≈ BO for the redundant expert (+0.03, +0.02). Double counting
  needs the labels-only model to have actually learned the redundant component, which needs far more than 40 positives.
  The proposition (§4) is asymptotic; P6 tested it at the wrong scale.
- **P7 holds,** and reproduces Tier A's sign flip: with the wrong expert at n = 500, BO *gains* +0.32 over L, GE's harm is
  0.04 and PL's is 0.85.
- **P8 fails on the crossover only.** Per-dimension trust beats global trust by +0.24 (n = 100) and +0.39 (n = 500) with no
  cost on single-dimension experts. The crossover is at n = 20, not 5, because Bernoulli labels are scarcer.
- **P9 fails: the rank transform does nothing** (E6 differences −0.01 to +0.03). Same as Tier A. Monotone distortions of a
  handful of segment values are absorbed by the learned slope. BO-R is dropped.
- **P10 fails on the selection threshold only, and the reason supports the claim.** Naming the right relation recovers
  72% of the oracle gain at n = 20 (+1.29 vs +1.79), and naming the wrong one costs nothing at any n (≤ 0.04). The
  "selected" arm reaches 41%, but its evidence weight on the right relation is **exactly 0.50 at n ≤ 20** (0.61 at
  n = 100, 0.96 at n = 500). The labels cannot tell the relations apart at all; the 41% comes from averaging the two
  candidates 50/50, not from selection. The ≤ 25% threshold ignored that averaging.
- **P12 holds: mixture trust halves the wrong-expert harm** at n = 100 (0.24 → 0.11) while keeping 97% of the
  right-expert gain at n = 5. With useless experts (E3z) it cuts harm at n = 100 from 0.23 to 0.09, and on the
  shuffled placebo (E1sh) from 0.14 to 0.01. **This is the strongest positive method result of the round.**
- **P13 holds:** hierarchical trust matches global trust on single-dimension experts and per-dimension trust on mixed ones.
- **P14′ fails: useless experts cost 0.18 to 0.37 at n = 20.** With ≈ 1.6 positives, learned trust cannot detect a
  useless expert yet. The prediction ignored label scarcity, as explained above.

**Confirmed beyond the Gaussian case (Propositions 9.1 and 9.2):** constraint injection (GE) cannot add a novel
dimension, and in Bernoulli it *hurts*: −0.61 at n = 20, because satisfying the segment constraints bends the other
coefficients. Pseudo-labels hurt even reliable experts (−0.32 to −0.87).

**What the round says about the method.** Keep: offset injection with learned trust (BO), the per-dimension hierarchy
(BO-H), and the evidence-weighted mixture (BO-MIX) as the default robust variant. Drop: rank transform, minimax-regret
calibration (P11), GE and PL as practical options (they stay as baselines). Theory to revise: Corollary 1.2 under
probability ranking, the scale at which double counting appears, and ν.

### C1 learning curves (2026-12-05; `results/c1_learning_curves.md`; implemented and run by Codex, reviewed by Claude)

K1 rule (Amendment 5): novel-slice MAP monotone over 10 → 30 → 100%, ≥ 1.5× at 100%, and +0.2 or more, on ≥ 2 of 3 tasks.

| task | strict-novel MAP@12 × 100 (10% / 30% / 100%) | closing with data? |
|---|---|---|
| rel-hm | 0.10 / 0.14 / 0.14 | no (not monotone, +0.04) |
| rel-avito | 0.00 / 0.00 / 0.00 | no |
| rel-stack | 0.40 / 0.65 / 0.46 | no (not monotone) |

**K1 does not trigger (0 of 3).** The expectation held: more supervision improves the repeat slice (H&M 37.1 → 44.4,
Avito 27.5 → 29.8) and leaves the novel slice flat.

**But this result is weak evidence for the Gap claim, and must not be cited as strong evidence:**

1. **Candidate generation caps the novel slice by construction.** Only 8.6% (H&M), 0.01% (Avito) and 6.8% (Stack) of
   novel positives ever enter the reranker's candidate set. A reranker cannot rank what it never sees, so its novel MAP
   is flat whatever the training size. The flatness says more about candidate generation (repeat, co-items,
   popularity; none of it learned) than about whether the information exists.
2. **"100%" is not 100% on H&M.** The training pool was capped at 20,000 of 989,035 users for memory, so the curve covers
   2k to 20k users. The brief allowed up to 200,000.
3. **Stack is tiny** (258 test posts); its curve is noise-dominated.

**Consequence.** C1 as run shows that a standard candidate-then-rerank pipeline doesn't find new pairs with more
supervision. It doesn't show that the tables lack the information. The Gap claim needs **C1b**: a learning curve for a
model that scores the full catalogue (ID-GNN or a two-tower model), with the H&M training pool at its full size, on
Colab. Until then the paper states only the narrower result.

## Amendment 6 (2026-12-05, BEFORE any Tier C1 run): answers to the implementer's questions

1. **Splits.**
   - Bank: chronological. The first half of `bank-additional-full.csv` by row order (which is date order) gives the
     expert's history; the second half is the evaluation pool.
   - Hillstrom has no timestamps (one campaign). It uses the existing random `split_pool` as a **declared exception**:
     the expert's experience comes from other customers in the same campaign. Its results are reported separately and
     flagged.
   - Candidate attributes are all categorical source columns except: the outcome; Bank's `duration` (known leak), `month`
     and `day_of_week` (they encode time under a chronological split); Hillstrom's `segment` (the treatment
     assignment), `spend`, `visit` and `conversion`.
2. **Arms.** Exactly the brief: six experts (E1, E2, E4, E5, E0, E1sh), eleven methods, and the HIST, POP-SEG and RARE
   controls. Not run, because they were already retired or carry no information: E3/ν (P5, retired after Tiers A–B),
   E6/BO-R (P9, retired), P2(b) (identical model), BO-MMR (P11 failed; K2 is judged over BO, BO-D, BO-H, BO-MIX and FT).
   Label-equivalent value and random-effects pooling are computed by Claude from the per-draw rows, which must include
   L at every n.
3. **Point-in-time policy** (conservative: a column is allowed only if it is known when the entity is created or at
   the row's cutoff):
   - Trial: registration-time design fields only (phase, study type, allocation, intervention model, masking, primary
     purpose, number of arms, sponsor class, condition/intervention categories). **Excluded:** `enrollment`,
     `fdaaa801_violation`, and every results-bearing table (`outcome_analyses`, `outcomes`, `reported_event_totals`,
     `drop_withdrawals` and similar). Related tables without timestamps are allowed only if they are registration
     descriptors (conditions, interventions, sponsors, facilities, designs, eligibilities).
   - H&M: customer snapshot attributes (age, club status, news frequency, FN, Active) are allowed **with a caveat** in the
     md: the snapshot date is unknown. Postal code is excluded (too many levels). Aggregates come from transactions
     with `t_dat` ≤ the row's timestamp.
   - Stack: account creation date (as account age) is allowed. `Reputation` and other cumulative counters are excluded.
     Aggregates come from posts, comments, votes and badges with timestamps ≤ the cutoff.
   - Recurring entity IDs across windows are allowed. Labels come only from the test window, and features are computed
     at each test row's timestamp.
4. **Feature cap.** Rank columns by train-split variance *before* standardisation, keep the top 64, then standardise.
   The E2 dimension's encoding columns are always kept. If no hidden attribute qualifies, the dataset runs E2 and
   its controls only.
5. **Sampling and SE.** The 20,000 cap is the per-draw evaluation pool *including* the labelled entities (labels are
   drawn from it; evaluation is on the rest). For the paired SE, average the three expert draws within each label draw,
   then compute the SE across the ten label draws.

### Tier C1 (2026-12-05; `results/round5_tierC1.md` by Codex, `results/round5_tierC1_scoring.md` by Claude)

Four datasets scored (Stack had no eligible categorical attribute and ran L only).

| prediction | trial | hm | bank | hill |
|---|---|---|---|---|
| P3 (zero labels: BO ≥ +0.5, FT ≤ +0.1) | fails | fails | fails | fails |
| P4 (redundant fades, novel persists) | fails | holds | holds | holds |
| P6 (late fusion double-counts) | fails | fails | fails | fails |
| P7 (wrong expert: BO and GE wash out, PL doesn't) | fails | fails | holds | holds |
| K2 (all Bayesian methods within 0.1) | no | **triggers** | no | no |

**What real outcomes say:**

1. **Single-attribute experts are worth little once labels arrive.** The mechanical rule picked weak attributes
   (Cramér's V 0.02 to 0.16). BO's gain from a reliable expert on a hidden attribute is +0.20 to +0.40 at n = 0 and
   +0.05 or less by n = 20 on every dataset. H&M has almost no attainable lift (ceiling 1.21 at an 82% base rate), so
   K2 triggers there: the choice of method doesn't matter on a task with nothing to find.
2. **The placebo shows a lot of the zero-label gain isn't knowledge.** The useless (E0) and shuffled (E1sh) experts also
   "gain" at n = 0: trial +0.17 and +0.23, bank +0.09 and +0.11. This is the Tier B ranking effect: ranking by
   predictive probability makes the *spread* of beliefs matter. **Placebo-corrected zero-label value of a reliable
   hidden-attribute expert (E1 − E1sh, BO):** trial +0.10, bank +0.29, hill +0.12, hm 0.00. **From now on, expert
   value is reported net of the matched placebo.**
3. **Fake labels are the one robust failure on real data:** PL's harm from a wrong expert at n = 500 is 1.45 (bank) and
   0.65 (hill), while BO's is within ±0.05. That holds in all three tiers.
4. **Double counting never appears** (P6 fails everywhere). It is asymptotic and invisible at n ≤ 500.
5. **Label-free baselines can beat the expert at zero labels** (Hillstrom RARE +0.55 vs BO +0.20 for E1), and they collapse
   as labels arrive (−0.05 at n = 500). Same lesson as Bank in round 4.

**Consequence for the paper.** On real data with mechanically chosen, single-attribute simulated experts, the
Mechanism claim survives in its robustness form: learned trust never costs much, and fake labels and fixed offsets do.
It doesn't survive in its benefit form: the gain is small, short-lived and partly placebo. The benefit would need
experts who know something *strong* that the tables miss, which is the Existence question. Simulated experts
can't settle it. The lockbox run is postponed until the method changes (scoring net of placebo; possibly ranking by
the posterior mean), because spending it now would test a configuration we already know to revise.


## Amendment 7 (2026-12-06, BEFORE any Tier C1x run): red-team of Tier C1, past-outcome baselines, fair pseudo-labels

**Why (exploration findings, post hoc, from `results/round5_tierC1*` and a 3-draw local check; not predictions).**

1. **Ranking by predictive probability rewards uncertainty.** p = σ(m/√(1+πs²/8)), so when the mean logit m < 0 a
   larger variance s² raises p (and lowers it when m > 0). On Bank at n = 0, L ranked by p gives lift 3.58 /
   AUROC 0.760; ranked by its variance alone, the same; ranked by its posterior mean, 0.90 / 0.500. On Trial (base rate
   0.59, m > 0) L by p is *below* random (0.72 / 0.442). Part of every zero-label "gain" is this effect, which explains
   why shuffled experts gained in Tier C1.
2. **Bank's features explode in the test half.** `pdays` and `previous` are constant in the training half, so the
   train-based standardiser divides by 1 and test values reach 999 SDs; `euribor3m` reaches 83 SDs. The top 100 test
   clients by ‖h‖² convert at 64% (overall 18%): they are the 1,515 previously contacted clients. Bank's Tier C1 results,
   including PL's harm, were produced on these features.
3. **The registered pseudo-label baseline may be a strawman.** Its targets are expit(l) with l centred at 0, so every
   pseudo-label is near 0.5 whatever the base rate, and each of up to 20,000 unlabelled entities has weight 1. A fair
   practitioner would calibrate the targets and down-weight them.
4. **The labels-only baseline ignores the training split.** Simulated experts are compressed past outcomes, so the
   natural objection is "just train on past outcomes".

**Tier C1x design.** Datasets trial, bank, hill, hm. The same seeds, pools, label sets and expert draws as Tier C1
(10 label draws × 3 expert draws, n ∈ {0, 5, 20, 100, 500}). Experts E1, E1sh, E0, E4, E2.
- **Rankings:** every Bayesian method is scored twice: by predictive p (as registered) and by the posterior mean logit
  (evidence-weighted over mixture components). **Primary from now on: posterior-mean ranking** (it isolates what the
  expert changes; p mixes in uncertainty). Decided before the run.
- **Features:** "pool" standardisation (each draw's evaluation pool mean and SD, label-free, available at prediction
  time; zero-SD columns dropped; values clipped to ±10) is primary. "train" (registered) is rerun for L, BO and PL only,
  for comparison.
- **Past-outcome baselines** (fit once per dataset on the training split; H&M subsampled to 200,000 training rows):
  PAST-LR (Bayesian logistic, the L prior, train-standardised features clipped to ±10), PAST-GBM
  (HistGradientBoosting, max_iter 200, early stopping on a 10% training holdout, fixed seed). Both ignore the n new
  labels. PAST+L, PAST+BO and PAST+BO-MIX: L, BO and BO-MIX with PAST-LR's logit as a fixed offset and the
  intercept prior N(0, 1.5²), learning a residual from the n labels.
- **Pseudo-label family:** PL (registered), PL-cal (targets expit(intercept + l)), and PL-cal-λ for λ ∈ {10, 100, 1000},
  where λ is the *total* pseudo-label weight (per-entity weight λ/N_pool).

**Predictions** (point estimates decide; mean ranking and pool features unless stated):
- **C7.1** Under pool standardisation, Bank's L at n = 0 ranked by p falls by ≥ 1.0 lift from 3.58.
- **C7.2** The placebo-corrected zero-label expert value, BO(E1) − BO(E1sh) at n = 0, is larger under mean ranking than
  under p ranking on ≥ 3 of 4 datasets.
- **C7.3** Past data dominates the simulated expert: PAST+L ≥ BO(E1) in lift at every n on ≥ 3 of 4 datasets.
- **C7.4** An expert adds little on top of past data: PAST+BO(E1) − PAST+BO(E1sh) ≥ 0.1 at n = 0 on at most 1 of 4.
- **C7.5 (decides the robustness counterexample).** With the wrong expert E4 at n = 500, the *best* PL variant (the
  minimum harm over the five, chosen with hindsight) still harms by ≥ 0.3 lift relative to L on Bank and Hillstrom,
  while BO's harm is ≤ 0.1. **If C7.5 fails, "fake labels crowd out the data" is withdrawn as a strawman result.**
- **C7.6** With the good expert E1 at n ≥ 100, no PL variant beats BO by more than 0.1 on any dataset.

**Independent replication (separate implementer, blind to `fprior/inject.py`, `scripts/round5_tierC1.py` and the Tier C1
results; brief `docs/brief-codex-replicate-pl.md`).** On Bank with the registered features and PL, it counts as
reproduced if L at n = 0 by p is within ±0.5 of 3.58, PL − L with E4 at n = 500 is within ±0.5 of −1.45, and BO − L
with E4 at n = 500 is within ±0.15 of 0.

### Tier C1x and the blind replication (2026-12-06; `results/round5_tierC1x.md` and `results/replicate_pl_bank.md` by Codex; `results/round5_tierC1x_scoring.md` by Claude's pre-committed scorer)

| prediction | verdict | numbers |
|---|---|---|
| C7.1 fixed features remove most of Bank's zero-label "skill" | **holds** | L at n = 0 by p: 3.58 → 2.07 (by mean: 1.12) |
| C7.2 mean ranking reveals more expert content | **holds** 4/4 | BO(E1) − BO(E1sh) at n = 0, mean vs p: Bank +1.05 vs +0.44; Hillstrom +0.26 vs +0.13; Trial +0.12 vs +0.08; H&M +0.02 vs +0.01 |
| C7.3 past data dominates the simulated expert | **holds** 3/4 | PAST+L ≥ BO(E1) at every n on Trial, Hillstrom and H&M. On Bank, PAST fails at n ≤ 20 (−1.9 to −2.6): the earlier half doesn't transfer under Bank's period shift (PAST-LR raw lift 0.50) |
| C7.4 the expert adds little on top of past data | **holds** | PAST+BO(E1) − PAST+BO(E1sh) at n = 0: +0.03, −0.01, −0.06, −0.00 |
| C7.5 the best PL still harms ≥ 0.3 with a wrong expert at n = 500 | **fails** | best PL harm: Bank −0.03, Hillstrom −0.05 (PL-cal-10/100/1000); BO −0.02 on both |
| C7.6 no PL beats BO by > 0.1 with a good expert at n ≥ 100 | **fails** (one cell) | Hillstrom n = 100: +0.18 ± 0.09; every other cell ≤ +0.00 |
| Replication criterion (3 draws) | **partly fails** | L 3.58 (exact), BO reproduces; PL − L (E4, n = 500) −0.56 vs −1.45. Over 30 expert draws: mean −1.01, SD 0.96, 10–90% −2.69 to −0.26 |

**What this changes.**

1. **"Fake labels crowd out the data" is withdrawn as stated** (C7.5, as registered). Its large harm came from
   uncalibrated targets, full weight on every entity, Bank's exploded features, and which three experts happened to be
   drawn. Post hoc, from the C1x tables (mean ranking, pool features):
   - PL with a fixed weight λ is a fixed-trust method. A small λ is safe but helps only at n = 0. A large λ helps at
     n = 0 and harms with a wrong expert once labels arrive: Bank, n = 20, PL-cal-1000 harm 0.76, PL-cal 1.67.
   - No λ is good at every n, and λ can't be chosen without labels.
   - The defensible statement is narrower: fixed-trust injection must choose its trust before seeing data; learned
     trust (BO) keeps harm ≤ 0.22 at every n on all four datasets.
2. **On data without a shift, simulated experts add nothing beyond a model of past outcomes** (C7.3, C7.4). They are
   compressed past outcomes, so Tier C cannot speak to expert value at all. That is the Existence question.
3. **Under a period shift (Bank), coarse expert knowledge transferred and the detailed past model did not.**
   Exploration only: PAST-LR's failure involves the same exploded features.
4. **Every Tier C SE so far ignores variation across expert draws**, which the replication shows is large for PL (SD
   0.96) and small for BO (≤ 0.06 at n ≥ 20). Future runs use 30 expert draws and report the spread across experts.
5. **Zero-label gains from the PL family exceed BO's on Bank (+2.4 to +2.6 vs +1.07) and Hillstrom (+0.71 to +0.77 vs
   +0.44).** The mechanism (exploration, Bank): PL projects the expert's belief onto the features, which ranks entities
   within a segment (within-job AUROC 0.60–0.645). This motivates Amendment 8.

## Amendment 8 (2026-12-06, BEFORE any run): projected-expert injection (BO+proj)

**Origin (exploration, labelled as such).** Tier C1x and the replication show that pseudo-labels gain more than BO at
n = 0 because they regress the expert's belief onto the features: within-job AUROC 0.60–0.645 on Bank versus 0.5 for BO.
A 3 × 4-draw Bank check of the idea below gave n = 0 gains of +1.56 (BO +1.11, PL-cal +1.69) and no crowding out. This
amendment tests it properly. Simulated experts only: a **Mechanism-level** test.

**Method.** Ĥl = Hc (Hcᵀ Hc + I)⁻¹ Hcᵀ l, where Hc is the centred pool-standardised H of the draw (label-free) and the
ridge constant is fixed at 1 (not tuned). Ĥl is rescaled to l's SD.
- **BO+proj:** BO-D with the two columns [l, Ĥl], each with an independent trust prior N(0.5, 0.5²).
- **BO+proj-MIX:** a 50/50 evidence-weighted mixture of BO+proj and the same model with both trusts N(0, 0.1²).
- **PROJ (ablation):** BO with the single column Ĥl.

**Design.** Datasets Trial, Bank, Hillstrom. H&M is excluded because every method was within 0.03 of L in C1x (lift
ceiling 1.21). Pool features, posterior-mean ranking, the Tier C1 pools, label draws and seeds. **30 expert draws** × 10
label draws. n ∈ {0, 5, 20, 100, 500}. Experts E1, E1sh, E4, E0. Methods L, BO, BO-MIX, BO+proj, BO+proj-MIX, PROJ,
PL-cal-10, PL-cal-100, PL-cal-1000.

**Metrics** (per method and n; each expert draw's value first averaged over label draws):
- benefit B = mean[m(E1) − L];
- placebo-net benefit Bnet = mean[m(E1) − m(E1sh)];
- harm W = mean[L − m(E4)];
- tail harm W90 = 90th percentile of L − m(E4) across expert draws;
- spread across experts = SD of L − m(E4) across expert draws.

SEs are over the 30 expert draws.

**Predictions** (point estimates decide):
- **A8.1 (gain)** BO+proj's B at n = 0 ≥ BO's B + 0.2, on Bank and Hillstrom.
- **A8.2 (robustness kept)** BO+proj's W ≤ 0.15 at every n ≥ 20, on all three datasets.
- **A8.3 (the price, Le Cam)** BO+proj's W at n = 0 exceeds BO's W at n = 0 on at least one of Bank and Hillstrom.
- **A8.4 (not dominated)** For every dataset and n ∈ {5, 20, 100}, no PL-cal-λ has both B higher by > 0.05 and W lower
  by > 0.05 than BO+proj.
- **A8.5 (stability)** At n = 20, BO+proj's spread across experts is ≤ half of PL-cal-1000's, on Bank and Hillstrom.
- **A8.6 (both columns earn their place)** At n = 0, BO+proj's B ≥ max(BO's B, PROJ's B) − 0.05, on Bank and Hillstrom.

**Decision rule.** If A8.1 or A8.2 fails, BO+proj is not carried forward as a method.

### Amendment 8 (2026-12-06; `results/round5_proj.md` by Codex; `results/round5_proj_scoring.md` by Claude's pre-committed scorer)

| prediction | verdict | numbers |
|---|---|---|
| A8.1 BO+proj gains ≥ BO + 0.2 at n = 0 | **holds** | Bank +1.56 vs +1.10; Hillstrom +0.70 vs +0.42 |
| A8.2 BO+proj harm ≤ 0.15 at every n ≥ 20 | **fails** | Bank n = 20: 0.22 (BO 0.12) |
| A8.3 the n = 0 price exists | **holds** (barely) | Bank +0.02 vs −0.03; Hillstrom +0.04 vs −0.02 |
| A8.4 not dominated by PL-cal-λ | **fails** (one cell) | Hillstrom n = 20: PL-cal-100 B +0.27 / W −0.09 vs BO+proj +0.13 / +0.13 |
| A8.5 half the expert spread of PL-cal-1000 | **fails** | Bank 0.12 vs 0.12; Hillstrom 0.04 vs 0.10 |
| A8.6 both columns earn their place | **fails** | PROJ alone gains more at n = 0 (Bank 1.77, Hillstrom 0.75) |

**Decision (pre-registered): BO+proj is not carried forward.** It moved along the gain–harm frontier, not outward:
more gain at n ≤ 5 and more harm at n = 5–20 with a wrong expert. The 3 × 4-draw exploration that motivated it was
optimistic (harm at n = 20 of −0.14 there, +0.22 with 30 draws).

**Post hoc observation (hypothesis only, not a result).** Ranking by the posterior mean is invariant to the prior's
scale, so at n = 0 only the *direction* of the injected mean matters. Strength matters only once labels arrive.
PL-cal-10 (a calibrated pseudo-label direction with total weight 10) gains +2.59 on Bank at n = 0, with harm ≤ 0.11 at
every n. Its benefit is gone by n = 5. The design question therefore splits into the direction (what to inject) and
the trust (how fast to yield to labels). Small-weight PL's n = 0 direction is approximately H Hᵀ(t − p₀), a
feature-similarity smoother of the expert's belief. Testing this needs its own registration.
