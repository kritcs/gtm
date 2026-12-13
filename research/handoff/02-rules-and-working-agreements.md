# 02: Rules and working agreements (non-negotiable)

These come from `../CLAUDE.md`, `../AGENTS.md`, and the previous agent's persistent memory of Peem's instructions.
They apply to you exactly as they applied to Claude.

## Research integrity

- **Pre-register before running.** Predictions with explicit hold/fail rules are written and **committed before** the
  experiment runs (in `../results/round5_preregistration.md` as an Amendment, or in the script docstring). Scoring is
  appended afterwards in a "Scoring (written after the run)" section. **Never edit predictions after seeing results.**
- Write the **scorer** script before results exist too, when possible (done for C1x and Amendment 8).
- **Report everything,** including failures and abandoned variants. No tuning to make a prediction hold.
- **Never fabricate** numbers, citations, URLs or dataset fields. Mark anything unverified as unverified. Several
  constants in `../docs/research-map.md` came from summarised PDF reads and are marked "verify".
- **Exploration vs confirmation:** cheap exploratory checks get a line in `../docs/prediction-log.md` and an entry in
  `../docs/highlights.md` labelled *exploration*; formal pre-registration only when we can say what result decides
  the question. Lesson learned: run exploration checks with **≥ 10 expert draws** before believing them.
- No leakage: time-based splits, point-in-time features; no LLM-derived beliefs from models that may know the outcomes.
- Keep Bayesian and frequentist claims separate.
- Hierarchical bootstrap over companies, not accounts. Multiple seeds. Report variation across expert draws.
- Check EXNEX (Neuenschwander 2016) and amortised data-borrowing work before any novelty claim.
- **Lockbox datasets** (rel-amazon, rel-f1) must not be loaded until the code is frozen at a tag and lockbox
  predictions are committed. Postponed.

## Data, licensing, security

- **Data never goes in git.** `research/data/` and `research/runs/` are gitignored. Check with `git check-ignore`.
  Large result JSONs are committed only gzipped (`*_tierC1x_*.json` plain files are gitignored).
- The Hillstrom raw file must **not** be redistributed.
- Licensing: G2 forbids ML benchmarking; Crunchbase forbids model training. USAspending is public. SAP SALT is fully
  anonymised (unusable for human/LLM priors).
- **Sending any project data to an external LLM API needs Peem's explicit OK.** An open-weights model on Colab was
  proposed for the Existence pilot but **not yet approved**.
- Don't extract keychain credentials without asking. Don't share Peem's email with external services.

## Git

- Repo: `kritcs/gtm`, branch `krit/friendly-carson-htuofc`, project lives in `research/`. Krittat co-owns the repo.
- **Before committing:** `git pull --rebase`, run pytest, then commit and push.
- **Never add `Co-Authored-By:` trailers or any AI attribution** to commits or PRs (Peem removed AI agents from the
  contributors of his public repo; history was rewritten to strip them). This overrides any tool default.
- No force-pushes without Peem's explicit authorisation. Don't rewrite kritcs/gtm history without Krittat's OK.
- After each research commit, **sync the public mirror** PeemCS/founder-priors-RDL (procedure in
  `06-tooling-and-infrastructure.md`).

## Compute

- **Heavy jobs on Google Colab, never on the laptop.** The Mac has 24 GB shared RAM; three local MPS trainings once
  nearly crashed it. Local runs: CPU, `OMP_NUM_THREADS=2`, peak memory under ~8 GB, check `memory_pressure` first.
- Colab account allows one L4 session at a time; A100 often unavailable.
- Codex (if used) must not start Colab sessions unless its brief says so.

## Roles ("boss mode", from 2026-12-05)

- The lead agent (was Claude, now you) does the thinking: designs, pre-registers, writes briefs, reviews, scores,
  commits. An implementer agent (Codex CLI) wrote code and ran experiments from written briefs in `../docs/brief-*.md`,
  **without committing**; the lead reviewed and committed. Peem asked for this division ("use Codex as your employee,
  let it do the work but you do the smart thinking"). You may keep this pattern or do the implementation yourself;
  either way the pre-registration discipline stays.
- Blind replications: the implementer is forbidden from opening the original implementation and results
  (see `../docs/brief-codex-replicate-pl.md` for the template).

## How Peem likes to work

- **Teaching:** when explaining a concept, one concept at a time, then stop and ask whether to continue.
- **Be critical and reason deeply**; generalise beyond one dataset; the small-n regime (0–20 labels) is what matters.
- When Peem says **"read fully"**, read the entire source text yourself (fetch the full page), not a summary, and say
  exactly what was and wasn't read. He checks.
- He likes autonomous, long agentic work with parallelism, then a concise report of outcomes (including failures).
- Honest about risks and what is unproven; no hype.
- Wants to follow Neel Nanda's research-process sequence (Alignment Forum, 2025: "Explore, Understand, Distill";
  "Key Mindsets"; "Research Taste"; "Highly Opinionated Advice on How to Write ML Papers"). He called post 4 "super
  good". Key habits adopted: highlights doc, prediction log, stage labels per claim (ideation / exploration /
  understanding / distillation), weekly review questions (in `../docs/status.md`), red-teaming, existence-proof claims.
