# 04: Where we stand, critically (Claude's assessment, 2026-12-08, agreed direction with Peem)

Peem's question that prompted this: *"do we have claims yet, what are the hypotheses we are testing, how are we
rigorously designing experiments, and what should we spend more time on in dealing with counter-arguments and truth
seeking?"* This is the answer, and it should steer your next work.

## Do we have claims?

A claim must be falsifiable with an experiment that could break it.

| Claim | Underlying hypothesis | What would falsify it | Status |
|---|---|---|---|
| **1. Benchmarks reward memorisation** | Relational models fail on new user–item pairs | Novel pairs may be **intrinsically unpredictable from the tables by anyone**: ≈ 0 = impossible task, not model failure | Measured, but that alternative is untested. "More data doesn't fix it" unmeasured (C1 candidate recall too low) |
| **2. Safe injection** | Currently **not a hypothesis**: "here is the gain–harm frontier" is a description | — | Needs reformulating (below) |
| **3. Exploration necessary** | Greedy targeting never corrects a wrong belief about an avoided segment | A theorem can't fail empirically; the risk is **it is already known** (bandit exploration, selective labels, missing-not-at-random) | Proven; novelty unchecked |
| **Existence** (not in the paper) | Experts/LLMs know things about new outcomes the tables don't | Beliefs add nothing beyond a past-outcome model + placebo | **Zero evidence. This is the actual thesis** |

**The uncomfortable part:** the core thesis is "founders know things the data doesn't", and we have not tested it.
Eight amendments went into robustness and mechanism, which only matter if Existence is true. Nanda's prioritisation
says attack the hypothesis that would kill the project first; we did the opposite because simulated-expert runs kept
producing results.

## How rigorous is the design?

**Genuinely good:** pre-registration with failures reported; placebo experts; a blind re-implementation; a
pre-committed scorer and decision rule that killed BO+proj.

**Weaker than it looks:**
1. **Forking paths across amendments.** Each amendment is pre-registered, but each was *triggered by* the previous
   result; over 8 rounds metrics, features and baselines were adjusted until things made sense. The sequence is
   adaptive and nothing controls for that.
2. **Four datasets chosen by us**, with "holds on 3 of 4" rules. Weak unit of evidence. Bank marketing isn't customer
   discovery: external validity is an open counter-argument.
3. **Artifacts were found late** (exploded features, variance-rewarding ranking), each sitting in "real" results for
   weeks. Base rate says there are more. No routine control (permuted labels, random-feature experts) would expose them.
4. **Simulated experts are circular**: built from past outcomes, so the past-outcome baseline beats them by
   construction. Claim 2 can only show safety, never value.
5. Uncertainty: only Amendment 8 included expert-draw variance (30 draws). No multiple-comparison control. Nanda: be
   sceptical of exploratory results unless p < 0.001.

## Making claim 2 a real hypothesis

The Le Cam limit says no method can shift the frontier outward at n = 5–20. So the testable question is:
**without knowing whether the expert is good, does learned trust (BO) stay close to the best *fixed* trust chosen
with hindsight at each n (the "oracle envelope" over fixed-λ methods)?** If yes → learned trust is an *adaptive*
method (a real claim). If a fixed λ (e.g. PL-cal-10) beats it at most n, it isn't. This comparison has never been run.
Also compare against literature baselines: PPI++ (prediction-powered inference), power priors, robust MAP priors.

## Counter-arguments to spend time on (ranked by probability × damage)

1. **"Experts know nothing beyond the data."** Kills the thesis. → Run the Existence pilot first, even a cheap version
   (`../docs/existence-pilot.md`: LLM as expert on clinical trials posted after its training cutoff; score only the
   residual beyond the past-outcome model, net of a shuffled placebo).
2. **"Novel pairs are just unpredictable."** Undercuts claim 1's framing. → Test whether anything (rich side info,
   full-catalogue model, C1b) predicts novel pairs above random.
3. **"This is the known consistency–robustness trade-off (learning-augmented algorithms) / robust priors."** Novelty
   threat to claims 2 and 3. → Read those literatures properly before writing more.
4. **"Another artifact."** → Standing permuted-label and random-expert controls in every run.
5. **"The frontier comes from how you built the experts."** → Wrong-*form* experts (correlated proxy, interaction,
   rank-only, coarse).

**Recommendation agreed in the conversation: stop adding robustness experiments; spend the next stretch on 1–3.**
The previous agent offered to write a formal "hypothesis register" replacing the loose claim list; not yet done.
That is a good first task for you (see `05-next-steps-and-open-decisions.md`).
