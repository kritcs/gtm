# Can the five-way founder comparison be settled?

## Registration 60 · Software and logic check only

16 December 2026 KST. Follow-up to [59](six_verification.md) and the [offline pilot](../docs/automatic-pilot.md). No human forecasts or outcomes. The fixed empirical comparison and its implementation will be preserved. The question here is whether the follow-up plan for the proposed comparison is complete, independently of how anyone forecasts.

**Problem discovered in review.** The two-comparison queue promises exact differences against G and exchanged answers only. The gate also requires X, the founder and the operator. A verified absence of unknowns for the first two does not guarantee a determinate joint decision. A partial operator ranking cannot be recovered by checking trial outcomes. The original queue reads a separate follow-up path. The new queue must consume the same pinned, mature snapshot as the scorer. No new model, invitation, field threshold or prediction test.

**Cases fixed before implementation.**

1. J1. Four five-account groups A, B, C, D with (G, H) probabilities (.70, .70), (.87, .02), (.70, .05), (.02, .94) respectively, equal use probabilities and identical response masks. Alternate the priority of A and C so the exchange moves answers across those two groups. X equals G and the operator takes D. Predict that HG, G, exchange and H pick A, B, C and D, respectively. The two-control queue misses D entirely. With a single known hit in A, all others in A, B, C known negative and D unknown, the joint margin spans −4 through +1. Five D misses can prove a win. One D start can defeat it. Before ordinary tracking, all 20 records affect some difference.
2. J2. Test the common-list margin bounds and best-case certificate costs below on small constructed binary disagreements against exhaustive enumeration, including a missing comparator, empty disputes, ties and caps. Predict exact agreement.
3. J3. Test a fixed-budget queue against exhaustive small-instance allocations. First minimize the maximum residual width among complete required comparisons summed over firms. Next minimize the sum of the widths. Each check is one disputed account and costs one. Caps are per firm. No use of known hit values or which direction an account favors in choosing the queue. Predict exact agreement on both objectives. Changing only known outcome values must leave the selected set unchanged.
4. J4. Rehearse the existing fictional workflow with 0, 1, 5, 10 and 20 prior labels. Predict that a missing operator blocks a joint pass even with 20 successful checks per firm, that changed follow-up bytes or an immature snapshot are rejected and that only coded company and account columns appear in the check file. No changes to existing score outputs. Earlier tests remain passing.

Each holds only on all stated checks. Record failures before repairs. No inference about generalization or partner feasibility. The scripts and test fixtures will be checked in before the deciding run. Run the ordinary regression suite without the new decision cases first. The future decision cases will use a separate command, under two local threads.

## Why the limits are attainable

Fix the chosen list C and let B_j denote each required alternative. Sum hit differences across companies. Equal capacities and equal company weights mean dividing by company count simply rescales all endpoints. For comparison j let D_j be the **unknown** records where C and B_j disagree. Let L_j equal confirmed net gains minus unknown alternative-only cases. Write U_j = L_j + |D_j|.

For an unknown record let z be 1 when its outcome equals its membership in C, otherwise 0. Then the hit difference for **every** complete comparison is

    Δ_j = L_j + ∑_{i ∈ D_j} z_i.

For additions the favorable outcome is a start. For displacements it is a nonstart. All lists use the same C. Consequently the worst comparison margin ranges from min L_j to min U_j, and the two endpoints are attained by setting all relevant z to 0 or all to 1. With a missing comparator these limits apply only to complete comparisons. The joint rule cannot pass, although a complete comparison can still defeat it.

A conclusive pass needs at least max(0, 1 − L_j) favorable records in D_j simultaneously for every j. The shortest **possible** pass is the minimum number of records covering all those demands under the caps. It is impossible if the ranking is incomplete, if any U_j ≤ 0 or if the caps prevent coverage. To defeat the proposal it suffices to resolve U_j unfavorable records in one complete comparison with L_j ≤ 0, or none if U_j ≤ 0 already. Take the cheapest feasible such comparison. These are optimistic lengths under favorable or unfavorable answers. Neither length promises a decision. The queue optimizes uncertainty before seeing answers, so it need not realize either length.

A general counting bound is useful before routine tracking. With five slots and five complete comparisons differing somewhere, at most five assumed starts per company plus one assumed nonstart outside C per comparison can certify a possible strict win if all those records are actually favorable. This is an existence argument without budget caps. After ordinary tracking, known adverse results can make a pass harder or impossible. Resolving every comparison exactly can require twenty checks in one firm.

