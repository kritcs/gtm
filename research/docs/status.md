# Research status and handoff (updated 2026-11-26, ~03:45)

Read this first when picking up in a new session. Background: `../CLAUDE.md`, `../PLAN.md`, `research-map.md`.

## Results so far (all committed under `results/`)

| Result | File | One-line takeaway |
|---|---|---|
| M0 sanity ladder | `m0_sanity.md` | Oracle founder helps CPR-LP at n = 0–20 (gate passes) |
| M1 PC-RFM v0 | `m1_pfn_v0_final.md` | H1/H2 hold in sim; vs CPR-LP: ties with good founders, ahead with bad ones |
| Relational baselines | `rel_baselines.md` | Novelty knob works; plain CPR-LP can't use product similarity |
| CPR-LP-rel | `rel_cprlp.md` | Learned coefficient on similar-adopters: 0.59 for near-clones, 0 for new categories |
| H4 exploration | `explore_h4.md` | Greedy never fixes a wrong belief about an avoided segment; Thompson partly does |
| H4 robust prior | `explore_h4_robust.md`, `robust_ladder.md` | Student-t segment prior: washout 7/10 vs 5/10, error halved, neutral elsewhere; greedy still stuck → "robust prior + exploration" |
| **Real outcomes (UCI Bank)** | `real_bank.md` | R1–R3 hold: both models gain with good founders, lose little with bad ones |
| **Placebo priors** | `placebo_bank.md`, `diag_placebo_selection.md` | CPR-LP passes. PC-RFM gains ~0.3 lift even with shuffled beliefs → its "bad-founder advantage" is mostly being a better few-label learner, not trust. Same-model noise-belief control now standard |
| Sim-to-sim stress | `stress_sim.md` | PC-RFM robust to most shifts; weak when segments are pure interactions (fix: `--random-seg`) |
| **RelBench audit** | `audit_relbench.md`, `docs/benchmark-audit.md` | No-learning repeat+popularity heuristic = 93% / 88% of best published MAP; novel pairs (82–93% of positives) scored ≈ 0 by everything |
| Novelty check | `docs/novelty-check.md` | A partly anticipated (EXNEX etc.), B novel, C defensible vs PFNs4BO, D a proposition |
| **Round 4 graph PC-RFM (v0g)** | `round4_preregistration.md`, `eval_v0g.md` | G3/G4 fail: v0g ignores its graph features; one-hop and PPR label features correlate only ~0.05 with the truth, and **CPR-LP gains nothing from its graph in the simulator either** → no simulated result may be credited to the graph |
| Pre-registrations | `m2_preregistration.md`, script docstrings | M2 (v1/v2), H4, real_bank, placebo, stress, audit, SBIR |

## Goals and stages (2026-12-06; Nanda's three tiers, reviewed weekly)

- **Goal (months):** show on real data that an expert's injected belief adds value on new outcomes beyond the tables,
  without crowding out the data (claims 3 and 4, with claim 2 as the explanation).
- **Sub-goal (next ~2 weeks):** find out fast whether the project is doomed: red-team Tier C1 (Amendment 7), then an
  Existence pilot with real elicited beliefs.
- **Objectives (days):**
  1. Highlights doc, prediction log and these goals. Done.
  2. Tier C1x: past-outcome baselines, mean ranking, fixed features, a fair PL. Codex is running it.
  3. Why do shuffled experts gain? Mostly answered: the variance effect plus Bank's exploded features. C1x confirms or
     refutes.
  4. Blind re-implementation of the PL harm. Codex is running it.
  5. 150-word narrative, draft abstract and section titles: `docs/paper/narrative.md`.
  6. Existence pilot design. Needs Peem to say who the experts are.

**Stage of each claim:**

| Claim | Stage | Why |
|---|---|---|
| Gap | exploration | C1 isn't measurable yet (candidate recall of novel positives is too low) |
| Mechanism | understanding | sound in the Gaussian model; real-data evidence is under red-team |
| Robustness | understanding | its main counterexample (PL) may be a strawman; C7.5 decides |
| Existence | ideation | zero real beliefs |

