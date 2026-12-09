# Paper-writing checklist: what we have, what we don't (2026-12-08)

Built from two sources, both read in full: Nanda, *Highly Opinionated Advice on How to Write ML Papers* (2025,
alignmentforum.org/posts/eJGptPbbFPZGLpjsp), and the *My Checklist for Writing ML Conference Papers* Google Doc it
links to. Each item gives the source's advice, then our status.

✅ have · 🟡 partial or stale · ⬜ missing · ❓ Peem's decision

## 0. The gate before writing

The checklist's first rule: *"check and double check all critical experiments (and at least 75% of the rest)…
re-implement in different ways… most published papers are wrong."*

| Item | Status | Where / what's missing |
|---|---|---|
| Write a list of what we learned | ✅ | `docs/highlights.md` |
| Would we defend each claim? | 🟡 | Claims 1 and 3: yes. Claim 2: only as a description of the trade-off (see §1). |
| Re-implement the critical experiments | 🟡 | Done for 2 of about 8: Bank PL/BO (blind Codex re-implementation) and the ID-GNN reproduction. Not done: the claim 1 audit numbers, the C1x frontier on any dataset other than Bank, and the Prop 1/3 simulations. |
| Verify ≥ 75% of the experiments we'll cite | ⬜ | No list yet of which experiments the paper cites. |
| LLM bug-check of the codebase ("someone else's code, what's the biggest problem") | ⬜ | Not done. Codex can do it blind. |
| Stale drafts quarantined | 🟡 | `paper/sec-real.md` (11-25) uses Bank numbers we now know are contaminated (999-SD features, ranking by p). `paper-outline.md` (11-25) is built around PC-RFM and the old C1–C5 contributions, which the narrative no longer uses. Both disagree with `narrative.md`. |

## 1. Narrative: 1–3 claims, one theme

| Item | Status | Where / what's missing |
|---|---|---|
| 1–3 concrete claims in one theme | ✅ | `narrative.md`: audit, safe injection, exploration. |
| Each claim labelled by strength (existence / systematic / hedged / narrow) | ✅ | Labelled strong / weak / sanity check / big if true. |
| Theme is cohesive, not a grab-bag | 🟡 | Claim 2 is the bridge between "the data can't find new customers" and "the prior must be revisable", and it is the weakest claim. Without Existence, the theme is "safe injection", not "experts help". |
| Motivation: context, problem, why it matters, what we show, why believe it, the insight | 🟡 | Covered in the 150-word version. No answer yet to "what was hard that no one else did?" |
| **Novelty stated against prior work for each current claim** | ⬜ | `novelty-check.md` (11-24) covers CPR-LP and PC-RFM, not today's claims. Needs checking:<br>• Claim 1: benchmark critiques, e.g. Dacrema et al. 2019, and repeat-consumption baselines.<br>• Claim 2: learning-augmented algorithms (their consistency–robustness trade-off *is* our frontier), PPI++, power and commensurate priors, robust MAP priors.<br>• Claim 3: selective labels and the need to explore in bandits.<br>The EXNEX original is still unread. |
| Compress: say it aloud to someone, ask what interested them most | ⬜ | Not done. |
| "Could the evidence be true but the claim false?" | 🟡 | The narrative has a red-team list. It doesn't yet cover claims 1 or 3. |
| List of misconceptions and over-updates | 🟡 | Scattered across the red-team list and highlights. |

## 2. Evidence

| Item | Status | Where / what's missing |
|---|---|---|
| Experiments that separate hypotheses | ✅ | Shuffled placebo, the past-outcome baseline, wrong experts, both rankings. |
| Pre-registered vs post-hoc tracked | ✅ | `round5_preregistration.md`, `prediction-log.md`. Failures are reported. |
| Strongest baselines, tuned | 🟡 | Have: past-outcome models, fair calibrated PL, repeat+popularity.<br>Missing: PPI++, a power prior, and tuning of the PL weight by any label-free rule. Claim 2 compares against families we built ourselves. |
| Noise: does the uncertainty include every source? | 🟡 | Only Amendment 8 accounts for variation across expert draws (30 draws). The Tier C1 and C1x SEs ignore it and understate uncertainty. No multiple-comparison control. Nanda: be sceptical of exploratory results unless p < 0.001. |
| Ablations | 🟡 | BO vs BO-MIX, BO+proj vs PROJ. None yet for claim 3's setup. |
| **One decisive "distilled" experiment per claim** | ⬜ | Claim 2's evidence is scattered across C1, C1x and proj, with different draws, features and rankings, and some cells are contaminated. Needed: one pre-registered frontier run (4 datasets, all families, pool features, mean ranking, 30 expert draws, hierarchical SEs). It would supply Figure 2. |
| Diverse lines of evidence | ✅ | Claim 2 has theory, simulation and real outcomes. Claim 3 has a proof and a simulation. |
| Random rather than cherry-picked examples | ⬜ | Not needed for the main claims, but the audit should show random novel pairs, not chosen ones. |
| Claim 1, part 2: more data doesn't fix it | ⬜ | The C1 learning curve was unmeasurable (candidate recall 0.01–8.6%). Either drop this part of the claim or fix the measurement. |
| Existence (real experts) | ⬜ | The pilot is waiting on Peem's decisions (`existence-pilot.md`). |

