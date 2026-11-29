# Exploratory: the no-founder, no-label PC-RFM lift on Bank (resolved, 2026-11-28)

Not pre-registered. Scripts: `scripts/diag/diag_bank_nolabel.py`, `diag_bank_nolabel2.py`; model `pfn_v01_nf`;
30 Bank markets (split B, category indices relabelled per market), n = 0, no founder.

**Question.** Why does the no-founder PC-RFM reach lift@100 ≈ 1.6–1.8 on Bank with zero labels and no founder
(v0.1-nf 1.77 ± 0.09, v0g-nf 1.62 ± 0.09), when labels-only gets 0.93?

**Answer: a learned preference for rare categories at the top of the ranking, which happens to match Bank.**
- *The top 100 over-represent small categories:*
  - age band 60+: 25% of the top 100 vs 3% of accounts (real rate 39.5%);
  - under-30: 38% vs 13% (16.6%);
  - the two smallest job groups: 29% vs 9% (22.6–24.5%).
- *Only the top is affected:* across all accounts, the score does not track rarity (Spearman with category rarity
  ≈ 0). The score is entirely a function of the segment (100% of its variance).
- *Not population-general:*
  - Hillstrom, where larger segments buy more: the same model's no-label lift is 0.97 ± 0.03, i.e. none.
  - Per-seed Bank lifts range from 0.25 to 4.05, consistent with a few-category bet.
- *Not taught explicitly by the training prior:* Spearman(segment size, segment mean p) = −0.014 ± 0.018 in the
  prior. One untested candidate is the sigmoid link at low base rates, where higher-variance segments have a higher
  expected rate.
- *Not a leak:* the model sees only relabelled one-hot categories; no outcome information.

**A caution for the Bank tier.** A label-free "rarest job group + rarest age band first" heuristic reaches
**lift 3.06 ± 0.08** on Bank, close to a perfect founder's prior-only ranking (3.38). Bank's segment signal is
largely "rare categories buy". The founder results on Bank stand (they are measured against labels-only and
against noise beliefs), but Bank alone should not be used to claim that a model finds customers without
information. Hillstrom, where the relation is reversed, is the check.