**Rules:** exploration means cheap checks, a line in the prediction log and an entry in the highlights doc, with no
formal pre-registration. Pre-register only when we can say what result would decide the question. The lockbox is
for the very end. Before each Codex run, write down what we expect to learn. If 4 hours pass without running any code,
do a quick experiment.

**Weekly review questions:** What is my goal? What took the most time? What blocked me? What mistakes did I make, and
how do I avoid repeating them? What am I confused about? Am I missing something?

## Running now (as of 2026-12-06)

- Codex: Tier C1x (`docs/brief-codex-tierC1x.md`) and the blind PL replication (`docs/brief-codex-replicate-pl.md`),
  in parallel.
- Public mirror of `research/`: https://github.com/PeemCS/founder-priors-RDL. Its history was rewritten on
  2026-11-26 to drop Claude co-author trailers, so it no longer shares commit IDs with `git subtree split`. To
  sync: clone the mirror, then for each new commit touching `research/`, apply
  `git format-patch --relative=research -1 <sha>` with `git am` (no Claude trailers), and push without force.
  Do not add Co-Authored-By: Claude to any commit.

## Next steps (agent plan, 2026-12-05; run autonomously, log every step in the work log)

Phase 1 (local, CPU): Tier A of round 5.
  1a. `scripts/round5_tierA.py`: Gaussian world, weight-space exact risk (O(N n d)), all linear methods + MC for
      evidence-averaged ones (BO-H, BO-MIX). Score P1, P2a, P5 (Tier A part), P14 (Tier A part).
  1b. Log deviations BEFORE looking at results (oracle definition in Tier B, P1 restricted to linear estimators).
Phase 2 (local): `fprior/inject.py` (one IRLS/Laplace solver; methods as priors / pseudo-data) + tests.
Phase 3 (local): minimax-regret trust (BO-MMR) and P11 on the existing Bank/Hillstrom harness.
Phase 4 (local): Tier B (sim_rel extension: hidden attribute, 3 dims, 2 relations); score P2b-P10, P12-P13.
Phase 5 (local + Colab): C1 learning curves on the RelBench development tasks; then Tier C1 (aggregated features).
Phase 6: freeze code at a tag, commit lockbox predictions, run the lockbox once.
Needs Peem: only the LLM-API decision for C3a (public SBIR text). Everything else proceeds.

## How to pick up Colab

```bash
cd /Users/peemmac/gtm/research
export SSL_CERT_FILE=$(.venv/bin/python -c "import certifi; print(certifi.where())")
C=.venv/bin/colab
$C sessions; $C usage
$C ssh -s pfn-f -- 'for f in pfn_v1 pfn_v1_nf pfn_v2 pfn_v2_nf; do echo $f; tail -n1 /content/runs/$f/log.jsonl; done'
for r in pfn_v1 pfn_v1_nf pfn_v2 pfn_v2_nf; do mkdir -p runs/$r; for f in model.pt log.jsonl config.json; do $C download -s pfn-f /content/runs/$r/$f runs/$r/$f; done; done
$C stop -s pfn-f
.venv/bin/python scripts/eval_pfn_rel.py --ckpt runs/pfn_v1/model.pt --ckpt-nf runs/pfn_v1_nf/model.pt --ckpt-v0 runs/pfn_v0/model.pt --out results/m2_pfn_v1.md
.venv/bin/python scripts/eval_pfn_rel.py --ckpt runs/pfn_v2/model.pt --ckpt-nf runs/pfn_v2_nf/model.pt --ckpt-v1 runs/pfn_v1/model.pt --out results/m2_pfn_v2.md
```

## Gotchas

- `colab exec` drops its client connection on long runs (even with `--timeout 0`); training continues on the VM. Poll with `colab ssh`.
- One L4 session at a time on this account; A100 was unavailable.
- Real-data tiers must randomly relabel category indices per market (PC-RFM can otherwise score by index coincidence).
- `research/data/` is gitignored (SBIR CSV 367 MB, RelBench, Bank). Never commit data.
- If the Mac was set to no-sleep: `sudo pmset -a disablesleep 0` to undo.