## 3. The documents

Nanda's order: abstract → bullet outline → intro → full draft, with feedback after each. Spend equal time on the
abstract, the intro, the figures, and everything else.

| Item | Status | Where / what's missing |
|---|---|---|
| Abstract | 🟡 | `narrative.md`: v0 with placeholders [x] and [y], and it still refers to C7.5, which has since failed. Not yet read aloud or edited. |
| Bullet outline of the whole paper: sections, figures, key results | 🟡 | Section titles exist. No per-paragraph opening and closing sentences, no figure plan, and no "what breaks if I cut this" for each section. |
| Introduction | ⬜ | |
| Main body: claim 1 | 🟡 | `paper/sec-audit.md` v0.1 (11-25). Numbers need re-checking against the current results. |
| Main body: claim 2 | ⬜ | `sec-real.md` is stale and contaminated. Rewrite after the distilled experiment. |
| Main body: claim 3 | ⬜ | The proofs exist in `injection-theory.md` and `theory-h4.md`, but not as paper prose. |
| **Figures (none exist)** | ⬜ | Plan:<br>• Fig 1: diagram of the expert prior, learned trust and exploration.<br>• Fig 2: gain–harm frontier against n, one panel per dataset.<br>• Fig 3: share of novel-pair positives against each method's score.<br>• Fig 4: Prop 1 simulation.<br>Use colour-blind-safe colours, white-at-zero heatmaps, and captions that stand alone. |
| Glossary and defined terms | ⬜ | Our internal names (BO, E1sh, PL-cal-λ, C7.5, Tier C1x) must not reach the paper. Define lift@k, novel pair, placebo-net and frontier. |
| Contributions list at the end of the intro | ⬜ | |
| Related work (put it second to last) | ⬜ | Draft from the novelty check once it's updated. |
| Limitations and discussion | 🟡 | The red-team list only. Main items: simulated experts, no real beliefs, artifacts we found and fixed. |
| Appendix A: tacit knowledge | ✅ (material) | `highlights.md`: the variance-ranking artifact, Bank's exploded features, strawman baselines we caught, exploration that turned out optimistic. Nanda explicitly wants this. |
| Detail sufficient to replicate | 🟡 | Briefs and pre-registration exist. No methods appendix yet. |

## 4. Feedback

| Item | Status |
|---|---|
| Mentor sign-off on narrative, then abstract, then outline | ⬜ ❓ Who is the mentor or advisor? |
| LLM critique ("colleague's paper, biggest problem?"), several LLMs, good papers in context | ⬜ This can start now on `narrative.md`. |
| A reader outside the project explains the contribution, why it matters and the evidence back to us | ⬜ |
| Two full editing passes | ⬜ |

## 5. Logistics and release

| Item | Status |
|---|---|
| Venue, deadline (time zone), page limit, template | ⬜ ❓ `PLAN.md` mentions only a possible NeurIPS D&B track. |
| Authorship order and who to include | ⬜ ❓ Peem, Krittat, others? |
| Anonymity | ⬜ The public mirror `PeemCS/founder-priors-RDL` shows Peem's username. Submit via anonymous.4open.science. |
| Code: LICENSE | ⬜ The mirror is public with no licence. MIT or Apache-2.0 suggested. |
| Code: runs on a fresh machine, README, demo notebook | 🟡 README exists. No fresh-machine test, no notebook. The Hillstrom data can't be redistributed, so give download steps. |
| NeurIPS checklist (if NeurIPS) | ⬜ |
| arXiv cs.LG endorsement | ⬜ ❓ Does Peem have an endorser? |
| Public release: tweet thread, blog post | ⬜ Later. |

## The five things that matter most next

1. **❓ Decide the paper's scope.** Either the 3-claim "safe injection" paper now, or wait for Existence and make it
   "experts help". Also: is PC-RFM still in the paper? The outline says yes, the narrative says no.
2. **The distilled claim 2 experiment** (pre-register first). It also adds the missing strong baselines: PPI++, a
   power prior, and a label-free rule for the PL weight.
3. **Verification pass:** re-implement the claim 1 audit headline blind, and C1x on Hillstrom; have Codex bug-check
   the codebase blind.
4. **Update the novelty check** for the three current claims. Learning-augmented algorithms is the biggest risk to
   claim 2's framing.
5. **A full bullet outline with a figure plan,** then the intro, with an LLM critique after each.
