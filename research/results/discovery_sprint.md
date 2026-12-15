# Can better retrieval change who we find?

## Registration 15 • attainable gains at 100

15 December 2026. Exploratory reuse of 728 launches. Previous totals known, including 36,865 first buyers, 1,382 retrieved, 341 served and 29.391 mean perfect hits. This is accounting, not a blind confirmation. For product j let N, R, H denote future first buyers, retrieved first buyers and hits in the first 100. The best order in the current pool achieves min(R,100). A perfect candidate list and order achieve min(N,100).

* O1. The gain from enlarging a perfectly ordered set divided by all attainable missing hits exceeds 80% pooled.
* O2. Perfect reranking in the original pool gains at least 0.5 hits per product over the trained scorer.
* O3. More than half of products have no reranking gain available.

Report the loss to the 100-slot cap separately. Report exact gains under perfect ranking from previously evaluated expansions. These are upper limits for those sets. They cannot identify the effect of adding candidates with the real scorer fixed. Resolve that by freezing a common historical scorer, changing only the extra candidates, then recording actual entrants and displaced hits. No protected targets or new outcomes. Run scripts/discovery_oracle.py using prior transfer and retrieval outputs.
