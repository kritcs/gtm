# 07: Lessons and tacit knowledge (things learned the hard way)

These are the "Appendix A" material of the paper and the mistakes not to repeat.

## Artifacts that faked results

1. **Ranking by predictive probability rewards uncertainty.** For Bayesian logistic models,
   p = σ(m / √(1 + π s² / 8)). With a low base rate (m < 0), larger variance s² *raises* p; with a high base rate it
   lowers p. On Bank at n = 0, labels-only ranked by p: lift 3.58; by posterior mean: 0.90; by variance alone: 3.58.
   On Trial (base rate 0.59) L by p is *below* random (0.72). This is why shuffled/placebo experts "gained" at n = 0 in
   Tiers B and C1 (the expert's spread changes the posterior variance). **Use posterior-mean ranking as primary;
   report both.**
2. **Bank's features explode in the test half.** `pdays` and `previous` are constant in the training half, so a
   train-fitted standardiser divides by 1 (or a tiny SD) and test values reach 999 SD; `euribor3m` reaches 83 SD. The top
   100 test clients by ‖h‖² are the previously contacted ones (64% convert vs 18% overall). **Fix: label-free pool
   standardisation, drop zero-SD columns, clip to ±10.** Always inspect feature magnitudes in the evaluation split.
3. **Strawman baseline.** The original pseudo-label baseline had targets near 0.5 regardless of base rate and weight 1
   on up to 20,000 entities against ≤ 500 labels. Made fair (calibrated targets, total weight λ), its "crowding out"
   mostly disappeared. **Put as much effort into baselines as into the method.**
4. **Expert-draw variance.** SEs computed over label draws with 3 expert draws averaged understate uncertainty badly
   for some methods (PL SD across expert draws 0.96; BO ≤ 0.06). Use ≥ 30 expert draws for anything that decides.
5. **Small explorations overstate.** BO+proj looked like it moved the frontier outward in a 3 × 4-draw check (harm at
   n = 20 −0.14); with 30 draws the harm was +0.22 and it failed. Run explorations with ≥ 10 expert draws.
6. **"n" isn't comparable across tiers.** Tier B counts labelled entities at an 8% base rate (n = 20 ≈ 1.6 positives);
   Bank/Hillstrom earlier counted customers found.
7. **Placebo controls are mandatory.** Round 4's PC-RFM "bad-founder advantage" was few-label learning (gained +0.3 from
   shuffled beliefs). Report expert value net of a matched shuffled placebo.
8. **Mis-posed predictions.** About a third of formal predictions held; several failures meant the question was
   badly posed (P14 assumed wrong = useless; P11 had an unreachable n = 0 threshold; P6 tested an asymptotic
   proposition at n ≤ 500). Before registering, ask: is the threshold reachable by construction? At what scale does the
   theory bite?
9. **Simulated experts are compressed past outcomes,** so a model trained on past outcomes is the natural strong
   baseline and usually wins (C7.3/C7.4). Simulated experts can test safety, never value.

## Method insights

- A method must **reduce exactly to labels-only when trust = 0** (design rule; a wrongly narrow fallback prior made
  harm peak at medium n in a toy). BO satisfies it; FX and PL don't.
- **A wrong expert isn't a useless one:** anti-correlated beliefs help once learned trust flips sign (Tier A).
- **GE (constraint injection) can't add a direction the features can't represent; PL overwrites the features**
  (Props 9.1, 9.2).
- **Mixture trust (BO-MIX)** halves wrong-expert harm at small cost: the best positive method result so far (Tier B).
- **PL at n = 0 projects the expert onto the features** (ranks within segments); that's why it beats BO at zero labels.
- **The Le Cam limit is real at n = 5–20:** you cannot tell a right expert from a wrong one with ~1–4 positives, so more
  gain implies more harm. Methods move along a frontier; claims should be about where on the frontier and adaptivity
  across n.
- **Expressiveness doesn't help at small n:** shared vs per-segment trust within 0.05 at n ≤ 20 (toy, 10 segments, 8%
  base rate).
- Per-segment/per-dimension trust (BO-D, BO-H) helps only when the expert is partly right, and only from n ≈ 20 on.
- The account graph carried ≈ no learnable signal at n ≤ 20 in the simulator; don't credit simulated gains to the graph.
- Fine-tuning on one business's outcomes doesn't transfer (size–rate relation flips sign across datasets).

## Process lessons (Nanda's sequence, applied)

- Keep `docs/highlights.md` (newest first, each tagged exploration / tested / replicated) and
  `docs/prediction-log.md` (a prediction before every run). Review calibration.
- Label each claim's stage: Gap = exploration, Mechanism = understanding, Robustness = understanding,
  Existence = ideation.
- Weekly review: goal? what took the most time? what blocked me? what mistakes? what am I confused about? missing
  anything?
- If 4 hours pass without running code, do a quick experiment. Pre-register only when you can say what result decides.
- Re-implement critical results blind; ask "how surprised would I be if this were a bug?" for each headline number.
- Prioritise the hypothesis that could kill the project (Existence) over ones that produce steady results.