## Work log (append only; every agent)

- 2026-11-24 22:50 — Claude: handed SBIR (track A) and benchmark-audit extension (track B) to Codex; see docs/handoff-codex.md. Claude keeps PC-RFM / Colab (v1/v2 eval + M2 scoring, round 2: v0.1 random-seg, no-founder, founder tokens, rho-min -1).
- 2026-11-25 00:55 — Claude: SBIR pipeline (outcomes → details → stats) finished for the full cohort; data in data/interim/ — Track A ready for Codex. Colab session pfn-f was reclaimed before v1/v2 checkpoints were downloaded (lost ~11.6 units). Relaunched v1, v1-nf, v2, founder-tokens on new L4 session pfn-r (commit f505a52; note: not dda1d0e as pre-registered — sampler refactor, same distribution) with checkpoint sync every 20 min to runs/<name>.sync/.
- 2026-11-25 02:50 — Claude: pre-registered founder-token eval (scripts/eval_pfn_tok.py, T1–T5; commit 2dea623) and round 2 (results/round2_preregistration.md, Q1–Q4; commit 8919ff2). Rerun on pfn-r at step ~7.5k/20k, ETA ~04:45; round 2 (v0.1, v0.1-nf, v0.2-rho, v2-nf) launches right after.
- 2026-11-25 05:35 — Claude: rerun finished; all four checkpoints local (runs/pfn_v1, pfn_v1_nf, pfn_v2, pfn_tok). M2 scored (results/m2_preregistration.md): P2, P4, P6 hold; P1 (founder value not larger in new categories), P3 (worst −0.33), P5 (v2 helps only at e = 1, n = 0) fail. Founder tokens (results/m2_pfn_tok.md): T2/T4/T5 hold, T1/T3 fail; bank R1–R3 hold; same-model segment-noise control shows its bank edge is learner quality, not founder use, and v0's NC3 'inverted founder cost' disappears under a segment-shuffle null (results/bank_noise_control_tok.md). Round 2 (v0.1, v0.1-nf, v0.2-rho, v2-nf; commit 8919ff2) training on pfn-r, ETA ~09:00, synced every 20 min.
- 2026-11-25 10:10 — Claude: round 2 scored (results/round2_preregistration.md: Q1c/Q2/Q3b/Q4 hold; Q1a/b fail — random-seg closes ~35% of the S2 gap; Q3a fails in the positive direction — rho-min −1 model learns to invert inverted founders; Q3c fails). Round 3 on A100 (results/round3_preregistration.md): seg-cross embedding does not change the S2 gap (S1 fails); seed replicates show the S2 gap and all M2 verdicts are stable across training seeds (S3, S4 hold); v0.3 bank R1–R3 hold. Colab balance 156.65; no session running.
- 2026-11-25 14:10 — Claude: took Tracks A and B back from Codex (never started; handoff marked superseded). SBIR eval scored (results/sbir_eval.md: SB1 fails — keyword beliefs add nothing; SB2 partly fails — funding rule beats pooled on funding-agency purchases; SB3 holds on point estimate only; popularity best on new-agency purchases); SBIR row in sim_calibration.md (base rate ~9× below training range); 0/50 hand-checked purchases are R&D (docs/sbir-pipeline.md). Audit extension (results/audit_relbench_ext.md, commit 0d435b4 pre-reg): repeat+pop = 63%/107% (rel-trial), 40%/76% (rel-stack) of best published; E1–E3 fail, E4 holds. Published ID-GNN on rel-hm reproduced exactly (2.81; Colab L4 ~9 units): I1–I3 hold, 99.8% of hits are repeats, novel MAP 0.00 (results/idgnn_slices.md). Colab balance 147.49, no session. Gotcha: `pgrep -f X` over `colab ssh` matches its own command line — use `pgrep -f '[i]dgnn'`-style patterns.
- 2026-11-25 16:40 — Claude: ID-GNN extension (pre-reg 276f94e; results/idgnn_ext_scoring.md). rel-stack reproduced (13.38, 10.89; J1 holds, J3 holds, J4 1/2); exploratory: 91% of ID-GNN hits on user-post-comment are the user's own threads, own-thread heuristic = 78% of ID-GNN (scripts/audit_stack_ownthread.py). rel-trial: NaN loss from epoch 1 twice (second time fresh cache) — J1 fails as 'could not reproduce', J2/J4 not scored; not pursued. Colab sessions all stopped. Gotcha: running 4 RelBench ID-GNN jobs at once on L4 high-mem (52 GB) OOM-kills the rel-trial ones.
- 2026-11-25 18:15 — Claude: doing all four next steps. (1) Paper section draft `docs/paper/sec-audit.md`. (2) Founder cohort v0.2 (`docs/cohort/`: analysis-plan, irb-packet, updated form/description; `scripts/cohort_scrub.py` + tests; `scripts/cohort_power.py` → results/cohort_power.md): evaluating on founder-chosen later contacts has ~15% power even at 50 companies; a 40-account randomized slice gives 56% / 76% at 30 / 50 companies → target 40–50 companies. (3) Round 4 graph-aware PC-RFM v0g (`--graph`; pre-reg results/round4_preregistration.md, commit b99ddd1) training on Colab L4 session pfn-4 (A100 unavailable), synced every 20 min by scratchpad sync_any.sh, which stops the session at step 20000. (4) Second real tier Hillstrom (`load_hillstrom`, `real_bank.py --dataset`): H1 fails (3–4/5 cells), H2 fails narrowly (−0.21 at ρ = −0.5, n = 5), H3 holds 24/24 — sim-to-real replicates. Real-outcome fine-tuning (`scripts/finetune_pfn.py`, pre-reg results/finetune_preregistration.md F1–F6) running locally on CPU (4 models).
- 2026-11-25 21:50 — Claude: fine-tuning scored (results/finetune_preregistration.md): F1/F2/F3/F5/F6 hold, F4 fails as expected. In-domain Bank gain (+0.61 lift) is population-specific: fine-tuned models learn the segment size–rate relation, which flips sign between Bank (−0.36) and Hillstrom (+0.37); cross-dataset fine-tuning gives nothing. Round 4 (v0g) lost three Colab sessions (Mac sleep re-enabled → no keepalive → runtime reclaimed after ~15–20 min; DNS outage; CLI auth expiry); now training locally on MPS (runs/pfn_v0g, _nf, _s2; caffeinate keeps the Mac awake while they run; logs in the session scratchpad). Colab balance ~141.
- 2026-11-26 03:45 — Claude: round 4 part 1 scored. Main v0g (local MPS) done; G3 (+0.024 ± 0.015) and G4
  (+0.004 ± 0.014) fail. Diagnostics (`scripts/diag/`): v0g ignores its graph on its own prior; neighbour-label
  signal corr ≈ 0.045 (PPR up to α = 0.95: ≈ 0.05); CPR-LP with graph vs no graph/permuted graph: ≈ 0 on S0 and S2.
  The graph is unlearnable at n ≤ 20 in this simulator, and the round-4 premise was wrong. Colab nf/s2 resumed on
  `pfn-4e` (`train_pfn.py --resume`, now with exact-resume checkpoints).
