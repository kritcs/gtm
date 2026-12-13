# START HERE: full handoff of this research project (written 2026-12-13)

You are picking up a research project that until now was run by Claude Code (Anthropic's agent), with OpenAI
Codex CLI used as the implementer. Peem (Stanford CS student, GitHub `PeemCS`) owns the project. This folder is a
complete transfer of state: what the project is, every result, every rule, the working memory of the previous agent,
the critique of where the project stands, and the next steps.

## Read in this order

1. `00-START-HERE.md` (this file)
2. `01-project-and-thesis.md`: what the project is, how it evolved, the four claims
3. `02-rules-and-working-agreements.md`: **non-negotiable rules** (research integrity, git, data, security,
   how Peem likes to work). Read before touching anything.
4. `03-results-ledger.md`: every experiment round, its predictions, verdicts and numbers, with file pointers
5. `04-where-we-stand-critically.md`: honest assessment: do we have claims, what hypotheses are actually tested,
   how rigorous the design is, which counter-arguments matter most
6. `05-next-steps-and-open-decisions.md`: what to do next, in priority order, and what only Peem can decide
7. `06-tooling-and-infrastructure.md`: environment, Colab, Codex, public mirror sync, gotchas
8. `07-lessons-and-tacit-knowledge.md`: artifacts and mistakes found the hard way (do not repeat them)
9. `08-file-map.md`: where everything lives in the repo
10. `09-glossary.md`: every internal abbreviation (BO, E1sh, PL-cal-λ, C7.5…)
11. `reference/README.md`: Neel Nanda's four research-process posts + paper checklist (full text, local only) and
    the exploratory scratch scripts recovered from Claude's session

**Sign-ins:** you have no credentials. When Colab or GitHub needs authorisation, stop and ask Peem to sign in
(details in `06-tooling-and-infrastructure.md`).

Then the project's own living documents (these are the sources of truth; this handoff summarises them):

- `../CLAUDE.md`: project rules and thesis (they apply to **every** agent, including you)
- `../AGENTS.md`: agent rules
- `../docs/status.md`: status + append-only work log (**append your own entries there**)
- `../results/round5_preregistration.md`: the current pre-registration with Amendments 1–8 and all scoring
- `../docs/highlights.md`: running list of the most interesting findings (newest first)
- `../docs/prediction-log.md`: informal predictions before each run, with outcomes
- `../docs/paper/narrative.md`: the compressed paper story (draft)
- `../docs/paper/writing-checklist.md`: paper-writing checklist (have vs missing)
- `../docs/existence-pilot.md`: design of the next decisive experiment (blocked on Peem's decisions)
- `../docs/injection-theory.md`, `../docs/theory-h4.md`: the theory (propositions and proofs)

## The state in five sentences

1. The benchmark audit (claim "Gap") is solid: on RelBench recommendation tasks a no-learning repeat+popularity
   heuristic reaches 40–107% of the best published score, and everything scores ≈ 0 on novel user–item pairs.
2. Injection experiments with *simulated* experts on real outcomes show learned trust (BO) is safe (harm ≤ 0.22 lift
   at every label count on four datasets), but the "pseudo-labels crowd out the data" counterexample was withdrawn
   once the baseline was made fair, and the new method idea BO+proj failed its pre-registered rule.
3. Simulated experts add nothing beyond a model trained on past outcomes, so **the core thesis (real experts know
   something the data doesn't, "Existence") has zero evidence**. It is the most important open question.
4. The exploration theorem (greedy targeting never corrects a wrong belief about an avoided segment) is proven but
   its novelty is unchecked.
5. Nothing is running. Everything is committed and pushed (kritcs/gtm branch `krit/friendly-carson-htuofc`, folder
   `research/`; public mirror PeemCS/founder-priors-RDL in sync as of commit a8626bf).

## Your first actions

1. Read files 01–09 above, then `../CLAUDE.md`, `../AGENTS.md`, `../docs/status.md`.
2. Run the tests: `cd research && OMP_NUM_THREADS=2 .venv/bin/python -m pytest -q` (43 passed last time).
3. Do **not** start new experiments until Peem answers the open decisions in `05-next-steps-and-open-decisions.md`
   (mainly: scope of the paper, and who the experts are in the Existence pilot). You may do the "no decision needed"
   items listed there.
4. Log what you do at the bottom of `../docs/status.md` → "Work log", signed "ChatGPT".
