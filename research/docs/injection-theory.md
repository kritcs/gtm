# Theory: where and how to inject an expert prior into a relational predictor (draft, 2026-12-05)

**Scope change (Peem, 2026-12-05).** Founders are the motivating case, not the scope. The object of study is
*any* expert's intuition, injected as **one signal inside a relational (RDL) predictor**, next to everything the
model learns from the tables. The research core is the injection mechanism: where the prior enters, how trust in
it is learned, and how each choice fails.

Status markers: **[proven]** means a short derivation is given here; **[checked]** means it was verified
numerically (script named); **[conjecture]** means it is stated to be tested, not proven.

---

## 0. Setup

- Entities v = 1..N (customers, trials, accounts). Latent logit f ∈ ℝᴺ; outcome y_v ~ Bernoulli(σ(f_v)).
- **Relational representation.** The RDL model (GNN embeddings, or aggregated features as in RelBench's LightGBM
  baseline) gives H ∈ ℝ^{N×d}. A Bayesian head on H, f = Hβ + r with β ~ N(0, Σ_β) and r ~ N(0, σ_r² I), is
  the Gaussian process with kernel **K_H = H Σ_β Hᵀ + σ_r² I**. K_H is the relational model's prior over functions.
- **Expert.** Beliefs are stated over D interpretable dimensions (industry, size; trial phase, condition), so
  l = Σ_{j=1..D} l⁽ʲ⁾, with l⁽ʲ⁾ = Z_j λ_j, where Z_j ∈ {0,1}^{N×K_j} is membership in dimension j's
  categories and λ_j are the stated logits. (The elicitation form, `docs/cohort/elicitation-form.md`, already
  collects beliefs this way.)
- **Labels.** n labelled entities S ⊂ {1..N}. For the theory: Gaussian proxy y_S = f_S + ε, ε ~ N(0, σ²I).
  For experiments: Bernoulli likelihood with a Laplace approximation.
- **Notation.** Posterior gain G = K_{·S}(K_SS + σ²I)⁻¹. Selector E_S ∈ ℝ^{n×N}. B = I − G E_S.

## 1. Every injection is a choice of (prior mean, prior covariance, pseudo-likelihood) [proven]

| Method | Prior mean m | Prior covariance K | Pseudo-likelihood | Trust learned? |
|---|---|---|---|---|
| L: labels only | 0 | K_H | none | n/a |
| FT: belief as an input feature, weight w ~ N(0, s²) | 0 | K_H + s² l lᵀ | none | yes, sign-agnostic |
| BO: Bayesian offset, f = a + b·l + Hβ + r, (a,b) ~ N((0, μ_b), diag(s_a², s_b²)) | μ_b l | K_H + s_a² 11ᵀ + s_b² l lᵀ | none | yes, centred on μ_b |
| BO-D: per-dimension trust, b_j ~ N(μ_b, s_b²) | μ_b l | K_H + s_a² 11ᵀ + s_b² Σ_j l⁽ʲ⁾l⁽ʲ⁾ᵀ | none | yes, one per dimension |
| FX: fixed offset (trust = 1, no learning) | l | K_H | none | no |
| LF: late fusion, f̂ = f̂_L + β l | not Bayesian: adds β l after fitting L | — | — | no |
| GE: segment-mean constraint (generalised expectation) | 0 | K_H | K pseudo-observations: mean of f over segment k = λ_k, noise τ² | no (fixed τ) |
| PL: pseudo-labels on all entities | 0 | K_H | N pseudo-observations f_v = l_v, noise σ²/w | no (fixed w) |
| KI: kernel injection ("relation r carries signal") | 0 | K_H + s_r² K_r, with K_r a graph kernel on relation r | none | s_r by evidence |

*Derivation.* FT: f = Hβ + w l + r with w independent of β and r, so Cov f = K_H + s² l lᵀ. BO is the same with
a non-zero mean for b plus a random intercept. GE and PL are Gaussian pseudo-data, which is how posterior
regularisation reduces in the Gaussian case (the KL projection onto a linear-moment constraint is a Gaussian
conditioning). ∎

