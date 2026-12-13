# 01: The project, its thesis, and how it evolved

## One paragraph

Young companies with 5–50 customers must find more customers, but recommendation systems learn from history they
don't have. The most predictive information they have is tacit knowledge in the founders' (more generally: domain
experts') heads. The project asks how to inject an expert's beliefs into a relational ML predictor as a *revisable
prior*: learn how far to trust it from few labels, keep learning from the data (don't crowd it out), and explore
enough to catch the expert when wrong. Target: a real ML research paper with theory (propositions + proofs) and
honest experiments.

## Why public data isn't enough (from `../CLAUDE.md`, keep these)

1. No history: the company is a near-zero-degree node; future customers are almost never near it in the graph.
2. Too few labels: commercial lead scoring needs 50–1,000+ outcomes; startups have 5–50.
3. The "similar product" path is empty in a new category.
4. Biased labels: outcomes only for accounts the founder chose to contact (positive-unlabelled, missing not at random).
5. Popularity bias: benchmarks reward the popular head; early customers of new products sit in the tail.
Non-technical: the decisive information is tacit; founders are often wrong (95% of NSF I-Corps teams changed their
business model, most often the customer segment).

## The four claims (Peem, 2026-12-05). Never mix their evidence

1. **Gap:** on *new* outcomes (new pairs, cold-start entities, new categories), the best relational models do no
   better than simple baselines, and more data of the same kind doesn't fix it. Evidence: real benchmarks sliced by
   novelty, plus learning curves.
2. **Mechanism:** *if* an expert holds information with reliability ρ and overlap ν with the tables, an injection
   method recovers a predictable share of it and fails in predictable ways. Evidence: simulated experts.
3. **Existence:** real experts (or LLMs) hold information about new outcomes beyond the tables. Evidence: real
   beliefs elicited *before* outcomes, scoring only the part the tables can't explain. Simulated experts are built
   from outcomes, so they are circular here.
4. **Robustness:** injecting the expert doesn't crowd out the data; a wrong or useless expert costs little and is
   discounted as outcomes arrive. Evidence: wrong, useless and shuffled-placebo experts on simulated and real outcomes.

**Never write "experts improve recommendations" on the strength of the Mechanism claim alone.**

The paper draft (`../docs/paper/narrative.md`) compresses these into 3 paper claims:
(1) benchmarks measure memorisation; (2) how expert knowledge is injected decides whether it is safe;
(3) when the prior steers outreach, exploration is necessary. Existence is "big if true, not run".

## History (phases)

| Dates | Phase | Outcome |
|---|---|---|
| ≤ 2026-11-24 | Hackathon origin (AI GTM engine, won), research map (`../docs/research-map.md`) | Thesis, literature, math |
| 11-24 → 11-26 | **CPR-LP** (closed-form Bayesian graph posterior centred on a calibrated founder prior, `fprior/cprlp.py`) and **PC-RFM** (prior-conditioned relational foundation model: PFN-style transformer trained on millions of simulated markets, `fprior/pfn/`), trained on Colab | Sim results good; real-outcome tests (UCI Bank, Hillstrom) mixed; **placebo showed PC-RFM's edge with bad founders was being a better few-label learner, not trusting founders**; graph-aware PC-RFM (v0g) ignored its graph; graph unlearnable at n ≤ 20 in the simulator |
| 11-25 | RelBench benchmark audit + ID-GNN reproduction | Solid "Gap"-type finding (see ledger) |
| 11-25 | SBIR (government first customers) as a real B2B proxy | Keyword beliefs add nothing; popularity best on new agencies |
| 11-25 | Founder cohort design (`../docs/cohort/`) with power analysis | 40–50 companies needed with a randomised slice; not run |
| 12-05 | **Reframe by Peem:** founders are only the motivating case. General idea: *expert priors as one signal inside a relational deep learning (RDL) predictor*. Core question: the **injection mechanism**. | `../docs/injection-theory.md`, round 5 |
| 12-05 → 12-06 | Round 5: Tier A (Gaussian exact), P11, Tier B (Bernoulli sim), C1 learning curves, Tier C1 (real outcomes, simulated experts), red-team → Amendment 7 / Tier C1x, blind replication, Amendment 8 (BO+proj) | See `03-results-ledger.md` |
| 12-06 → 12-08 | Research-process work following Neel Nanda's sequence (4 posts, read in full): highlights doc, prediction log, narrative, writing checklist, critical self-assessment | `04-where-we-stand-critically.md` |

PC-RFM is still named as the "chosen direction" in `../CLAUDE.md` and `../PLAN.md`, but **the current paper
narrative does not use it**. Whether it stays in the paper is an open decision for Peem.

## Decided directions (from the previous agent's memory)

- Graph side = **relational deep learning** (RelBench / RelGNN / KumoRFM lineage: relational tables, heterogeneous GNN
  or relational graph transformer), **not** knowledge-graph embeddings (Peem, 2026-11-24).
- Peem accepts spending runs to map failure modes of injection methods.
- Peem wants ambitious, novel methods with real math (theorems + proof sketches), but honest about what is unproven.
