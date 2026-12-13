# Reference material saved from Claude's session scratchpad

## `nanda/`: Neel Nanda's research-process sequence (full text). Local only, gitignored
Re-downloaded 2026-12-13 through the LessWrong GraphQL API (full post HTML converted to text) and the Google Docs
text export. These are someone else's writing, so they are **not committed** (the repo has a public mirror). The
files stay on this machine. To re-download, see the snippet at the bottom.

| File | Source |
|---|---|
| `1-explore-understand-distill.txt` | "How I Think About My Research Process: Explore, Understand, Distill", alignmentforum.org/posts/hjMy4ZxS5ogA9cTYK |
| `2-key-mindsets.txt` | "My Research Process: Key Mindsets: Truth-Seeking, Prioritisation, Moving Fast", alignmentforum.org/posts/cbBwwm4jW6AZctymL |
| `3-research-taste.txt` | "My Research Process: Understanding and Cultivating Research Taste", alignmentforum.org/posts/Ldrss6o3tiKT6NdMm |
| `4-how-to-write-ml-papers.txt` | "Highly Opinionated Advice on How to Write ML Papers", alignmentforum.org/posts/eJGptPbbFPZGLpjsp (Peem: "super good") |
| `5-paper-writing-checklist.txt` | "My Checklist for Writing ML Conference Papers" (Google Doc linked from post 4) |

How they were applied to this project: `../../docs/highlights.md`, `../../docs/prediction-log.md`, "Goals and stages"
in `../../docs/status.md`, `../../docs/paper/narrative.md`, `../../docs/paper/writing-checklist.md`, and
`../04-where-we-stand-critically.md`. Earlier in the session Claude also read a Google-Docs draft of post 1
(longer than the published version); it was not saved.

## `scratch-scripts/`: throwaway scripts recovered from the session transcript (committed)
The scratchpad itself was wiped by macOS temp cleanup; these were rebuilt from the exact text Claude wrote. They are
**exploratory, not pre-registered**, and some hard-code paths or Colab session names from that time.

| File | What it was for |
|---|---|
| `expressiveness_toy.py` | Toy (10 segments, 8% base rate): shared vs per-segment trust at small n. Fallback-prior SD fixed from 0.3 to 1.0 (the narrow prior inflated harm and led to the design rule "trust = 0 must reduce to labels-only") |
| `check_variance_rank.py` | Bank n = 0: ranking labels-only by p vs posterior mean vs variance (found the variance artifact: 3.58 / 0.90 / 3.58). Run from `research/` |
| `theory_check.py` | Linear-Gaussian sanity check of the injection theory before round 5 was registered |
| `diag_signal.py`, `diag_smooth.py`, `diag_v0g.py` | Round-4 diagnostics: label signal reaching graph features in the v0g prior |
| `colab_smoke.py`, `colab_launch.py`, `colab_launch2.py` | Colab smoke test and launchers that run `train_pfn.py` from a pinned commit (several jobs per GPU) |
| `sync_ckpts.sh`, `watch4.sh`, `queue_v0g.sh`, `r4.sh` | Colab keepalive + checkpoint sync every ~20 min + local memory guard; round-4 job queue. Useful templates for any long Colab job |

## Re-download snippet
```bash
for id in hjMy4ZxS5ogA9cTYK cbBwwm4jW6AZctymL Ldrss6o3tiKT6NdMm eJGptPbbFPZGLpjsp; do
  curl -s -H 'Content-Type: application/json' https://www.lesswrong.com/graphql \
    -d "{\"query\":\"{ post(input:{selector:{_id:\\\"$id\\\"}}){ result{ title contents{ html } } } }\"}" -o $id.json; done
curl -sL "https://docs.google.com/document/d/1AoF6bPJp-muWnsZLMmfcxo1fmAu1izUzZXDFHar-35o/export?format=txt" -o checklist.txt
```