Related methods and scope are in [59](six_verification.md). These statements are for fixed lists and binary outcomes with unconstrained unknowns. They provide neither a causal treatment estimate nor a population guarantee. No novelty claim.

### J5 · Additional construction fixed before implementation

Consider a single company after routine tracking. If a joint win is still possible, the shortest favorable certificate needs at most **18** successful checks without caps. Let h be the starts in C in the best completion. First resolve unknowns in C as starts, at most h checks. Each alternative then needs 6 − h confirmed misses among its five so it has fewer than h starts. Feasibility ensures enough possible misses. Already resolved misses in C are free, and any remaining needed misses lie outside C. Across the five alternatives this costs at most min(15, 5(6 − h)) extra checks. For h from 1 through 5, the largest sum is 18 at h = 3.

Test sharpness at the frozen-forecast level. For the five in C assign (G,H) values (.50,.95), (.95,.50), (.73,.73), (.60,.60), (.60,.60). Mark the last two confirmed misses. The five disjoint outsider triples have values (.75,.10) three times, (.10,.75) three times, then (.73,.10) once and (.60,.10) twice, and (.01,.01) for the six remaining outsiders. Use equal use risks and priorities that pair each .73 and .60 insider with its corresponding third-triple outsider. Give the .73 insider earlier priority. X and the operator each take the first two insiders and their respective final triples. G, H and the exchange should omit the first, second and third insider respectively, taking one distinct triple each. J5 holds only if the rankings reproduce and the minimum possible passing certificate is 18, infeasible with 17. This constructs score inputs, with no claim about their frequency or the donor model's ability to produce them.

### Run instructions frozen before the checks

The planner counts a disputed record once even when it enters several comparisons. It uses integer optimization. An incomplete comparison is excluded from allocation and prevents a pass. The report separates the planning widths, the current gate decision and the shortest possible proofs under caps. Only the shuffled CSV goes to a reviewer. Run from research/ with two threads.

```sh
.venv/bin/python -m pytest -q scripts/joint_constructed.py scripts/joint_brute.py scripts/joint_rehearsal.py
```

[Planner](../scripts/belief_joint.py) · [Score input](../scripts/belief_queue.py) · [Constructed rankings](../scripts/joint_constructed.py) · [Exhaustive independent counts](../scripts/joint_brute.py) · [Interface checks](../scripts/joint_rehearsal.py)

## 60 · Scoring (written after the run)

**J1–J5 hold on the constructed checks.** Registration `43764fc`, implementation and decision cases `5162240`. The first run passed all 21 cases in 1.69 s. These establish feasibility of the software and the stated examples. No household, founder, HN or partner outcomes entered these checks.

| Check | Outcome |
|---|---|
| J1 | Settling all five differences exactly can require all twenty records. With just the last five unresolved, the older two-comparison queue was empty. The joint range was −4 to +1. Five nonstarts can establish a strict gain. A single start can reduce the best possible result to a tie. |
| J2 | The pooled sharp range and both shortest possible proof lengths matched enumeration for nine small configurations and caps of 0, 1, 2 and 20 per firm. The independent implementation counted actual list hits for all binary completions and grouped identical observations. |
| J3 | The maximum and total remaining widths both matched exhaustive optima on those configurations. Flipping all existing observed binary outcomes kept the selected set unchanged. |
| J4 | The five-company example still had a missing operator ranking. The projected width of all four complete contrasts fell to zero after three hypothetical successful checks. The original two contrasts required two checks. A pass remained impossible. Verified digests, maturity, queue permissions, no overwrite and two-column output. The separate CLI replay reproduced the original score file byte for byte. |
| J5 | The proposed five rankings were feasible at the level of their forecast inputs. All eighteen remaining labels were necessary to prove a win in the favorable completion. A cap of seventeen made that impossible. |

**Why this changes the pilot.** The implementer should preserve the operator ranking before soliciting answers. After ordinary tracking, count the unknown disagreements against every complete control. A smaller two-control audit can finish with a verdict still at risk. If a complete control already rules out a win, report the failure. No extra analysis can replace a missing frozen comparator. Recovering the action differences alone leaves probability quality, usage, sampling error and the effect of changing real outreach open.

## How many favorable records can a feasible win require?

This argument was developed alongside the implementation, separately from J1–J5. It concerns arbitrary deterministic top-five lists on twenty accounts per company, five complete controls, strict positive pooled integer gains, equally weighted firms and unrestricted missing binary outcomes. There are no verification caps in this argument. A favorable record means a start inside the proposal or a nonstart outside it. The length is the **shortest possible** proof that would establish a strict win if the checked answers were favorable. Cases where no win is possible are excluded. This is a worst case over list configurations and observed labels, not a forecast of the cost of verification.