**Corollary 1.1 (FT ≡ zero-mean BO).** FT and BO with μ_b = 0 have identical posteriors. So any difference between
"belief as a feature" and "belief as an offset" in a neural network comes from **optimisation** (initialisation,
early stopping, SGD implicit bias), not from the model. Round 5 tests this directly (P2).

**Corollary 1.2 (zero labels).** At n = 0, FT and zero-mean BO predict f̂ = 0: they cannot use a belief they have
not yet seen confirmed. Only a prior *mean* on trust (μ_b > 0, "experts are usually somewhat right") uses the
belief before any outcome arrives. The value of μ_b is a statement about the *population of experts*. That is exactly
what PC-RFM learns from simulated experts, and what an empirical-Bayes fit across experts would estimate.

## 2. Exact risk under a misspecified prior [proven, checked]

Let the truth be drawn from f ~ N(m*, K*) and the method use (m, K). The posterior mean f̂ = (I − G E_S)m + G y is
linear in y, so the expected squared error is exact:

  R(m, K; S) = (1/N) [ ‖B(m − m*)‖² + tr(B K* Bᵀ) + σ² tr(G Gᵀ) ],  B = I − G E_S.

The first term is bias from a wrong prior mean (a wrong expert), the second is the truth's spread that the prior
fails to explain, and the third is label noise. Every claim below is a statement about how these terms behave.
Checked against 300-draw Monte Carlo for BO (`scripts/theory_injection_check.py`): agreement within 2 MC standard errors
in all 12 cells.

## 3. Redundant versus novel experts: two regimes [proven for the limits; statistic checked]

Decompose l = l_∥ + l_⊥, where l_∥ ∈ col(H) (the relational model can already express it) and l_⊥ ⟂ col(H)
(it cannot). Suppose the truth contains c·l.

**Proposition 3.1.** As n → ∞ with labels covering the population,
- the gain from l_∥ goes to 0: L learns β, and Hβ̂ → P_H f*. Along l_∥ the expert only saves estimating one direction
  out of d, so the gain is O(d/n);
- the gain from l_⊥ does **not** vanish. L can only reach l_⊥ through the residual r, which is learned only at
  labelled entities. For unlabelled entities L's error along l_⊥ stays ≈ c²‖l_⊥‖²/N, while BO learns the
  scalar b at rate O(1/n) and removes that error.

*Sketch.* L's posterior mean lies in col(H) + span{K_H e_i : i ∈ S}. For unlabelled v the second part is
σ_r² e_v-local, so it carries nothing to v. BO adds one global regressor l whose coefficient is identified from
labels anywhere. ∎

Numerical check (Tier A, d = 10, N = 400): at n = 350, L − BO risk is 0.001 (redundant), 0.43 (θ = π/4) and
0.86 (novel). At n = 5 the gains are 0.42, 0.76 and 0.91: **a redundant expert still helps at small n**, because
it picks the right direction inside the feature span.

**A value-of-expert statistic that needs no outcomes (corrected 2026-12-05, before any run).** The labels-only
posterior mean is linear in y: f̂_L = G_L y_S. Suppose the truth contains a signal along l, f* ⊃ c·l. Then the share of
that signal the labels-only model recovers on the unlabelled entities U is

  κ_n(l) = l_Uᵀ (G_L l_S)_U / l_Uᵀ l_U,  and we define  ν_n(l) = 1 − κ_n(l),

the **unlearnable fraction** of the expert's direction. G_L depends only on the positions S, not on y, so ν_n can be
computed **before contacting anyone**.
- Redundant l: κ_n → 1 as n grows, so ν_n → 0.
- Novel l: the labels-only model can only reach it through the residual at labelled points, so κ_n ≈ 0 and ν_n ≈ 1.
- At n = 0, ν_0 = 1 for every expert.

For a reliable expert the gain should increase with ν_n **[conjecture; tested in P5]**.

*Correction note.* The first draft defined ν through the labels-only posterior *variance* along l and claimed a
Sherman–Morrison proof. That was wrong: the posterior variance along a novel direction is small (the prior thinks
such functions unlikely, variance ≈ σ_r²), which contradicts §3's own limits. What matters is how much of a *true*
signal along l the labels-only estimator recovers, which is the gain-matrix quantity above. No proof is claimed.

