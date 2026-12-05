# The price of trust: novelty check, failure modes in our data, and algorithm design (2026-12-05)

Companion to `docs/injection-theory.md` and `results/round5_preregistration.md`.

## 1. Novelty check: has the "price of trust" frontier been done?

**Short answer: the basic version, yes, many times. Three extensions look open.**

The question was: at a fixed label budget, how much can a method gain from a good expert while losing only a
little to a bad one?

| Prior work | What it proves | How close to us |
|---|---|---|
| Hodges & Lehmann (1952), restricted Bayes | Minimise Bayes risk under an informative prior subject to a cap on worst-case frequentist risk | The frontier itself, for parametric estimation |
| Bickel (1983), "Minimax estimation of the mean of a normal distribution subject to doing well at a point" | Exact trade-off for a normal mean: best risk at a guessed point subject to a bound everywhere else | **The Gaussian price-of-trust frontier, solved** |
| Armstrong, Kline & Sun (Econometrica 2025), "Adapting to misspecification" | Shrinkage toward a restricted estimator that minimises worst-case *adaptation regret* without knowing the size of the bias | Learned trust with a minimax-regret guarantee |
| Bhattacharyya, Choo, John & Gouleakis (ICML 2025), "Learning multivariate Gaussians with imperfect advice" | Test whether the advice is good, then use it. Sample savings that grow with advice quality; near-optimal trade-off | Learning with an expert, sample-complexity version |
| Li, Cai & Li (JRSSB 2021), Trans-Lasso | Minimax rates for transfer from a biased source; adaptive when the informative sources are unknown | Expert = biased source |
| Angelopoulos et al. (2023), PPI++ | Few labels plus model predictions on unlabelled data; a data-tuned weight λ ("power tuning") never does worse than ignoring the predictions, asymptotically | Learned trust in predictions, but for *inference on a mean*, not ranking |
| Clinical-trial borrowing: power and commensurate priors, robust mixture priors; restricted-Bayes borrowing (arXiv 2211.16973) | Trust in historical data with a cap on type-I error inflation | Same trade-off, applied |
| Learning-augmented algorithms (Lykouris & Vassilvitskii 2018; robustness–consistency frontiers, arXiv 2010.11443; brittleness, arXiv 2501.12770) | Pareto frontiers for online algorithms given predictions | The vocabulary, not the statistics |

**So a theorem of the form "Gaussian estimation with a point guess has a frontier, and Bayes rules attain it" is
not a contribution.** Every assumption those results share is one our setting breaks:

1. **The advice chooses the data.** In all of the above, samples are drawn independently of the advice. A founder or
   expert *decides whom to contact*, so a wrong belief about a segment they avoid is never tested
   (`docs/theory-h4.md`, P1). The frontier is then about the *joint* choice of trust and exploration, and a wrong
   expert's harm need not shrink with n. **Open as far as found.**
2. **The advice overlaps with the features.** Existing results have one parameter and one guess. Here the expert
   competes with a relational representation H that may already know part of what the expert knows
   (`injection-theory.md` §3). The frontier should depend on the overlap ν_n: a wrong *redundant* expert is cheap,
   because the features correct it, while a wrong *novel* expert is expensive. **Open as far as found.**
3. **The loss is top-k selection, not squared error.** Our metric is lift@k. Frontiers for selection losses
   (which k entities to contact) look unstudied with advice. **Probably open; needs a deeper search in
   ranking-and-selection and multiple-testing literature before any claim.**

Search coverage: four extended web searches plus four targeted ones. Not covered yet: Bayesian ranking-and-selection
(Gupta-style), multiple testing with prior weights (weighted Benjamini–Hochberg, which is close to point 3), and
empirical-Bayes top-k. Those must be checked before point 3 is claimed.

## 2. What our own data says about the current algorithm

CPR-LP's gain from a perfect founder (ρ = 1) against its harm from an anti-correlated one (ρ = −0.5), relative to
labels-only, lift@100 (`results/real_bank.md`, `results/real_hillstrom_v01.md`, 30 seeds):