| Companies m | Before ordinary follow-up | After some outcomes are known | Exact recovery of all five differences |
|---:|---:|---:|---:|
| 1 | 10 | 18 | 20 |
| 5 | 30 | 83 | 100 |
| m | 5m + 5 | 15m + floor((4m + 5) / 3) | 20m |

**Why the remaining work can increase.** Initially the most favorable hypothetical outcomes can settle several comparisons at once. Routine observation may rule out just those attractive possibilities. In J5 two of the five proposed accounts are already known misses. The remaining three need to start and every outsider needs to miss for the proposal to win. Getting more information can make the *optimistic* path to a win longer, even though it can only narrow every uncertainty interval.

**Before any labels.** Verify all 5m proposed starts and one outsider miss in each comparison that differs. Any indistinguishable control already rules out a strict win. For sharpness, let each control replace its own distinct proposed name with its own distinct outsider in every firm. Each of the five disjoint disputes needs m + 1 favorable records. For exact recovery a record matters precisely when some control disagrees with the proposal on it. J1 repeated in each firm attains 20m.

**Upper bound after partial tracking.** Take a smallest set of additional favorable records sufficient to prove a win. Complete all remaining unknowns adversely. Call a rival tight if its pooled deficit is exactly one. Every additional record must distinguish the proposal from at least one tight rival, since otherwise dropping that record would still prove the win.

In a single firm let r and b count the additional proposed starts and outsider misses. Put z = r + b − 15. Let g be the sum of this firm's hit gains against the tight rivals. Counting starts, each of the r starts helps at least once. There are at most 15 − b outsider hits, each hurting at most five times. Counting misses instead, each of the b outsiders helps at least once, and there are at most 5 − r misses on the proposal. Thus

    g ≥ r − 5(15 − b) = 5z − 4r
    g ≥ b − 5(5 − r)  = z − 10 + 4r.

The arithmetic mean of these bounds is 3z − 5. Their difference is 2 modulo 4, so their maximum is at least 3z − 4. Summing over firms, the sum of g equals the number of tight rivals and is at most five. Therefore the total number of additional records is at most 15m + floor((4m + 5) / 3).

**Attainment.** J5 handles one firm. For m ≥ 2 set p = floor((m + 5) / 3), q = m − p, e = m + 5 − 3p. At each firm take two unknown proposed accounts and three confirmed proposed misses. At q firms one outsider is a confirmed hit on every rival list. Every other outsider is unknown.

At each of the p firms choose two distinct rivals, except at the first where we choose 2 + e. At each of the q firms choose four. Assign those choices consecutively around a cycle of five rivals. Each chosen rival omits exactly one of the two unknown proposed accounts. Alternate omissions within each firm to cover both. Other rivals take both. No rival takes a confirmed proposed miss. Fill the remaining slots by cycling through the unknown outsiders in order, so each outsider appears on some rival and no list has a duplicate. With d chosen rivals, there are 15 + d slots for fifteen outsiders or 10 + d slots for fourteen at firms with a known outside hit.

The total number of omissions is 2p + 4q + e = 5(q + 1), exactly q + 1 per rival. At the favorable completion each rival misses q + 1 starts and gains q outside hits. Each therefore loses by exactly one. Reversing any unknown flips at least one contrast to a tie. All 17p + 16q unknown records are essential, attaining the bound. We have not shown that fitted donor models or matched exchanges realize every such multi-company configuration.

## Prior work and limits

[Carterette, Allan and Sitaraman, §§3 and 4.5](https://ciir.cs.umass.edu/pubfiles/ir-475.pdf) already use selective judgments to compare retrieval systems and extend priority across system pairs. [Tan and Clarke, §III and equation 11](https://arxiv.org/pdf/1408.3587#page=4) give the worst precision difference from overlap and allow for known relevance. The shared-list signed bounds here are a direct use of that principle. The narrower calculation is the number of additional favorable judgments that can be necessary to prove **one proposal beats all five rivals** after partial tracking. Priority for this result has not been established. The calculation depends on common binary labels, fixed capacity and equal company weights. It does not transfer automatically to probability loss, graded utility, contingent use, causal impacts or population comparisons.

[Run the offline verifier](../docs/automatic-pilot.md#verification-for-all-five-comparisons).
