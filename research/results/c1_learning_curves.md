# C1 learning curves

## Protocol decisions

- Every fraction and seed uses all users in the official RelBench validation split, a later time window used only for early stopping. Evaluation uses the test split.
- H&M fractions use a fixed, uniformly sampled pool of 20,000 training users to fit the memory budget. Test evaluations use up to 20,000 users per task with a fixed sample shared across all runs. Both caps use sampling seed 20261205.
- The co-item feature is the maximum co-occurrence count among eligible top-20 neighbors. Item age is days since the first observed interaction. H&M category novelty uses the article table's `product_type_no`. Avito has only visit history locally. Stack's topic tags are multivalued and absent for some linked post types, so category novelty is n/a for both tasks.
- Equal reranker scores are ranked by ascending item ID. The co-item lists use the audit's tie order.

## Run notes

An audit parity check caught different tie ordering at the top-20 co-item boundary in the initial implementation. The first Stack run and the partial H&M run were withdrawn. Their outputs are retained under `runs/c1_learning_curves/*_before_tie_fix.*`.

## Results (numbers only; scoring is in round5_preregistration.md)

Test MAP@12 × 100. HGB entries at 10% and 30% are mean ± SE over three seeds. The 100% column uses one seed. Candidate recall is the share of slice positives in the common candidate set.

| Task | Training pool / available | Validation users | Test users / available |
|---|---:|---:|---:|
| rel-hm/user-item-purchase | 20,000 / 989,035 | 74,575 | 20,000 / 67,144 |
| rel-avito/user-ad-visit | 44,965 / 44,965 | 29,979 | 20,000 / 36,129 |
| rel-stack/post-post-related | 5,473 / 5,473 | 226 | 258 / 258 |

### rel-hm/user-item-purchase

| Slice | HGB 10% | HGB 30% | HGB 100% | Repeat → recent-pop | Candidate recall |
|---|---:|---:|---:|---:|---:|
| Overall | 2.6927 ± 0.0302 | 2.9117 ± 0.0255 | 3.1576 | 2.7249 | 24.55% |
| Repeat | 37.0890 ± 0.6323 | 39.6096 ± 0.5990 | 44.4168 | 44.6218 | 100.00% |
| Co-item neighbor | 3.0107 ± 0.0904 | 3.3362 ± 0.0654 | 3.2668 | 0.0534 | 100.00% |
| Strict novel | 0.0995 ± 0.0208 | 0.1444 ± 0.0096 | 0.1360 | 0.1929 | 8.59% |
| Cold user | 0.5480 ± 0.0857 | 0.6878 ± 0.0468 | 0.5902 | 1.1164 | 10.31% |
| Category-novel | 0.2644 ± 0.0178 | 0.3207 ± 0.0151 | 0.2979 | 0.2535 | 13.78% |

### rel-avito/user-ad-visit

| Slice | HGB 10% | HGB 30% | HGB 100% | Repeat → recent-pop | Candidate recall |
|---|---:|---:|---:|---:|---:|
| Overall | 3.5123 ± 0.0192 | 3.7473 ± 0.0093 | 3.8219 | 3.1683 | 7.52% |
| Repeat | 27.4824 ± 0.1966 | 29.2941 ± 0.0389 | 29.7579 | 24.6241 | 100.00% |
| Co-item neighbor | 0.2516 ± 0.0233 | 0.2264 ± 0.0246 | 0.1400 | 0.0000 | 100.00% |
| Strict novel | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 | 0.0000 | 0.01% |
| Cold user | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 | 0.0000 | 0.01% |
| Category-novel | n/a | n/a | n/a | n/a | n/a |

### rel-stack/post-post-related

| Slice | HGB 10% | HGB 30% | HGB 100% | Repeat → recent-pop | Candidate recall |
|---|---:|---:|---:|---:|---:|
| Overall | 4.9246 ± 0.8163 | 6.0304 ± 0.6448 | 6.4014 | 8.0940 | 15.88% |
| Repeat | 47.8261 ± 8.2409 | 58.7963 ± 7.9193 | 60.0052 | 92.3913 | 100.00% |
| Co-item neighbor | 32.6852 ± 2.4127 | 31.3450 ± 0.6636 | 48.6111 | 2.9040 | 100.00% |
| Strict novel | 0.3976 ± 0.1117 | 0.6530 ± 0.0084 | 0.4567 | 0.3205 | 6.79% |
| Cold user | 0.5605 ± 0.1575 | 0.8822 ± 0.0097 | 0.6438 | 0.4518 | 8.41% |
| Category-novel | n/a | n/a | n/a | n/a | n/a |

### Earlier ID-GNN audit

| Task | Strict-novel MAP × 100 | Cutoff |
|---|---:|---:|
| [rel-hm/user-item-purchase](idgnn_slices.md) | 0.00 | 12 |
| rel-avito/user-ad-visit | n/a | n/a |
| [rel-stack/post-post-related](idgnn_slices_post-post-related.md) | 3.28 | 100 |