| n (customers found) | Bank gain | Bank harm | Hillstrom gain | Hillstrom harm |
|---|---|---|---|---|
| 0 | +2.45 | −0.12 | +0.33 | **−0.40** |
| 1 | +1.20 | −0.07 | +0.06 | −0.08 |
| 5 | +0.73 | +0.01 | +0.13 | **−0.20 ± 0.07** |
| 10 | +0.84 | +0.02 | +0.20 | −0.07 |
| 20 | +0.71 | −0.15 | +0.11 | −0.03 |
| 50 | +0.53 | +0.11 | +0.08 | −0.07 |

And in the relational simulator (`results/rel_cprlp.md`, cpr_lp_rel minus labels_only_rel, ρ = 0, a useless expert):
−0.18 at n = 20 and −0.16 at n = 50.

**Failure modes this shows:**

- **F1. The trust prior ignores how much the expert *could* help.** On Bank a perfect expert is worth +2.45 and a
  wrong one costs ≤ 0.15, a great trade. On Hillstrom a perfect expert is worth only +0.1 to +0.3 (segments carry little
  signal), yet a wrong one costs up to 0.40, which is *more* than the best case gains. The same fixed trust prior
  (mean 0.5, sd 0.5) sits at a sensible point of Bank's frontier and a bad point of Hillstrom's. The minimax-regret
  lens (Armstrong et al.; Bickel) says the right amount of trust should **shrink when the attainable gain is small**.
  That gain is computable from the segment structure *before any outcome is seen* (§3, idea A).
- **F2. Wrongness is hard to detect when the signal is weak.** At n = 5 on Hillstrom the labels cannot tell
  "expert wrong" from "noise", so the posterior over trust b stays near its prior. This is Le Cam's two-point
  situation, and part of it is unavoidable. The question is whether we sit on the frontier or inside it.
- **F3. Self-selected labels keep a useless expert's harm alive.** In the relational simulator the harm from a ρ = 0
  expert does not shrink from n = 20 to n = 50 (−0.18, −0.16). Outreach is steered by the expert's beliefs
  (exposure α = 2), so the labels pile up in the expert's favourite segments. That's failure mode 1 above, seen in
  our own data.
- **F4. At zero labels any trusting method loses to a wrong expert** (Hillstrom −0.40, Bank −0.12). This can't be
  avoided (Corollary 1.2 in `injection-theory.md`): it's the price of being able to gain +2.45 on Bank. Report it,
  don't hide it.
- **F5. Plug-in hyperparameters fail at tiny n.** Seen before: choosing ω by maximum evidence lost badly at
  n = 1 (`scripts/diag_oracle.py`); averaging over the grid fixed it. Any new trust parameter must be integrated out,
  not plugged in.
- **F6. A learned population prior can encode spurious structure.** PC-RFM's rare-category preference
  (`results/diag_bank_nolabel.md`) and its +0.3 "placebo" gain (`results/placebo_bank.md`) are both things the learner
  brings, not trust. Round 5 avoids this by using one solver for every injection method.

## 3. Algorithm improvements

Every design below keeps the core problem convex. The log-posterior of Bayesian logistic regression with Gaussian
priors is strictly concave, so Newton/IRLS reaches the global MAP in a handful of steps, and the Laplace
approximation gives the evidence used to weigh models. Non-convex pieces (mixtures, hyperparameters) are handled by
solving a few convex problems and **averaging by evidence**, never by plugging in an argmax (F5).

### A. Minimax-regret trust prior (fixes F1). The main algorithmic contribution

Choose the trust prior θ = (μ_b, s_b) per problem, not globally, by solving

  θ* = argmin_θ max_{ρ ∈ [−0.5, 1]} [R(θ; ρ, S) − R(oracle; ρ, S)] / R(oracle; ρ, S),

where R is the exact risk of `injection-theory.md` §2, evaluated under a Gaussian surrogate built from the
problem's own segment structure, features H and planned label set S.

- **Why it can be done before seeing outcomes:** with a Gaussian likelihood the posterior covariance doesn't depend on y.
  R(θ; ρ, S) therefore depends only on the design (segments, H, S) and on the hypothetical ρ, so the whole optimisation
  is label-free.
- **Shape of the problem:** the inner max is one-dimensional (ρ), so it is solved by a dense grid. The outer problem is
  two-dimensional, solved by grid, then Nelder–Mead.
