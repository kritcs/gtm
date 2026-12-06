# Evaluation protocol: testing "experts fill the gap" honestly and generalisably (2026-12-05)

Companions: `docs/injection-theory.md` (theory), `docs/price-of-trust.md` (novelty, failure modes, algorithms),
`results/round5_preregistration.md` (predictions).

## The claim, split into three that need different evidence

Peem's framing (2026-12-05): even when relational models predict benchmark labels or graph structure well, that
doesn't give good *new* recommendations, because part of what decides new outcomes is not in the tables. Experts
hold some of it.

That is four separate claims (C4 added by Peem the same day). Mixing them is the main way this research could fool itself.

| Claim | Statement | Evidence it needs | Evidence it can't use |
|---|---|---|---|
| **C1. The gap exists** | On novel outcomes (new customer–item pairs, cold-start entities, new categories), the best available relational models do no better than simple baselines, *and more data of the same kind doesn't fix it* | Real benchmarks, sliced by novelty, with learning curves | Simulated data |
| **C2. The mechanism works** | *If* an expert holds information with reliability ρ and overlap ν with the tables, injection method M recovers a predictable share of it, and fails in predictable ways | Simulated experts on simulated and real outcomes (round 5) | Nothing beyond that conditional; it says nothing about whether such experts exist |
| **C4. Robustness: the prior doesn't crowd out the data** | With learned trust, the model keeps learning from the graph and tables, discounts a wrong or useless expert as outcomes arrive, and loses little when the expert is wrong | Wrong, useless and placebo experts on simulated and real outcomes; a crowding-out measure comparing the feature part of the fit with and without injection | Results from right experts only |
| **C3. Such experts exist** | Real experts' (or LLMs') beliefs carry information about novel outcomes beyond the tables | Real beliefs, elicited before the outcomes, scored on outcomes the belief-holder could not have seen | Simulated experts. Any belief built from the outcomes is circular |

**Honesty rule:** the paper states each claim only at the level its evidence supports. Simulated experts are built
from held-out outcomes, so round 5 proves C2 only. The paper must never write "experts improve recommendations"
on the strength of C2.

## C1: is the gap in the data or in the model?

**Already shown** (`results/idgnn_slices.md`, `audit_relbench.md`, `idgnn_ext_scoring.md`):

- **rel-hm:** ID-GNN's novel-pair MAP is 0.00, below recent popularity (0.58). 99.8% of its hits are repeat purchases.
- **rel-avito:** novel-slice MAP is 0.000 for every heuristic.
- **rel-stack** is mixed:
  - post-post-related: novel 3.28 vs overall 10.89.
  - **user-post-comment is a counterexample**: novel 9.50 vs overall 13.38. Our "novel" definition there was too
    narrow, but it shows the gap isn't universal and must be reported as such.

**Not yet shown, and needed: is it data or model?** Two alternative explanations must be ruled out:

1. **"The model is too weak."** Test: the novel slice under ≥ 2 model families, a GNN (ID-GNN or RelGNN) and a
   feature-based GBDT with RelBench-style aggregates, plus published numbers for the strongest model where they
   exist. If a stronger family gets real novel-slice signal, the gap is architectural, not informational.
2. **"There isn't enough data yet."** Test: **learning curves.** Train on 10%, 30% and 100% of the history (by
   entity subsampling, same time split) and track the novel slice.
   - If novel-slice performance stays flat near popularity while the repeat slice improves, more of the same data
     doesn't help. That supports an information gap.
   - If it rises steadily, the gap is about sample size. Our story then becomes the l_∥ story (experts save labels),
     not l_⊥.

**What C1 can honestly conclude:** "Not extracted by any model we tested, and not improving with more data of the
same kind." Never "the information is absent": a better model might find it. That caveat goes in the paper.

**Forking-path defence for slice definitions:** "novel" gets three pre-declared definitions:
- strict: no prior (u, i) interaction and i not among u's top-20 co-items;
- entity-level: the user had no interaction before the cutoff;
- category-level: the item belongs to a category the user never touched.

All three are reported on every dataset, whatever they show. The rel-stack lesson: one definition can mislead.

## C2: the mechanism (round 5), with the controls we learned we need

The design is in `round5_preregistration.md`. Controls added here, each motivated by something that already went
wrong once:

| Control | Why | Lesson from |
|---|---|---|
| **One solver for every method** | Otherwise "method A beats B" can be learner quality, not injection | PC-RFM's +0.3 placebo gain (`placebo_bank.md`) |
| **Shuffled-belief placebo for every method** | Same beliefs, shuffled across segments: any gain is not knowledge | same |
| **"History as a feature" baseline** | The simulated expert's beliefs are historical segment rates. A fair baseline gets those rates as a column, or the expert's gain is just history the baseline was denied. For E2 (redundant) this is the point; for E1 it is excluded by design and said so | New in this round |
| **Label-free trivial baselines** (popularity, rarest-segment-first) | A belief-free rule can look like knowledge | Bank's rarest-first rule reaches lift 3.06 (`diag_bank_nolabel.md`) |
| **Hyperparameters frozen before running, no per-dataset tuning** | Any adaptivity must come from the algorithm itself (e.g. minimax-regret trust), not from us | General |
| **Hidden-attribute experts (E1) declared per dataset in advance** | The choice of which column to hide is a forking path | New |

**Hidden-attribute rule (declared now):** per dataset, hide the single entity-level categorical attribute with the
largest univariate association with the training-period outcome among attributes with 3–20 categories. If no
attribute qualifies, the dataset contributes to E2–E6 only. The rule is mechanical, so we don't pick the column that
makes us look good.

## C3: do real experts hold information outside the tables?

Three tests, from cheapest to strongest. Each scores **only the part of the belief the tables can't explain**.

**The measurement (same for all three):**

1. Regress the expert's belief l on the representation H across entities. R² is the share of the belief that is
   redundant (l_∥). The residual is l_⊥.
2. Test whether l_⊥ predicts outcomes *beyond* the best labels-only model: incremental lift of BO using l_⊥ alone,
   paired over seeds, against a shuffled-l_⊥ placebo.
3. C3 holds for that expert source if l_⊥ has incremental value. This makes "fills the gap" a measured quantity
   instead of a story.

**The three tests:**

- **(a) LLM-as-expert, uncontamination by date.** An LLM writes segment beliefs from information dated before its
  training cutoff. Outcomes are scored only if they happened *after* that cutoff: SBIR awards after the cutoff, via
  our existing SBIR pipeline (`docs/sbir-pipeline.md`).
  - Cheap and reproducible. It tests "knowledge not in the tables" without human recruitment.
  - Caveat: an LLM is not a human expert, so this supports C3 for LLM priors only.
  - Needs Peem's OK before sending any data to an external API.
- **(b) Retrospective domain experts** on public historical outcomes, e.g. clinicians on trial outcomes.
  - Risk: hindsight. Only usable for outcomes the experts can't have seen. Lower priority.
- **(c) Prospective founder/expert cohort** (`docs/cohort/`).
  - The gold standard: beliefs frozen before outreach.
  - Small (40–50 companies; power in `results/cohort_power.md`). Needs IRB.

## Generalisation: how we keep this from being a rabbit hole

1. **Declared dataset panel, with a lockbox.**
   - *Development:* rel-hm/user-churn, rel-trial/study-outcome, rel-stack/user-engagement, UCI Bank, Hillstrom.
   - *Lockbox* (never loaded until the final run; code frozen at a git tag first): rel-amazon/user-churn,
     rel-f1/driver-top3.
   - Lockbox results are reported whatever they show. A method or theory that only works on data we've looked at is
     a rabbit hole; the lockbox is how we find out.
2. **One effect measure across datasets: label-equivalent value.** For each (expert, n): how many extra labels would
   labels-only need to match the method's lift? Interpolated on the labels-only learning curve; capped at the largest
   n we run, and reported as "≥ cap" beyond it. It's interpretable ("this expert is worth 40 labels") and comparable
   across domains, unlike raw lift.
3. **Meta-analysis, not a vote count.** Random-effects pooling across datasets, reporting:
   - the pooled effect;
   - heterogeneity τ;
   - **an 80% prediction interval for a new dataset**.

   "Generalises" means that prediction interval excludes zero. Winning on 4 of 5 datasets doesn't count.
4. **The theory must predict new data.** Before the lockbox run, the Tier A theory (ν_n, exact risk, the crossover n*)
   is used to *predict* each lockbox cell's effect, and the predictions are committed. Scored by rank correlation
   with observed effects. A theory that predicts unseen datasets is generalisable knowledge; a list of per-dataset wins
   isn't.