ν_n can be computed before contacting anyone: it says how much an expert can add on top of the tables, given where
the labels will be. If it holds up on real data (P5), it is a practical tool in its own right: "your intuition
about X is already in the data; your intuition about Y is not."

## 4. Late fusion double-counts [proven]

Late fusion adds the expert to a model trained without it: f̂_LF = f̂_L + β l. As n → ∞, f̂_L → P_H f*.
If f* = f_H + c l, then P_H f* already contains c·l_∥, so f̂_LF → P_H f* + β l_∥ + β l_⊥.
The β l_∥ term is **counted twice and never washes out**. Ranking is scale-free, so the harm shows up only when f* has
components that are not proportional to l, which is always true in practice. BO is consistent: its posterior over
(b, β) concentrates on the truth and identifies the split between l and H (identifiable whenever l_⊥ ≠ 0;
when l_⊥ = 0 the split is not identified, but the prediction is still correct).

## 5. Washout rates: which injections recover from a wrong expert [proven, Gaussian case]

Along any direction the labels inform, a Bayesian prior mean's influence decays like
σ²/(σ² + n·s_eff²) = O(1/n). For each method:

- **BO / FT:** O(1/n). A wrong expert's harm → 0.
- **GE** (K segment-mean pseudo-observations with fixed τ²): per segment, influence ≈ τ⁻²/(τ⁻² + n_k/σ̄²) = O(1/n_k).
  It washes out, but per segment, so segments with few labels stay biased.
- **PL** (pseudo-labels on all N entities, weight w): for an *unlabelled* entity v, its own pseudo-label has
  precision w/σ², and no amount of labels elsewhere adds precision at v except through K_H. If K_H explains f
  poorly (novel directions), the pseudo-label dominates at v for every n. **Harm is Θ(1) in n.**
  This is the formal version of "fake labels can't be revised".
- **FX / LF:** never wash out along l.

Predicted ordering of harm from a wrong expert at large n: PL ≈ FX ≈ LF ≫ GE > BO ≈ FT ≈ 0.

## 6. Partial trust: per segment versus per dimension [proven]

**Proposition 6.1 (per-segment trust is a heteroscedastic random effect).** If beliefs are constant within each
segment, l⁽ᵏ⁾ = λ_k z_k, then a per-segment trust b_k = b̄ + δ_k with δ_k ~ N(0, τ_b²) adds
τ_b² Σ_k λ_k² z_k z_kᵀ to the covariance. That is a segment random intercept with variance τ_b² λ_k².
CPR-LP's segment deviation ξ_k ~ N(0, ω²) is the homoscedastic version. So **per-segment trust adds little over
CPR-LP**: it only lets strongly held beliefs move further. ∎

This retires the earlier round-5 idea ("right about their own industry, wrong elsewhere"): CPR-LP already
represents most of it.

**What is new: per-dimension trust.** An expert can be reliable about one dimension and wrong about another
("industry I know; company size I'm guessing"). Then l = l⁽ⁱⁿᵈ⁾ + l⁽ˢⁱᶻᵉ⁾ and the truth contains
b_ind·l⁽ⁱⁿᵈ⁾ + b_size·l⁽ˢⁱᶻᵉ⁾ with b_ind ≠ b_size. A single global b fits a compromise, (b_ind‖l⁽ⁱⁿᵈ⁾‖² +
b_size‖l⁽ˢⁱᶻᵉ⁾‖²)/‖l‖² when the dimensions are orthogonal, and is biased on both. BO-D is a rank-D update, so it
fits each.

**Crossover.** BO-D pays D − 1 extra variance parameters. From §2 the exact crossover sample size n* where
R(BO-D) < R(BO) is computable in closed form for given (b_ind, b_size, s_b). It scales like
n* ∝ σ² / (s_b² · (b_ind − b_size)² ·‖l⁽ʲ⁾‖²/N) [conjecture for the scaling; exact values computed].
P8 tests the computed n* against the Bernoulli simulation.

## 7. Monotone distortion and rank-Gaussianisation [proven for invariance; cost conjecture]