- **Cost:** each R evaluation is one d×d solve in weight space, so the whole thing takes seconds.
- **What it predicts:** a domain like Hillstrom, where a perfect expert gains little, gets a lower μ_b and smaller harm;
  Bank keeps roughly the current trust.
- **Difference from Armstrong et al.:** they adapt shrinkage to an unknown bias in a parametric estimator. This
  calibrates *trust in an expert* inside a kernel model, with the overlap ν entering through R.

### B. Robust mixture trust: "test, then trust" (fixes F2, softly)

Replace b ~ N(μ_b, s_b²) with a two-component prior: b ~ w·N(μ_b, s_b²) + (1 − w)·N(0, s_0²).

- The posterior weight on "expert informative" is updated by the Bayes factor between the two components.
- This is a smooth version of Bhattacharyya et al.'s test-then-use and of the robust mixture priors used in clinical
  borrowing.
- **Optimisation:** the posterior is a two-component mixture. Fit each component as its own convex problem, then
  combine them with their Laplace evidences. Exact under Laplace, still convex per piece.
- **Expected effect:** faster washout once the labels clearly conflict with the expert. It can't beat the two-point
  lower bound at n = 5 on Hillstrom; A is what moves along the frontier there.

### C. Hierarchical per-dimension trust (makes `injection-theory.md` §6 cheaper)

b_j = b̄ + δ_j, with b̄ ~ N(μ_b, s_b²) and δ_j ~ N(0, τ²).

- τ is integrated over a grid by evidence. τ → 0 recovers global trust (BO); large τ recovers independent BO-D.
- **Expected effect:** this should remove BO-D's small-n cost (the crossover in P8) while keeping its large-n gain.
  The model is still Gaussian in (b̄, δ), so everything stays in closed form.

### D. Constraint injection with learned slack (makes GE an honest competitor)

GE as posterior regularisation is solved in its convex dual:

  min_λ  log Z(λ) − λᵀc + (τ²/2)‖λ‖²,

one dual variable per segment constraint, solved with L-BFGS.

- **Gaussian equivalence (to prove):** if τ is integrated by evidence instead of fixed, GE becomes a hierarchical model
  equivalent to segment random effects centred on the expert. That would put GE and BO in one family, differing only in
  where the trust parameter lives.

### E. Exploration as part of the trust decision (fixes F3; needs selection, so round 6)

Give a fraction η of contacts to stratified exploration of the segments the expert disfavours.

- `theory-h4.md` P3 proves consistency for any η > 0.
- The new piece is choosing η by the same minimax-regret programme as A, with the outreach policy inside R.
- This is where open point 1 of §1 (advice that chooses the data) becomes a theorem: the joint frontier over trust and
  exploration.

## 4. Candidate theory contributions, re-ranked after the novelty check

1. **Frontier under overlap** (open point 2). The price-of-trust frontier as a function of ν_n: wrong redundant experts
   are cheap, wrong novel experts are expensive. It extends the rank-one learning-curve analysis in `injection-theory.md`
   §3 and connects directly to algorithm A. *Tractable: Gaussian, linear algebra.*
2. **Joint trust–exploration frontier when the advice selects the data** (open point 1). Builds on `theory-h4.md`.
   *Harder; the most novel; ties to the founder story.*
3. **Selection-loss frontier** (open point 3). Only after the ranking-and-selection literature check.

The plain Gaussian frontier (Bickel 1983) is cited as background, not claimed.

## Sources checked

- Hodges & Lehmann 1952 and the restricted-Bayes borrowing paper: https://arxiv.org/pdf/2211.16973
- Bickel 1983 (described in Doksum & Ritov's retrospective): https://public.websites.umich.edu/~yritov/DoksumRitovOurStepsInTheBickelsWay.pdf
- Armstrong, Kline & Sun 2025: https://arxiv.org/html/2305.14265
- Bhattacharyya et al. 2025: https://arxiv.org/abs/2411.12700
- Li, Cai & Li 2021: https://arxiv.org/abs/2006.10593
- PPI++: https://arxiv.org/abs/2311.01453
- Learning-augmented frontiers: https://arxiv.org/pdf/2010.11443, https://arxiv.org/pdf/2501.12770
- Not yet verified against source: Schmidli et al. 2014 (robust mixture priors), Lykouris & Vassilvitskii 2018.
