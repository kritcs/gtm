# Where discovery fails

**Research sprint • 15 December 2026 • Local development checkpoint**

**My recommendation is to test whether a domain expert can bring valuable new candidates into consideration.** In our strongest retail history run, 96.25% of first buyers never reached the scorer. In the same panel, a system choosing between two frozen rankings with perfect knowledge of the future would improve by only 0.085 hits per hundred recommendations over the better fixed choice. Candidate generation has a clearer path to a decision-changing result.

Read the [registration and scoring ledger](sprint48.md) for original thresholds, failed predictions, full denominators, uncertainty and commands. All numbers below come from development or previously examined benchmarks. No real expert has been scored.

## 1. A correct comparison can still answer the wrong question

Imagine taking a product with only 5–50 buyers and asking who else looks like them. In three earlier H&M launch cohorts, we froze each early customer's purchase history strictly before their first purchase of the product. Then we looked for customers with similar histories. Each method could add 500 eligible people to the same shortlist per product. All 728 products stayed in the comparison.

| Where the extra candidates came from | Additional future buyers retrieved |
|---|---:|
| Another matched product's early buyers | 44 |
| Correct product's early buyers | 139 |
| Most active remaining shoppers | 341 |
| Most active remaining shoppers in the product's department | 404 |

Switching to the right buyers more than tripled retrieval against the swapped control. We would still serve customers better on this metric by allocating the same budget to department history. The methods have little overlap, so the early-buyer method may still have complementary value. The equal-budget comparison gives no reason to replace the stronger alternative.

**Rule for the expert study.** Require improvement over a strong unassisted system and over matched advice. Report each separately. Measure how many decisions changed. If advice only beats deliberately misplaced advice, the evidence supports a dependence on product identity, with no established incremental utility.

## 2. Where did the positive disappear?

| Previously examined task | What the saved lists showed | What the extra check established |
|---|---|---|
| Stack, first comment on a post | All 137 hits were in the user's own threads. Restricting to the older residual definition, the figure was 130/130. | Only 8 of 1,081 first comments outside those threads were reachable in two schema hops even without sampling limits. All eight had an edit path. |
| H&M, first purchase of an article | Only 13 hits, with every one of the 201,178 unseen slots occupied by an article ID below 100. | Changing only unseen slots to recent popularity yielded 1,124 first hits and preserved the same 6,764 repeat hits. Overall MAP@12 ×100 rose from 2.806 to 2.965. |

The [reference ID-GNN scorer](https://github.com/snap-stanford/relbench/blob/7c46ce971286841f4c341478d52ed1c18d8b5f0d/examples/idgnn_recommendation.py#L183-L201) begins with zeros and writes scores for sampled destinations. With two hops the H&M schema reaches previously purchased articles. The saved low IDs are consistent with ties among unscored articles. We lack the original logits and exact run revision. This is a limitation of a particular candidate path. It does not establish that richer history cannot predict first purchases.

The intervention is a useful negative control for any future paper on advice. A deterministic change in list filling recovered 1,111 additional first hits with no knowledge elicitation. The H&M saved-list intervention predicts products for customers. The launch panel instead predicts customers for products. Their numbers cannot be compared directly.

## 3. What the CS224W evidence changes

On Wikipedia validation, low-history scratch MRR was .375 on repeats and .084 on first pairs. UCI was .256 and .053. Low history combines two very different prediction problems.

The official data representation separates source and destination IDs. On these two inputs the common-neighbor feature must vanish. For a first pair both direct pair features also vanish. Yet adding those features during fitting can change the other fitted coefficients. A feature can therefore affect a group on which its own value is always zero.

In a controlled logistic model, we added the count term either through joint fitting or on top of the frozen base. The second strategy preserved every within-new order and improved overall and first-event MRR against joint fitting for all five training draws on both datasets. After dropping original checkpoint-selection rows, first-event gains averaged .0077 on Wiki and .0175 on UCI. These are sampled MRR differences.

On Wiki, masking repeat competitors removed about 56% of the first-event decline on the original draw. The time-block interval for the majority comparison crossed zero. UCI lost most of its performance within new candidates. Both mechanisms matter. We lack the original trained count model's candidate scores. A synthetic integration test passed for a validation-only neural comparison. Its scientific prediction remains unscored.

## 4. The feedback budget is a scientific constraint

We trained three small historical models on two earlier launch periods and evaluated their average predictions on 728 later products. The original union retrieved 1,382 of 36,865 new buyers. The top 100 captured 341, versus 217 for department history and 154 for generic activity. These totals translate into 0.468, 0.298 and 0.212 hits per product. No unlogged knowledge was used.

An exact calculation for the learned top 200 gives a **93.17% probability of zero positives** after sampling 20 accounts uniformly without replacement, averaged across products. Negative outcomes can still contain information. The important question is what actions such a learning rule can change relative to a strong baseline that acts as if all outcomes were negative.

For two fixed lists with query hit counts A and B, replay the same selection rule with all support outcomes set to zero. The two choices can only differ after at least one observed success. Even then, their hit difference cannot exceed |A − B|. This bounds the contribution of observing feedback in this particular choice. We removed the same 20 accounts before scoring every arm and budget.

| Masked support | Mean upper bound on feedback contribution per list | Bound on improvement for rules defaulting to learned on zero positives |
|---|---:|---:|
| 5 | .0162 | .0031 |
| 20 | .0546 | .0114 |

The stronger fixed list scored .451 on the reduced query roster. Even picking the better list after seeing future outcomes scored only .536. The bounds do not cover new retrieval, arbitrary reranking, adaptive outreach or a real expert with a genuinely different list. Treat these as constraints on the proposed evaluation, not evidence against learning trust in general.

## 5. Which project should continue?

**Stop the proposed Rust launch pilot.** The 90-day development panel of 281 targets contained only 116 eligible new adoptions. Even a perfect list could average only .413 hits, below the proposed .5 improvement over baseline. Independent raw reconstruction matched every market count. A separate one-year cohort reached .970 and missed its stricter >1 gate. Prefix filtering remains an imperfect proxy for project ownership. Leave the reserved families and confirmation period sealed.

**Keep the retail panel for method development.** A June screen missed the minimum number of products. Three earlier disjoint windows met it. They offer enough events to test candidate expansion and placement. Historical labels and static product descriptors do not give a clean existence test for a present-day LLM. No claim about the effect of contacting a customer follows from observing purchases.

**Next decisive comparison.** Give history, a generic semantic representation, a real expert and matched wrong advice the same number of extra candidate slots. Use a common reranker and freeze the rules before revealing future outcomes. Show incremental retrieval, top-100 gains, entrants and displaced buyers. Test a fixed trust schedule and the zero-feedback replay before advocating a learned controller. If advice adds no useful candidates or cannot beat ordinary department history with adequate precision, retire that source for this task.

The needed external source is still open. A prospective founder study with protected, randomized evaluation is the direct test of tacit private knowledge. Public historical controls can show how easily a weaker experiment would fool us.

## Independent check and limits

A second implementation recovered all four H&M hit counts and MAP values. The original 13 first hits slightly exceeded the preregistered upper threshold of 12.61 for a uniform historical-catalog fill. We cannot call those slots uniform random recommendations. The low-ID pattern points toward a deterministic tie rule. On Stack the analogous intervention changed 48,937 unreachable slots and recovered only two extra hits. Fixing eligibility makes discovery possible. The method that fills those slots still needs domain-specific evidence.
