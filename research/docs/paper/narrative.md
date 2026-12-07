# Paper narrative: compressed (draft v0, 2026-12-06)

Following Nanda, *Highly Opinionated Advice on How to Write ML Papers* (2025): compress to 1–3 claims in one theme,
write the abstract, then section titles, then expand. Every claim is labelled with its evidence type: **strong**,
**weak**, **sanity check**, or **big if true** (not yet run). **This draft is conditional:** two items are pending
(Tier C1x prediction C7.5, and the Existence pilot), and each changes the story as marked.

## 150 words (current evidence, honest version)

Relational recommenders are evaluated on public benchmarks, but a young company needs customers who have never bought
from it. On six RelBench recommendation tasks, a no-learning repeat-and-popularity heuristic reaches 40–107% of the
best published score, and every method, including the strongest graph model, scores near zero on novel user–item
pairs, which are most test positives. The information needed for new customers must come from outside the tables. The
cheapest source is expert knowledge, but the way it is injected matters. We cast injection methods as priors and
pseudo-data in one Bayesian model. We show, in theory and on real outcomes with simulated experts, that learned-trust
priors lose little when the expert is wrong, whereas fixed-trust methods such as pseudo-labelling must choose their trust before seeing any data. We also
prove that when the prior steers outreach, a wrong belief about an avoided segment is never corrected without
exploration. Whether real experts hold such information is left to a pre-registered pilot.

## The claims (1–3, one theme: "new customers need knowledge from outside the data, used safely")

1. **Benchmarks measure memorisation, not finding new customers.** *Strong:* six tasks; the published ID-GNN
   reproduced; 99.8% of its hits are repeats; novel-pair MAP ≈ 0. A failed pre-registered prediction (A1) is
   reported. Kill risk: low. Remaining weakness: the C1 learning curve couldn't test "more data doesn't fix it"
   (candidate recall too low). State the claim without that part, or fix C1.
2. **How expert knowledge is injected decides whether it is safe** (revised after Tier C1x, 2026-12-06). The original
   counterexample ("pseudo-labels crowd out the data") **failed when the baseline was made fair** (C7.5). What
   survives:
   - Fixed-trust methods (pseudo-labels with a chosen weight, fixed offsets) must choose their trust before seeing
     data, and no single weight works across n and expert quality.
   - Learned trust keeps harm ≤ 0.22 lift at every n on four real-outcome datasets.
   - Pseudo-labels gain more at zero labels because they project the expert onto the features.

   **Tested and dropped (Amendment 8):** injecting the projected expert as a second learned-trust column moved
   along the frontier, not outward. **The Le Cam limit held:** at n = 5–20, every method that gained more with a good
   expert lost more with a wrong one. The defensible claim is the frontier itself: what each injection family costs and
   gains at each n, with learned trust as the safe default. That is a characterisation, not a new method. A possible
   next angle (post hoc): at n = 0 only the prior's direction matters, so "what to inject" and "how fast to yield" can
   be designed separately. *Evidence: sanity check (theory) plus weak (simulated experts).* Simulated experts add
   nothing beyond past outcomes where there is no shift, so these remain Mechanism results only.

3. **When the prior steers who is contacted, exploration is necessary.** Greedy targeting never corrects a wrong
   belief about an avoided segment (Prop. 1, proven); exploration restores consistency (Prop. 3); Student-t beliefs
   bound the prior's influence (Prop. 4). *Strong as theory; sanity check in simulation* (prediction −0.59 vs observed
   −0.62 logits).

**Big if true (not run): Existence.** A pilot in which real beliefs, elicited before outcomes, beat the matched
placebo and a past-outcome baseline on novel outcomes, in one domain. This would be an existence-proof claim (Nanda:
one trustworthy example suffices) and would turn the paper from "safe injection" into "experts improve
recommendations".

## Draft abstract (sentence roles per Nanda)

> (Context) Relational deep learning models are increasingly used to recommend whom a company should sell to.
> (Need) For young companies the valuable predictions are new customers, yet benchmarks reward predicting
> interactions that already happened. (Claim 1) On six RelBench recommendation tasks, a heuristic with no learning
> reaches 40–107% of the best published score, and all methods, including a reproduced ID-GNN, score near zero on
> the 45–93% of test positives that are new user–item pairs. (Claim 2) Information about new pairs must come from
> outside the tables; we study the cheapest source, an expert's beliefs, and show that the injection method matters:
> priors with learned trust lose at most [x] lift when the expert is wrong on real outcomes, while pseudo-labelling
> [loses y / C7.5]. (Claim 3) When those beliefs also decide who is contacted, we prove that wrong beliefs about
> avoided segments are never corrected without exploration, and we quantify the exploration needed. (Standard of
> evidence) The benchmark audit is on real data; the injection results use real outcomes with simulated experts; real
> expert beliefs are the subject of a pre-registered pilot.

## Section titles

1. Introduction: new customers are where recommenders fail
2. Benchmarks reward memorisation (audit; slices; ID-GNN reproduction)
3. Expert knowledge as priors and pseudo-data: one Bayesian view (the unified table; exact risk; Props 9.1 and 9.2)
4. Safe injection on real outcomes (Tier C1x: past baselines, placebo-net values, a fair PL, both rankings)
5. When the prior steers outreach (identifiability; exploration; Student-t)
6. Limitations (simulated experts; no real beliefs yet; ranking and feature artifacts we found and fixed)
7. Related work (robust priors and EXNEX, PPI++, learning-augmented algorithms, benchmark critiques)
- Appendix A: tacit knowledge (the variance-ranking artifact; Bank's exploded features; strawman baselines we caught)

## Red-team list (what a sceptical reader will say)

- "Simulated experts are past outcomes; just train on the past." Tier C1x C7.3 and C7.4 answer this. If PAST wins,
  say so, and restrict the setting to cases with no relevant history (new product or category).
- "Your PL is a strawman." C7.5.
- "Zero-label gains are an uncertainty artifact." Posterior-mean ranking is now primary; report both.
- "The method recovers what you planted." Tiers A and B are partly true by construction. Run wrong-form experts
  (correlate, interaction, rank-only, coarse), ideally built from real elicited beliefs.
- "No real experts." Correct. It's the pilot, stated as the main limitation.
- Many comparisons (methods × experts × n × datasets) with 10 draws: report placebo-net effects with paired SEs and
  don't headline any single cell.
