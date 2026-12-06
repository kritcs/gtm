# Codex brief: C1 learning curves (round 5 Amendment 5)

Boss: Claude. You implement and run; you don't commit. Read `AGENTS.md`, `CLAUDE.md` ("The three claims"),
and `results/round5_preregistration.md` → "Amendment 5" first. **Amendment 5 is the spec. Do not change its rules.**

## Goal

Measure whether a learned reranker's accuracy on *new* (user, item) pairs improves as it gets more training users.
This tests the Gap claim: "more data of the same kind doesn't fix novel-pair prediction".

## Deliverables

1. `scripts/c1_learning_curves.py`, with CLI `--task {rel-hm,rel-avito,rel-stack} --fractions 0.1 0.3 1.0 --seeds 3
   --max-eval-users N --out results/c1_<task>`. It writes a JSON with one row per (task, fraction, seed, model, slice):
   MAP@12×100, number of users in the slice, and number of positives.
2. `results/c1_<task>.json` for all three tasks, plus a short `results/c1_learning_curves.md` table: rows are slices,
   columns are fractions, mean ± SE over seeds. **Report numbers only. No verdicts; Claude scores K1.**
3. A test in `tests/test_c1.py` for the slice definitions and for point-in-time correctness: features at a cutoff T use
   only rows with timestamp ≤ T. Use a tiny synthetic table.
4. Append a work-log line to `docs/status.md`.

## Must reuse

- Data loading, the RelBench metric, and the slice definitions in `scripts/audit_relbench.py` / `scripts/idgnn_slices.py`
  (strict novel = not repeat and not top-20 co-item; cold user). Import or copy faithfully; do not redefine.
- Category-novel needs the rel-hm `article` table (product_type). It is not on disk (`data/relbench/rel-hm/db` only has
  transactions). Fetch it through the `relbench` package into `data/relbench/rel-hm/db/` (gitignored). Avito and stack:
  report "n/a" unless a clean item category exists in tables already on disk.

## Model

- **Candidates per (user, timestamp):** repeat items, the top-20 co-items of the user's items, and the top-100
  recent-popular items. Report candidate recall per slice: if the candidates miss novel positives, that limits every
  model and must be visible.
- **Features, all computed from history ≤ the row's timestamp:** repeat count, days since last interaction with the
  item, co-item score, global popularity, last-week popularity, user activity count, item age.
- **Learner:** `sklearn.ensemble.HistGradientBoostingClassifier`, default parameters plus `max_iter=200` and
  `early_stopping` on a validation split of the training users. Fixed seeds.
- **Training labels:** the task's train split. Use the val split only for early stopping. Score on test.
- **Learning curve:** subsample training users at 10%, 30% and 100% (3 seeds for 10% and 30%, 1 for 100%). The same
  evaluation users and the same full history are used for all fractions.
- Also report the no-learning `repeat → recent-pop` heuristic from the audit as a fixed reference row.

## Limits

- `export OMP_NUM_THREADS=2`. Peak RAM under ~8 GB. If a task is too big, cap the evaluation users with
  `--max-eval-users` (20,000 default) and the training users at 100% to ≤ 200,000. Report any cap in the md.
- No Colab. No changes to `fprior/` shared modules. No git commits.
- If something in the spec turns out to be impossible or ambiguous, stop and write the question at the top of
  `results/c1_learning_curves.md` instead of guessing.

## Done means

All three tasks run end to end, tests pass (`.venv/bin/pytest -q`), and your final message lists: the files changed,
runtimes, peak memory, any caps, and anything you were unsure about.
