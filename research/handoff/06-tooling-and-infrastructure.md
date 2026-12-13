# 06: Tooling and infrastructure

## Local environment

- Repo root: `/Users/peemmac/gtm` (kritcs/gtm). Research project: `/Users/peemmac/gtm/research`.
- Python: `research/.venv/bin/python` (numpy, scipy, torch, pandas, scikit-learn, relbench installed; package
  `fprior` installed editable via `pyproject.toml`).
- Tests: `cd research && OMP_NUM_THREADS=2 .venv/bin/python -m pytest -q` (43 passed at handoff).
- HTTPS from python.org Python on macOS:
  `export SSL_CERT_FILE=$(research/.venv/bin/python -c "import certifi; print(certifi.where())")`.
- Laptop: 24 GB unified RAM shared with other work. Local jobs: CPU, `OMP_NUM_THREADS=2`, < ~8 GB peak, check
  `memory_pressure` first. Anything GPU-heavy or > ~2 GB RAM → Colab.
- `gh` CLI is **not installed**; use `curl https://api.github.com/...` for read-only GitHub checks.
- Data: `research/data/` (gitignored): `raw/` (UCI Bank, Hillstrom; paths in `fprior/real_bank.py`),
  `relbench/` (via the relbench package cache), `interim/` (SBIR). Never commit data.

## Sign-ins: ask Peem, never work around them

The agent does **not** have Peem's credentials and must not look for them (no keychain extraction, no copying tokens).
When a sign-in is needed, **stop and ask Peem to sign in**, giving him the exact command to run:

- **Colab:** run `export SSL_CERT_FILE=$(.venv/bin/python -c "import certifi; print(certifi.where())"); .venv/bin/colab sessions`
  from `research/`. If it isn't authorised, the CLI prints an OAuth URL: **give Peem that URL (or ask him to run the
  command in his own terminal), and wait for him to finish signing in in the browser** before launching anything.
  Auth can also expire mid-run (always pass `< /dev/null` in scripts so it fails fast instead of hanging), so check
  `colab sessions` before long jobs and ask Peem to re-authorise if needed.
- **GitHub push** (kritcs/gtm and the mirror PeemCS/founder-priors-RDL): if `git push` asks for credentials or is
  rejected, ask Peem to sign in (e.g. `gh auth login` after installing `gh`, or his usual credential helper).
- **Anything costing money** (Colab compute units, paid APIs): confirm with Peem before starting.

## Google Colab (via the `colab` CLI)

```bash
cd /Users/peemmac/gtm/research
export SSL_CERT_FILE=$(.venv/bin/python -c "import certifi; print(certifi.where())")
C=.venv/bin/colab
$C sessions; $C usage          # list sessions, check compute-unit balance (~141 units around 11-26)
$C ssh -s <session> -- '<cmd>'
$C download -s <session> /content/runs/<name>/<file> runs/<name>/<file>
$C stop -s <session>
```
Gotchas (hard-won):
- Launch long jobs with `nohup ... & disown` over `colab ssh`; `colab exec` drops its client connection.
- **Colab reclaims a runtime with no client contact for ~15–20 min.** Keep a watcher that `colab ssh`es every ≤ 5 min,
  and sync checkpoints back every ~20 min (sessions were lost this way, with checkpoints).
- Only one `colab ssh` connection per runtime at a time (HTTP 429): the watcher must be the only poller.
- `pgrep -f X` inside `colab ssh` matches its own command line; use `[x]yz` patterns.
- Auth can expire mid-run; the CLI prints an OAuth URL that needs Peem. Pass `< /dev/null` so it fails fast.
- One L4 session at a time; A100 often unavailable. L4 fits 3–4 PC-RFM jobs; 4 RelBench ID-GNN jobs OOM on L4 high-mem.
- If the Mac was set to never sleep: `sudo pmset -a disablesleep 0` to undo.

## Codex CLI (the implementer used so far)

- New task: `codex exec -C /Users/peemmac/gtm/research -s workspace-write [-c sandbox_workspace_write.network_access=true] -o <outfile> "<prompt pointing to a brief>"`
- Resume: `codex exec resume <SESSION_ID> -c sandbox_mode=workspace-write -o <outfile> "<message>"` (the session id is
  printed in the log line "session id:").
- Briefs live in `docs/brief-codex-*.md`; they state the task, the files it may touch, what it must not open (for blind
  replications), stopping points ("stop and record questions before implementing"), and the report format.
- Codex never commits; the lead reviews the diff, runs tests, scores, commits.

## Git and the public mirror

- Commit flow: `git pull --rebase` → `pytest` → commit (plain message, **no AI attribution trailer**) → push.
- Public mirror of `research/`: https://github.com/PeemCS/founder-priors-RDL (public; no LICENSE yet). Its history was
  rewritten (11-26) to drop AI co-author trailers, so it doesn't share commit IDs with `git subtree split`. Sync by
  patches:
  ```bash
  SP=<scratch dir>; rm -rf $SP/patches
  cd /Users/peemmac/gtm/research
  git format-patch --relative=research -o $SP/patches <last-synced-sha>..HEAD -- .
  # in a clone of the mirror:
  git clone https://github.com/PeemCS/founder-priors-RDL $SP/mirror && cd $SP/mirror
  git am $SP/patches/*.patch && git push    # never force
  ```
  Last synced kritcs commit: **a8626bf** (paper-writing checklist). Verify with
  `diff -rq` excluding `.git .venv data runs __pycache__ .pytest_cache *.egg-info papers *_tierC1x_*.json`.
- Push credentials for the mirror were available in the previous environment; if pushing fails, ask Peem.

## Large result files

Round-5 result JSONs are committed **gzipped** (`results/round5_tierC1x_*.json.gz`, `results/round5_proj_*.json.gz`);
scorers read `.json` or fall back to `.json.gz`. Plain `*_tierC1x_*.json` are gitignored.
