# Highlights (running; newest first)

The most interesting findings, kept short so connections are easy to spot. Each entry says how solid it is:
**exploration** (a few draws, post hoc), **tested** (pre-registered and scored), or **replicated** (independent code).
Progress check: has anything been added here recently? (Habit from Nanda's research-process sequence, 2025.)

## 2026-12-06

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