- 2026-11-26 06:45 — Claude: round 4 part 2 scored. G1 (−0.119) and G2 (−0.080) fail; G5 fails at n = 5 (1.4 SE);
  G6 (Bank R1–R3) and G7 (seed 2 within 0.001) hold. v0g not adopted. Research folder mirrored publicly to
  PeemCS/founder-priors-RDL; README rewritten as a project overview.
- 2026-12-05 — Claude: Bank no-label lift resolved (rare-category preference; `results/diag_bank_nolabel.md`).
  Scope widened to expert priors in RDL. Wrote `docs/injection-theory.md` and `results/round5_preregistration.md`
  (P1-P10); Tier A exact-risk check passes (`scripts/theory_injection_check.py`). Nothing running.
- 2026-12-05 — Claude (autonomous): round 5 Phase 1-3. Tier A scored: P1, P2a hold; P14 fails (anti-correlated experts
  help once trust flips sign). New in Tier A: GE can't inject novel directions; pseudo-labels overwrite features.
  `fprior/inject.py` (logistic solver) + 6 tests. P11 (minimax-regret trust) fails: not domain-adaptive; n = 0 threshold
  unreachable. Next: Tier B (extend sim_rel).
- 2026-12-05 — Codex: checked the C1 split files and found that the official validation users and training users differ. Recorded the early-stopping question in `results/c1_learning_curves.md` and stopped before implementation or experiment runs as directed by the brief. The Stack training parquet is also missing locally.
- 2026-12-05 — Codex: implemented and ran C1 on H&M, Avito, and Stack after Claude resolved early stopping to use all official validation users. Retrieved the H&M article table and Stack train split through RelBench. Wrote the three task JSONs and `results/c1_learning_curves.md` with candidate recall and caps. Withdrew and archived the initial Stack run and partial H&M run after finding a co-item tie-order mismatch, then reran with the audit's ordering. All 31 tests passed. Final runtimes and peak RSS: H&M 349.69 s / 5.28 GiB, Avito 233.96 s / 4.80 GiB, Stack 2.19 s / 0.39 GiB.
- 2026-12-05 — Codex: checked the Tier C1 brief against the pre-registration, protocol, loaders, solver, and local schemas. Recorded split, feature eligibility, scoring-arm, cap, and uncertainty questions in `results/round5_tierC1.md`. Stopped before implementation, downloads, or experiment runs as directed by the brief.
- 2026-12-05 — Codex: implemented and ran round 5 Tier C1 under committed Amendment 6. Fetched the three missing RelBench tasks and required entity/event tables. Verified 48,150 rows and 33 passing tests. Stack contributes L only because its allowed fields have no categorical dimension. Wrote the paired tables, feature and sampling limits, and per-dataset timing and RSS in `results/round5_tierC1.md`. Peak final-run RSS was 2.08 GiB. Claude scores the predictions.
- 2026-12-06 — Codex: implemented and ran Tier C1x under committed Amendment 7. Wrote all four result JSONs and the paired lift, AUROC and feature audits in `results/round5_tierC1x.md`. Validated 105,000 rows, including 9,000 exact matches to the registered Tier C1 p-ranking rows. All 39 tests passed. Runtime and peak RSS: Trial 43.02 s / 0.54 GiB, Bank 460.52 s / 0.46 GiB, Hillstrom 217.51 s / 0.33 GiB, H&M 210.54 s / 2.64 GiB. Bank and Trial emitted finite-result NumPy `slogdet` warnings. Predictions are pending Claude's scoring.
- 2026-12-06 — Claude: red-teamed Tier C1 (Amendment 7). Codex ran Tier C1x and, separately, a blind re-implementation of the Bank PL result (`results/replicate_pl_bank.md`; Codex's work, logged by Claude). Scored C7.1–C7.6: C7.1–C7.4 hold, C7.5 and C7.6 fail → "fake labels crowd out the data" withdrawn as stated; simulated experts add nothing beyond past outcomes where there is no shift. Process docs added: `docs/highlights.md`, `docs/prediction-log.md`, `docs/paper/narrative.md`, `docs/existence-pilot.md`.
- 2026-12-06 — Codex: reviewed Amendment 8 and recorded the question about standard errors for W90 and the across-expert SD in `results/round5_proj.md`. Paused before implementation and experiment runs as directed by the brief.
- 2026-12-06 — Codex: after Claude clarified the SE rule, implemented and ran Amendment 8 on Trial, Bank and Hillstrom. Wrote 162,000 rows across three gzipped JSONs and independently verified all 135 report rows in `results/round5_proj.md`. All 10,800 comparable rows matched Tier C1x exactly, and all 43 tests passed. Runtime and peak RSS were 181.08 s / 0.51 GiB for Trial, 1676.26 s / 0.37 GiB for Bank and 669.74 s / 0.28 GiB for Hillstrom. Trial and Bank emitted NumPy `slogdet` warnings, and every reported metric was finite. Claude scores the predictions.
- 2026-12-06 — Claude: scored Amendment 8 (BO+proj; run by Codex, 30 expert draws). A8.1 and A8.3 hold; A8.2, A8.4, A8.5 and A8.6 fail → BO+proj dropped per the pre-registered decision rule. Post-hoc hypothesis recorded: under mean ranking, only the prior's direction matters at n = 0.
- 2026-12-13 — Claude: wrote `handoff/` (00–09 + PROMPT-for-chatgpt.md), a full transfer of state, results, rules,
  memory and next steps for a ChatGPT/Codex lead agent taking over. Pointer added at the top of AGENTS.md. Also
  2026-12-08: `docs/paper/writing-checklist.md` (Nanda post 4 + his linked checklist). Nothing running.
- 2026-12-13 — ChatGPT: Completed the lead handoff reading and reviewed the audit, scoring, theory and Existence pilot. The 40–107% comparison uses the original RelBench paper. Stack novel MAP contradicts the blanket near-zero claim. Amendment 8 redraws beliefs with the label seed, so W90 and spread describe averages over different experts. Recommended testing real beliefs against both a strong no-expert baseline and matched shuffles on a time-safe novel slice. Literature review preliminary. No experiments, code changes, lockbox access or compute purchases. Tests passed twice (43 tests, three NumPy slogdet warnings each time). Awaiting plan approval.
- 2026-12-13 — ChatGPT: Reviewed 16 full papers, revisited Nanda's research process and examined the CS224W TG-JEPA write-up. Proposed separating retrieval, repeat competition and first-time ranking, then testing target-specific advice against strong history, semantic features and matched swaps. Proposed a development feasibility check for first-time dependency adoption. Registry dates and event counts remain unverified. Moved the clinical classification pilot to backup because later results posting alone cannot establish a clean forecasting date. Review and proposed designs saved locally for discussion. No experiments, preregistration changes, code edits, lockbox use or paid compute. 43 tests passed with three NumPy slogdet warnings. Awaiting approval.
- 2026-12-15 — ChatGPT: Discovery sprint local checkpoint. Committed and scored registrations 1–11 in results/sprint48.md, including all failed gates and implementation stops. Rust 90-day and annual screens failed. Replayed H&M and Stack saved lists, checked graph reach, replaced unseen H&M slots, trained history controls on separate earlier launches and tested the two-choice feedback bound. Scored TG validation controls and time blocks. Optional T9 adapter tested on synthetic data only. No Colab resources started, external LLM use, expert elicitation or lockbox access. Per-market data and logs stay ignored. Next priority is a credible stronger candidate generator and a time-clean real advice source.
- 2026-12-15 — ChatGPT: Scored registration 13. Equal-size retrieval follow-up found an advantage over swapped early buyers but a substantial loss to activity and department controls. Added results/sprint48_decisions.md and reproducibility notes. 48 tests passed with the external TG fixture and three known NumPy warnings. T9 paid neural run unscored. No external communications or lockbox access.
- 2026-12-15 — ChatGPT: Registration 14 independently reproduced H&M four scores. The uniform reference prediction failed and Stack gained just two hits. Updated decision report and ledger. Local checkpoint includes 13 scored registrations plus one pending GPU comparison, with the full suite passing (48 tests including the optional fixture, three existing warnings). No sprint job currently running.
- 2026-12-15 — ChatGPT: Discovery registrations 15–19 scored in results/discovery_sprint.md. Used two sequential T4 jobs for retrieval. Registration 17 showed how a refit-only control can explain the gain. Delayed audit replay produced fewer than five expected actionable switches across 728 launches. Added docs/paired-advice-pilot.md and tested the packet workflow with synthetic fixtures. No real advice solicited, protected outcomes inspected or external LLM used. Wiki T9 training in progress after an initial extraction-directory failure, under the confirmed 20-unit total.
- 2026-12-15 — ChatGPT: Added and scored the discovery 20 feasibility screen. A perfect chooser could gain only 40 hits in 14,560 tower decisions. Recommend a partner feasibility screen on historical launches before recording any beliefs. No participant contact. T9 continues on a single T4.
- 2026-12-15 — ChatGPT: Scored T9 and the preregistered duration follow-up T10–12. T9 and T11 failed. Selection and matched-duration comparisons give different masking effects. Original TG revision verified via GitHub. Both T4 sessions completed and stopped. No active assignments, last balance 85.87 from 88.38. No benchmark test scoring, lockbox access, real elicitation, external LLM or purchases. Summary and next decision in results/discovery_sprint.md. Full suite passed with external TG fixtures, 55 tests and three existing NumPy warnings.
- 2026-12-15 — ChatGPT: Wrote docs/exploration-sprint.md for the next 48-hour pass. Prioritized audience-level feasibility per question, independent archived forecasts and a prospective study gate. Checked public archive metadata and codebook only. No new outcomes scored at planning time.
- 2026-12-15 — ChatGPT: Scored audience registrations 22–25. Independently verified twelve pooled and date-specific cells. Generated ten local retrospective illustrations with no outcome inputs and a synthetic offline demo. Added unsent feasibility checklist. No external model calls, lockbox, participant contact, paid compute or real advice elicitation.
- 2026-12-15 — ChatGPT: First 48-hour pass checkpoint, all 12 Astra assignments returned in waves. Registrations 22–30 scored. Research files in results/audience_sprint.md, docs/audience-checkpoint.md, docs/audience-related-work.md, docs/partner-feasibility.md and docs/exploration-sprint.md. Signed identifier sensitivity eliminated selected flags with no forecast changes. All 106 tests passed including TG fixtures, three existing NumPy slogdet warnings. No outreach, paid compute, lockbox or external LLM data sharing. Ongoing time-bounded continuation runs every four hours on this device through 17 December 12:39 UTC. For the next session review the decision memo's remaining work. Prioritize a rolling equal-card comparison on the two sources using only completed origin histories, registration 26 exports and the card display schema. Keep the automatic deployment rule separate from the hindsight-selected hurdle. The remaining observations are reused development data. Preserve the stopping rule and no further agent fan-out.
- 2026-12-16 KST — ChatGPT: Continued the 48-hour pass on the owner's explicit request for parallel agents. Multiple Astra waves handled rolling cards, retrieval replays, theory and counterexamples, independent implementations, overlap and drift, related work, a new archive search, time checks, graph baselines, exchange controls, sensitivity, economic bounds, independent review and a shadow pilot tool. Registrations 31–39 in results/field_sprint.md and 40–47 in results/belief_sprint.md were committed before their deciding runs. The duplicate-key and timestamp input stops were recorded and fixed. Independent calculations reproduced 75 comparisons and all 23,373 MovieLens Beliefs labels and keys, plus the fixed-budget checks. The archive's checksums and time semantics need the caveats in the ledger. Human forecasts help on stars conditional on recording, with 74 selected test records. 447 changed choices gave 3 gains and 3 displacements. No claim about live advice timing or founders. The last four-slot follow-up failed. Retire MovieLens tuning. Read docs/field-decision.md and docs/field-brief.pdf. The proposed pilot in docs/belief-pilot.md has only synthetic evidence. The freeze, digest check, response masking, paired wrong-account control and sharp missingness bounds were exercised locally. No invitation, participant data, paid resource, external LLM sharing or reserved dataset access. Outputs and data remain ignored. The previously recorded local continuation could not be independently verified via the current scheduler interface. No duplicate schedule created.
- 2026-12-16 KST — ChatGPT: Priority for the remaining exploration window ending 17 December 12:39 UTC is to challenge the proposed two-target pilot with credible zero-label baselines and a precision and cost screen at the company level. Use a separate registration for any quantitative experiment. For new public evidence prioritize a direct probability forecast for the same action and horizon, an independently timestamped receipt and coverage of all eligible entities. Check overlap with the previously failed archive screens first. Do not change the failed MovieLens gates or assume access to a partner. No outreach or paid compute authorized by this design.
- 2026-12-16 KST — ChatGPT: Completed the company-level precision and cost sensitivity in registration 48. All three synthetic design predictions hold. Distinguish assumed company win frequency from empirically measured opportunity. Under the illustrative q=.20 and r=.70 case, power is only 23.4% for 50 independent firms at zero cost. Use the five-firm design for feasibility only. The next outstanding measurement issue is a credible frozen automatic comparator with zero local labels. Check new archives only if they supply pre-action timestamps and a directly relevant forecast. Avoid further MovieLens variants. No participant or dataset changes. Research tree and mirror matched at ac20bef/d834aca after publication of the two-page brief. Site-independent PDF links and synthetic pilot outputs checked. Suite after adding the planner had 239 passing tests, 16 passing subtests and three existing NumPy warnings.
- 2026-12-16 KST — ChatGPT: Owner requested a new six-hour pass with tens of Astra subagents. Started 02:08 KST, horizon 08:08. See results/six_hours.md. Live public graph clock starts at 02:27 KST. Avoid accessing or changing the live files while the collector is running. No outreach, paid compute, external model sharing or reserved data. New archive screens run in parallel on documentation, and there will be no MovieLens retuning.
- 2026-12-16 KST — ChatGPT: Six-hour pass checkpoint, about 03:13 KST. Registrations 50–59, including amendments 54a, 55b and 58a, scored in results/six_purchase.md, six_transfer.md, six_confirm.md, six_attendance.md and six_verification.md. Better forecasting survived the household time check. C1 stayed unresolved, and free fitting hurt at 5–20 labels. The attendance archive adds separate recorded outcomes. The new docs/automatic-pilot.md workflow and verification queue ran on fictional inputs only. No founder, donor firm or outcome provider has been enrolled. The registered public graph collector in 49 is still active, with two pre-outcome hash receipts published. Do not restart it or score provisional outcomes. Expected final read just after 07:57:30 KST for an 08:08 KST close. No Colab units, external private model calls, prohibited archives or contacts.
- 2026-12-16 KST — ChatGPT: At 03:54 KST four of eight scheduled HN cohorts are frozen, totaling 117 eligible posts and 25 slots, with no failed item reads. No follow-up checks yet. The archive decision brief is in docs/six-hour-brief.pdf. All three pages were rendered and source links checked. The automatic workflow rehearsal passed with 427 tests and 93 subtests in the full suite. The observed unknowns remain unknown. No new experiment while waiting.
- 2026-12-16 KST — ChatGPT: Registration 49 closed after the collector finished. Scored at 10:33 KST, after the planned 08:08 close. All eight snapshots had earlier receipts. The seventh follow-up failed with a ValueError logged after its deadline. Left all 26 outcomes unknown plus one unresolved story in another window. Independently checked 15 stored file hashes, historical receipts and policy totals and bounds in 17 summaries. All four predictions unresolved. No backfill. The existing feed ties score among confirmed hits. Results and decision in results/six_hours.md. No paid compute, participant outreach, external private data sharing or lockbox access. Prioritize the feasibility of a genuine independent founder comparison.
- 2026-12-16 KST — ChatGPT: Continued after the six-hour experiment at the owner's request. Independent review confirmed the live score. Found that the two-comparison verification tool cannot certify the proposed five-comparison gate. Registering 60 as a synthetic software and logic check. No external data collection, retuning or contact.
- 2026-12-16 KST — ChatGPT: Registration 60 was frozen in 43764fc and 5162240. J1–J5 passed all 21 synthetic checks. Verified the fictional CLI run and byte-identical legacy scores. The prior two-control queue can miss disputed records. The new scripts/belief_joint.py uses the same digest-checked snapshot as the scorer and optimizes all complete required comparisons together. The general 5m+5 and 15m+floor((4m+5)/3) bounds in results/joint_verification.md concern optimistic proofs of an attainable strict win under arbitrary deterministic lists. Independent mathematical review checked the argument. These bounds are separate from the empirical program. Next bottleneck is the availability of historical donor companies and real pre-invitation founder forecasts with independently tracked starts. No one enrolled or contacted. No paid compute.
- 2026-12-16 KST — ChatGPT: Wrote docs/third-party-plan.md before the new pass. Prioritize a third-party archive with verified forecast timing and an identification review of the live pilot. No contact, paid compute or fresh outcomes in the planning phase.
