# Highlights (running; newest first)

The most interesting findings, kept short so connections are easy to spot. Each entry says how solid it is:
**exploration** (a few draws, post hoc), **tested** (pre-registered and scored), or **replicated** (independent code).
Progress check: has anything been added here recently? (Habit from Nanda's research-process sequence, 2025.)

## 2026-12-06

- **BO+proj dropped (Amendment 8, 30 expert draws).** It moved along the frontier, not outward: more gain at n ≤ 5 and
  more harm with a wrong expert at n = 5–20 (Bank n = 20: 0.22 vs BO 0.12). The 3 × 4-draw exploration had been
  optimistic. **Lesson: run exploration checks with enough expert draws (≥ 10) before believing a frontier shift.**
  *Tested.*
- **Hypothesis: under mean ranking, only the prior's *direction* matters at n = 0; its strength matters only with
  labels.** A small-weight calibrated pseudo-label gains +2.59 at n = 0 on Bank and harms ≤ 0.11 at every n. Design
  splits into "what direction" and "how fast to yield". *Post hoc; needs registration.*
- **Tier C1x scored (C7.1–C7.4 hold, C7.5–C7.6 fail).**
  - **"Fake labels crowd out the data" is withdrawn as stated.** PL with a small fixed weight is harmless with a wrong
    expert. PL is a *fixed-trust* method: no single weight is good at every n, and the weight must be chosen without
    labels.
  - **Simulated experts add nothing beyond a model of past outcomes** on Trial, Hillstrom and H&M. Tier C can't speak to
    expert value; only real experts (the Existence pilot) can.
  - On Bank, under a period shift, the coarse expert transferred and the past model didn't (confounded with features).
  - Learned trust (BO) harm ≤ 0.22 at every n on all four datasets. *Tested.*
- **Blind re-implementation of Bank PL (independent code, 30 expert draws).** L reproduces exactly (3.58); BO
  reproduces. PL's registered harm of −1.45 is inside the 30-draw spread (mean −1.01, SD 0.96, 10–90%: −2.69 to −0.26)
  but not reproduced with 3 draws. **All Tier C1 SEs understate uncertainty: they ignore variation across expert draws.**
  *Replicated (sign), with the variance caveat.*
- **Calibrated PL is a more aggressive point on the frontier, not simply a worse method.** Posterior-mean ranking, 30
  draws:
  - Good expert: PL-cal gains +1.51 at n = 0 (BO +0.83). Then it keeps costing about 0.12 lift and AUROC after
    labels arrive, which is crowding out in its purest form.
  - Wrong expert: PL-cal loses 1.58 at n = 20 (BO 0.02).
  - BO's outcome barely depends on the expert drawn (SD ≈ 0.02 at n ≥ 100); PL's depends on it heavily (SD up to 0.97).
  - **New robustness measure to define: variability across experts.**
  *Replicated code; one dataset.*
- **Why does distilling a good expert onto the features beat injecting it directly at n = 0?** Because PL at n = 0
  regresses the expert's belief onto the features. Within a job category, PL's ranking has AUROC 0.60–0.645, while BO's
  is flat (0.5). Features that correlate with the belief (for example, `nr.employed`: −0.095 with l, −0.354 with y) also
  predict the outcome. *Micro-test, 3 draws: confirmed on Bank.*
- **Theory link (hypothesis):** Ĥl is exactly l_∥ in `docs/injection-theory.md` §3, the part of the belief the
  features can express. Because span{l, Ĥl} = span{l_∥, l_⊥}, BO+proj gives l_∥ and l_⊥ separate learned trusts. We
  had called l_∥ "redundant: it fades with labels". The C1x anomaly says that at small n it is where the zero-label
  gain comes from, because it ranks entities *within* segments. If Amendment 8 confirms this, add a §10 to the theory
  doc: the small-n value of the redundant part, and a separate trust per component.
- **Method idea: inject the projected expert as a second column with its own learned trust (BO + proj).** The columns
  are l and Ĥl = H(HᵀH+λI)⁻¹Hᵀl, rescaled to l's spread. It reduces to labels-only when trust is 0 and uses proper
  evidence. On Bank, good expert: n = 0 +1.56 (BO +1.11, PL-cal +1.69) and no crowding out (n = 500 +0.02; PL-cal
  −0.29). Wrong expert: −0.55 at n = 0 (BO +0.11), but only −0.14 at n = 20 (PL-cal −1.57). If this holds up, it moves
  the frontier outward for n ≥ 20 instead of along it. *Exploration (3 × 4 draws, one dataset). Next: pre-register
  across datasets with 30 expert draws, and check novelty. Closest so far: co-data learning, which learns by empirical Bayes how far to trust side information on feature importance (ecpc: arXiv 2005.04010; infHS: arXiv 2303.05898; transreg: prior coefficients from earlier studies), and Robust RegBayes (learned weights for rules imposed on the posterior). None of these injects a belief about an *unobserved* attribute as a projected column with learned trust, but don't claim novelty before a proper check.*

- **Ranking by predictive probability rewards uncertainty.** p = σ(m/√(1+πs²/8)): with a low base rate (m < 0), more
  variance raises p. On Bank, labels-only with zero labels gets lift 3.58 by p and 0.90 by its posterior mean; ranking
  by variance alone also gives 3.58. On Trial (base rate 0.59) the effect flips and L by p is below random (0.72).
  This explains why shuffled experts "gained" at n = 0 in Tiers B and C1. *Exploration (3 draws); tested in Tier C1x
  (C7.1, C7.2).* Same family as Nanda's "deleting MLP0 hurts every task": an effect that isn't about the expert.
- **Bank's test features reach 999 SDs.** `pdays` and `previous` are constant in the earlier half, so train-based
  standardisation divides by 1. The top 100 clients by ‖h‖² are the previously contacted ones (64% convert vs 18%).
  The zero-label "skill" above is mostly this. *Confirmed by direct inspection; Tier C1 Bank numbers are contaminated.*
- **Our pseudo-label baseline may be a strawman:** targets near 0.5 regardless of base rate, weight 1 on up to 20,000
  entities against ≤ 500 real labels. Tier C1x adds calibrated and down-weighted versions; C7.5 decides whether
  "fake labels crowd out the data" survives. *Open.*
- **Labels-only never used the past.** Simulated experts are compressed past outcomes, so "train on past outcomes"
  is the obvious stronger baseline. *Open (C7.3, C7.4).*
- **Expressiveness does nothing at small n.** Toy model with 10 segments at an 8% base rate: shared and per-segment trust
  are within 0.05 at n ≤ 20 (fewer than 2 positives). The difference comes from the prior's shape, not learning.
  *Toy, exploration.*
- **Design rule: with trust = 0, a method must reduce exactly to labels-only.** A wrongly narrow fallback prior made
  harm peak at medium n. BO satisfies the rule; FX and PL don't. *Toy.*

## Before 2026-12-06 (from earlier rounds)

- **Robustness survives on real outcomes; benefit is small.** Learned trust (BO) stays within ±0.05 of L with a wrong
  expert; PL harms 1.45 (Bank) and 0.65 (Hillstrom). *Tested (Tier C1), now under red-team (see above).*
- **Placebo experts gain at zero labels** (Tier C1: E1sh +0.11 to +0.23). Expert value is reported net of placebo.
  *Tested.*
- **The Gap test isn't measurable as built:** candidates recall only 0.01–8.6% of novel positives (C1). *Tested.*
- **Mixture trust halves harm** at small cost (Tier B). **Graph-kernel injection on the right relation recovers 72% of
  the oracle gain** (Tier B). *Tested, simulated.*
- **A wrong expert is not a useless one:** anti-correlated experts help once trust flips sign. **GE can't inject novel
  directions; PL overwrites features** (Props 9.1, 9.2). **The exact-risk formula matches Monte Carlo** (Tier A).
  *Tested and proven in the Gaussian model.*
- **RelBench audit:** a no-learning repeat + popularity heuristic gets 93% / 88% of the best published MAP; novel
  pairs (82–93% of positives) are scored ≈ 0 by everything. *Tested.*
- **Shuffled founders helped PC-RFM by ~0.3 lift** (round 4 placebo), so its edge was better few-label learning,
  not trust. *Tested.*

- **Exploration 2026-12-15** Every Stack ID-GNN residual novel hit was own-thread (130/130). Outside those threads, zero of 1,069 appeared in the original top 100. Masked refill remains unidentified. Low-history repeat and new validation MRR differ by >.2 on both TG datasets. Rust 90-day feasibility failed even for a perfect ranking. See results/sprint48.md.
- **Exploration 2026-12-15, follow-up** In the two-hop Stack schema only 8/1,081 external first comments were reachable before fanout. In H&M all 201,178 unseen slots had IDs below 100. Replacing these slots with recent popularity raised first hits 13 → 1,124 and preserved 6,764 repeat hits. On 728 early product codes, a trained shortlist recovered 341 first buyers, but 93.17% of 20-label draws from its top 200 have zero positives in expectation. In an independent count control, keeping the base fixed while adding a repeat term beat joint fitting over five seeds on Wiki and UCI. See results/sprint48.md for all failures and limits. No expert tested.
- **Exploration 2026-12-15** Similarity to early buyers beat swapped buyers (139 vs 44 extra retrieved) yet lost to generic activity (341) and department history (404) at 500 slots. A matched swap alone can be misleading. Summary in results/sprint48_decisions.md.
- **Exploration 2026-12-15, independent check** Reproduced H&M headline hits and MAP with an independent implementation. Uniform-tie magnitude prediction failed. Slot repair helped by just two hits on Stack. See registration 14.
- **Exploration 2026-12-15, discovery** Even perfect ordering of the existing pool cannot recover 95.06% of missed attainable hits. A tower retrieved 517 additional positives yet only 33 entered top 100, displacing 35. Refitting improved the expanded result by 18, but retaining the original pool after refitting gained 22. Week-one audits at up to twenty labels gave fewer than five expected actionable switches across 728 products for each refit. See results/discovery_sprint.md, including failures and limits.
- **Exploration 2026-12-15, Wiki** Scratch and counts selected epochs 26 and 2. At those checkpoints overall MRR rose .493 to .816 but first-link MRR fell .074 to .043. Masking repeat alternatives closed 7.35% of this gap and 80.45% when comparing both after 26 epochs. The attribution is sensitive to duration. One seed and reused development labels. See results/sprint48.md, registrations 12 and 21.
- **Exploration 2026-12-15** One question per launch retained 32/38 and 35/40 of the possible improvement above the better pooled fixed choice at 5% of the question count. The type preference lost 28. On 131 matched GJP questions all six panel advantages had intervals spanning zero. No eligible strict-future questions. See results/audience_sprint.md.
- **Exploration 2026-12-15** Randomly allocating launch purchases among the same forty accounts gave a mean oracle gain of 31.27 versus 32 observed on learned retrieval, and 34.06 versus 35 on nearby ranks. Opportunity alone is a poor test of actionable knowledge. At assumed 70% accuracy the 728-launch designs cleared all three comparisons in only 40–48% of simulated studies. See docs/audience-checkpoint.md.
- **Tested, development · 16 December 2026.** In the MovieLens Beliefs replay, using recorded expectations improved prediction of a person's own stars among 74 later records. Adding those answers to a graph model changed 447 of 1,971 one-film choices. Three hits gained, three displaced. A perfect switch could only cover 18 of 53. Ask separately about action by a deadline and value conditional on action. [Brief](field-brief.pdf) and [decision](field-decision.md).
- **Replicated arithmetic, development · 16 December 2026.** Retail singleton gaps contributed 81–88% of absolute audience differences and yield zero against a coin under fair-tie split majority. MovieLens 1M split advice beat the wrong-movie comparison while losing 46.23 expected hits to the stronger fixed list. In the temporal fair-tie sensitivity, removing one person's outcomes changed +14 to −10. Two implementations agreed on 75 comparisons. [Ledger](../results/field_sprint.md).
- **Time check · 16 December 2026.** A household's exact purchase forecast reduced observed Brier from .09704 to .09368 in the reserved period. Revising a strong shortlist changed 74 of 476 positions, adding 22 recorded hits and displacing 17. The raw total difference could be −4 to +22 after missing outcomes. The primary criterion stayed unresolved. [Three-page brief](six-hour-brief.pdf) and [registered time test](../results/six_confirm.md).
- **Small-label stress test.** Fitting a local intercept and two slopes made observed probability estimates worse than frozen transfer at 5, 10 and 20 labels on both periods and with correct or deliberately exchanged answers. The simpler two-model average with learned weight improved over refitting. It did not consistently beat the best fixed weight. [All gates and corrections](../results/six_transfer.md).
- **Independent behavior and follow-up.** A self-forecast improved attendance prediction over recorded history at one gym. With the six other forecasts available, the exact offer question reduced error by less than 1% and added zero visits per slot in the primary groups. Ten targeted verifications per earlier survey date would reduce worst interval width from 6.23 to 1.23 per 100 slots if every check worked. [Attendance](../results/six_attendance.md), [verification](../results/six_verification.md) and [offline founder workflow](automatic-pilot.md). No founder outcomes.
- **Prospective graph test · 16 December 2026.** The public score and the existing feed each captured five confirmed reply events in 48 slots. With 27 unknown outcomes, the paired range was −4 to +4. One of eight follow-up windows was missed. All four predictions remain unresolved. [Complete record](../results/six_hours.md). This proxy cannot establish expert knowledge.
- **Verification · 16 December 2026.** A correct two-control audit can miss the deciding account for the full proposal. Against five controls on twenty accounts the shortest possible proof of a win can require 18 additional favorable outcomes after partial tracking. This is a sharp worst case in constructed lists. Capture operator ranks before elicitation. [Proof and test cases](../results/joint_verification.md) · [Blinded planner](automatic-pilot.md#verification-for-all-five-comparisons).
- **Third-party forecasts · 16 December 2026.** In 61 complete cases, specialist plus automatic forecasts captured 153 reversal votes in 183 slots versus 145 for the automatic reference. The lower bound against exchanged answers reached zero. Dropping one month could reverse the result. Shrinking automatic scores toward their own case mean reproduced 65.99% of the observed Brier reduction with zero selection changes. [Archive and limits](../results/third_party.md) · [Founder controls](automatic-pilot.md#separating-the-sources-of-a-gain).
- **ForecastBench · 16 December 2026.** The expert blend gained six hits in 25 slots over a frozen three-model median. With the exact same score distribution, changing which item receives each score reduced Brier by .02416–.03075. The expert panel alone tied the blend in hits and beat it on Brier. The recommendation failed. Five unresolved labels, one dated survey, no founder claim. [Results](../results/expert_transfer.md) · [Exact rank identity](rank-reassignment.md).
- **Personalized trust · 17 December 2026.** With 20 common early outcomes per season, a rule using only prior forecast disagreement beat individual label updates on every season against both statistical references. Personal weighting beat shuffled weights in the discovery average and in 2022, yet lost to giving every active reader the mean weight. Shuffling adds a calculable variance penalty. On 160 held-out games the best smaller step in hindsight gained at most .00000106 Brier over disagreement alone. [Figure and counterexample](trust-controls.md) · [Four seasons and limits](../results/early_trust.md). No evidence about private founder knowledge.