5. **Time-boxed phases with kill criteria** (below). Each has a pre-stated result that makes us stop or reframe.

## Kill criteria (decided now)

- **K1 (C1 learning curves).** If the novel slice rises steadily with data on ≥ 2 of the 3 RelBench development tasks,
  the information-gap framing is dropped. The paper becomes "experts save labels" (l_∥ only).
- **K2 (round 5 Tier C).** If every Bayesian injection method (BO, BO-D, BO-H, BO-MIX, BO-MMR, FT) is within 0.1 lift
  of the others in every cell, the method-comparison contribution is dropped; theory plus audit remain.
- **K3 (C3a).** If the LLM's l_⊥ has no incremental value on uncontaminated outcomes, the existence claim rests only
  on the cohort and is not made in paper 1.
- **K4 (lockbox).** If the pooled prediction interval for BO-MMR's gain includes zero on the lockbox, the main method
  claim is downgraded to "helps on the development panel", and said so.

## The algorithm under test (final form, if round 5 supports each piece)

**Inputs:**
- frozen relational representation H (N × d), from self-supervised or other-task training, never trained on the
  target task's labels beyond the n given;
- expert beliefs per dimension l⁽¹⁾…l⁽ᴰ⁾;
- n labels.

**Model:**

  logit p_v = a + Σ_j b_j l⁽ʲ⁾_v + h_vᵀβ,
  b_j = b̄ + δ_j,  δ_j ~ N(0, τ²),  b̄ ~ w·N(μ*, s*²) + (1 − w)·N(0, s_0²),  β ~ N(0, Σ_β).

**Steps:**

1. **Calibrate the trust prior (μ*, s*) without labels:** the minimax-regret programme of `price-of-trust.md` §3A.
   It uses H, the segment structure and the planned label count only.
2. **Fit:** for each component of the mixture and each τ on a small grid, solve the MAP by Newton/IRLS. The problem
   is strictly concave, so this gives a global optimum in ~10 iterations, each O(N d'² + d'³) with d' = 1 + D + d.
3. **Combine:** weight the fits by their Laplace evidence (never plug in the argmax). Rank by posterior expected p.
4. **Report to the expert:** the posterior over each b_j, e.g. "your industry beliefs are confirmed (b ≈ 0.9); your
   size beliefs conflict with the data (P(b < 0) = 0.8)". This interpretable output gets its own test: AUROC for
   detecting the wrong dimension in E5.
5. **Optional relational kernel without leaving weight space:** a graph kernel Σ_i g(λ_i) u_i u_iᵀ, truncated to the top m
   Laplacian eigenvectors, is just m more columns of H with prior variances g(λ_i). So the relational-belief injection
   (§8) reuses the same solver.

**Not in this algorithm yet:** exploration under self-selected labels (`price-of-trust.md` §3E, round 6) and amortised
PC-RFM (only if a cell shows a gap of more than 0.3 lift between BO and the oracle).

## Order of work

1. Solver plus Tier A (theory checks P1, P14). Local, minutes.
2. C1 learning curves on the three RelBench development tasks. Colab for the GNN; GBDT local.
3. Round 5, Tiers B and C on the development panel.
4. Freeze the code, commit theory-based predictions for the lockbox, then run the lockbox once.
5. C3a (needs Peem's OK on the API), then the cohort (IRB).

## C4: robustness and crowding out (added 2026-12-05)

Evidence so far (rounds 3–5):
- Learned trust (BO) loses at most about 0.05 lift to a wrong expert at n = 500 on real outcomes (Bank, Hillstrom), and
  *gains* in simulation once the sign of trust is learned.
- Pseudo-labels lose up to 1.45 lift (Bank) and suppress feature learning even with a right expert. Fixed offsets and
  late fusion never wash out.
- Mixture trust halves wrong- and useless-expert harm in simulation.

**Still to add: a direct crowding-out measure.** Split each method's fitted logit into the expert part and the feature
part (h_vᵀβ̂). Then measure how well the feature part alone ranks outcomes, compared with the labels-only model's at
the same n, using the matched-placebo experts. Robustness means the feature part is not worse. This separates "the
model still learns from the data" from "the expert happened to be right". To be pre-registered before it is run.
