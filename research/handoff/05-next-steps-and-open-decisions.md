# 05: Next steps and open decisions

## Decisions only Peem can make (ask before acting on these)

1. **Paper scope:** write the 3-claim "safe injection" paper now, or wait for the Existence pilot and aim for
   "experts help"?
2. **Is PC-RFM in the paper?** `../CLAUDE.md`/`../PLAN.md` say it's the chosen direction; `../docs/paper/narrative.md`
   doesn't use it; `../docs/paper-outline.md` (stale, 11-25) does.
3. **Existence pilot experts** (`../docs/existence-pilot.md`): an open-weights LLM on Colab, Peem (and co-authors)
   as human experts, or both (recommended: both)? Is running an open-weights LLM on Colab OK? Is clinical trials the
   right domain (recommended) or something Peem knows better?
4. **Venue, deadline, page limit**; **authorship** (Peem, Krit/Krittat, others); **mentor/advisor** for sign-off;
   arXiv endorser.
5. Any data sent to an external LLM API needs explicit OK.

## Work that needs no decision (can start now)

Priority order:

1. **Hypothesis register** (`../docs/hypotheses.md`): for each claim, the falsifiable hypothesis, the experiment
   that could break it, the decision rule, and current status. Replace vague claims. Use
   `04-where-we-stand-critically.md` as the starting point.
2. **Novelty check update** (`../docs/novelty-check.md` is from 11-24 and covers old methods). For the three current
   claims, check: benchmark critiques (Dacrema et al. 2019 "Are we really making much progress?", repeat-consumption
   baselines); learning-augmented algorithms (consistency–robustness); PPI / PPI++; power and commensurate priors;
   robust MAP priors; EXNEX (original full text still unread); co-data learning (ecpc arXiv 2005.04010, infHS arXiv
   2303.05898); selective labels and exploration in bandits for claim 3. **Read sources fully; never cite unread.**
3. **Standing artifact controls:** add permuted-label and random-expert arms to the harness (`scripts/round5_tierC1x.py`
   pattern) so every future run has them.
4. **Pre-register the "learned trust vs oracle fixed-trust envelope" test** (claim 2 as a real hypothesis):
   4 datasets (Trial, Bank, Hill, H&M), pool features, posterior-mean ranking, 30 expert draws, hierarchical SEs over
   expert and label draws, all families including PPI++ and a power prior, plus a label-free rule for choosing PL's λ.
   Also optionally register the "direction vs strength" post-hoc hypothesis. Commit the scorer before running.
5. **Verification pass** (Nanda: verify ≥ 75% of experiments cited): blind re-implementation of the claim 1 audit
   headline; C1x on Hillstrom by independent code; blind bug-check of `fprior/inject.py` and the round-5 scripts.
6. **Claim 1 robustness:** C1b, a full-catalogue model (ID-GNN or two-tower) learning curve on Colab with the full H&M
   pool; test whether *anything* predicts novel pairs above random.
7. Quarantine stale drafts: mark `../docs/paper/sec-real.md` and `../docs/paper-outline.md` as superseded.

## Once Peem decides on the pilot

Existence pilot (`../docs/existence-pilot.md`), design already drafted:
- Outcome: Phase 2/3 interventional trial meets its primary outcome (rel-trial definition). 3,675 such trials have
  results first posted after 2025-06-01 (ClinicalTrials.gov API v2, checked 2026-12-06).
- Tables: registration-time fields only. Past baseline: PAST-LR/GBM on trials posted before the expert's cutoff.
- Experts: LLM (segment-level beliefs + up to 10 natural-language rules; leakage probes; post-cutoff trials only)
  and/or Peem via a pre-registered form.
- Expert value = PAST+BO(expert) − PAST+BO(shuffled expert), paired; novel slice reported separately.
- Success: expert value at n ≤ 20 > 0 by ≥ 2 paired SEs for at least one expert. Kill rule: if neither expert adds
  value, the paper makes no "experts improve recommendations" claim.
- Pre-register it fully (in a new pre-registration file) before eliciting any belief.

## Paper writing (after the above)

`../docs/paper/writing-checklist.md` lists what exists and what's missing per Nanda's checklist. Biggest gaps: no
figures, no intro, no contributions list, no glossary in paper language, abstract has placeholders and refers to a
failed prediction, the public mirror exposes Peem's username (anonymity; use anonymous.4open.science), no LICENSE.

## Lower priority / parked

- Wrong-form experts; C2/C3 GNN-embedding tiers (never run); theory §10; lockbox run (rel-amazon, rel-f1) only after
  code freeze; founder cohort study (`../docs/cohort/`, needs IRB and 40–50 companies).