Experts tend to get the **order** of segments right and the **spacing** wrong: they are overconfident or compress
extremes. The BO calibration a + b·l is invariant to affine maps of l only. Replace l with its rank-Gaussian score
l̃_v = Φ⁻¹((rank(l_v) − ½)/N), ties averaged. Then f̂ is invariant to **every strictly increasing** distortion g
applied to the beliefs, because rank(g(l)) = rank(l). The cost is losing the spacing information when the spacing
was right. For a calibrated expert whose beliefs are roughly Gaussian across entities, l̃ ≈ l up to an affine map,
so the cost → 0 **[conjecture: quantify with Tier A]**.

## 8. Second-order expert knowledge: beliefs about relations, not entities [proposed]

"Customers of competitor X buy" is a first-order belief about an attribute: it goes in the mean. "Companies in the
same supply chain behave alike" is a belief about **covariance**: it says which relation is smooth, so it belongs
in the kernel, K = K_H + s_r² K_r. With R candidate relations, the labels-only alternative is to choose or weight
relations by marginal likelihood. The log-evidence difference between the right and a wrong relation grows
like n·(signal), so with n ≤ 20 the choice is close to random. That matches round 4's finding that the simulated
graph helped only when strong and smooth and was otherwise unlearnable at n ≤ 20. **An expert who names the relation
removes that model-selection noise.** If the expert names the wrong relation, s_r is still fitted by evidence,
so the cost is bounded by how far the evidence can shrink s_r **[conjecture]**.

As far as the novelty check so far shows, injecting *relational* expert beliefs into RDL is unstudied
(`docs/novelty-check.md`; to be re-checked before any claim).

## 9. Two results found in Tier A, not predicted [proof sketches; observed in `results/round5_tierA.md`]

**Proposition 9.1 (constraint injection stays inside the model).** GE adds Gaussian pseudo-observations A f = c to a
model with prior f ~ N(0, K_H). The posterior mean change is K_H Aᵀ(A K_H Aᵀ + R)⁻¹(c − A f̂_L), which lies in the column
space of K_H. If l is novel (l ⟂ col(H)), K_H's variance along l is only σ_r², so GE can move the prediction along l by
O(σ_r²) and no more. **Constraint-based injection, including posterior regularisation and generalised expectation,
cannot inject knowledge the relational model cannot already represent.** In Tier A: GE gains +0.81 from a redundant
expert at n = 0 and ≈ 0 from a novel one at every n. Offset and feature injection add the column l to the model, so
they don't have this limit.

**Proposition 9.2 (pseudo-labels overwrite the features).** PL observes f_v = l_v for every entity. Under the
prior, f also contains Hβ (the features' contribution), and the pseudo-observations pull f̂_v toward l_v, which lacks the
Hβ part. As a result PL shrinks the features' learned signal by a factor ≈ 1/(1 + w·prior variance) on every
unlabelled entity, **even when the expert is right about their own dimension**. In Tier A: a reliable novel expert's
PL gain is −0.43 at n = 20. Fake labels encode "the expert's belief is the whole function", not "one component".

**Correction to §5's ordering: "wrong" is not "useless".** An anti-correlated expert (ρ < 0) carries information with
the sign flipped, and learned trust recovers it once b's sign is identified. In Tier A, BO with a ρ = −0.5 expert
loses 0.38 at n = 0 but *gains* 0.10 over labels-only at n ≥ 100. A wrong expert's harm is a small-n phenomenon for
learned-trust methods. The expert that costs something at every n is the useless one (ρ = 0), and only through the
variance of estimating b.

## What this theory does not cover

- Bernoulli likelihood: everything above is exact for the Gaussian proxy; the Laplace version is tested, not proven.
- Lift@k is a ranking metric; risk here is squared error. Tier A reports both to see whether they agree.
- Selection bias (the expert also decides whom to contact) is left out on purpose. It is covered in
  `docs/theory-h4.md` and the selection diagnostics.
- PC-RFM (amortised in-context trust) is omitted from round 5. It is the expensive arm and is added only where the
  cheap grid shows a gap that a learned model could close.

## References

Ganchev et al. 2010 (posterior regularisation); Mann & McCallum 2010 (generalised expectation); Rasmussen &
Williams 2006, §2.7 (explicit basis functions in GPs); Hobbs et al. 2011 (commensurate priors); Ratner et al.
2017 (Snorkel); Robinson et al. 2024 (RelBench). Citations as in `docs/research-map.md`; verify before use in the paper.
