# Can one piece of advice improve a whole shortlist?

**48-hour exploration plan • 15–17 December 2026 • Peem's relational learning project**

**Decision at the end.** Choose one credible, affordable test of real advice for new relationships, or document precisely which missing observation prevents it. A useful negative result can retire a costly study. Do not launch another model sweep until we know which information a model could exploit.

## Why this question

The [last sprint](../results/discovery_sprint.md) found 78 outcome differences in 14,560 head-to-head retail decisions. A perfect chooser could gain 40 hits. At that rate asking a person 100 questions yields at most 0.275 extra hits on average. A model that found 517 additional buyers lost two net hits with the original scorer. With twenty early audits the rule changed fewer than five decisions across 728 launches.

A founder might know which **audience** will respond, even if they cannot distinguish two similar individuals. One answer could change dozens of slots. A larger number of changed slots also risks more displaced buyers. The decisive quantity is incremental first buyers per question after displacement, against a policy that can use the same history and text.

There are three distinct propositions. A perfect choice among implementable rules can help. A person can make that choice before the outcomes. With a few labels we can decide when to defer to that person. Establish them in that order. The first is a feasibility bound. Only the second speaks directly to the existence of useful advice.

## Work plan

Times are upper budgets from kickoff. Advance as soon as evidence permits. Keep a short log of unexpected observations, alternative explanations and the decision each result changes. Every four hours ask what was learned, what could reverse the current recommendation and which cheaper check would expose a mistake.

| Hours | Work | Deliverable and exit |
|---|---|---|
| 0–4 | Reproduce the slot accounting. Check public forecast documentation, timing, usable units and missingness. Draw ten launch examples using only pre-cutoff information. | Source inventory and a working small test. Quarantine any unverifiable field. |
| 4–10 | Build the audience alternatives and a strong automatic chooser. Check budget, disjointness, tie handling and time splits. | Locked predictions, synthetic checks and one command per run. |
| 10–18 | Score the 728 previously examined retail launches. Compare opportunity per answer, sensitivity to wrong choices and concentration by date. | A decision on whether audience advice merits human time. |
| 18–26 | Replay a separately archived human signal if timing is verifiable. Inventory candidate partner outcomes in parallel. | A positive control or a documented failure of access, timing, coverage or incremental value. |
| 26–34 | Attack the best result. Independently recompute it, vary only prespecified controls, check leakage and inspect outliers. | A discrepancy ledger, full denominators, failed predictions and the strongest rival explanation. |
| 34–42 | Estimate practical value and precision on earlier data. Build a blinded packet with synthetic examples. If all advice routes fail, audit the Wiki selection effect independently. | Decision on feasibility, with a cost curve and a prospective data request. |
| 42–48 | Reproduce from clean commands, review the closest prior work and decide which proposition survived. | A short decision memo, reproducible scorecards and a proposed next registration. No new search for a win. |

## A. One answer per launch

Use the same 728 development product codes, 5–50 early customers, three historical origins, 60-day shopping history, first purchases over 28 days, and a hard list length of 100. Preserve the reserved products. Use scripts/discovery_match.py for the rolling historical refit. Reproduce the original-pool 361 and expanded 357 before interpreting any new score.

**Example prompt.** A product has just found its first customers. Should we keep the current list or put more weight on shoppers who repeatedly buy this product type? A decision changes a group at once. No new buyer or future outcome appears in the prompt.

Start with one binary choice per product. Freeze the two alternative lists before scoring. Keep the original top 80 and compare the last 20 with the top 20 eligible new accounts under the same refitted score. This is also a clean unit conversion of the previous study. On the same decisions compare a fully automatic choice, a matched random choice, always keeping, always replacing, and an oracle that sees both totals. Report how many individual decisions are sacrificed when a single choice covers twenty accounts. A larger ceiling per answer may coexist with a smaller ceiling per launch.

Then test an interpretable rule that changes who can enter the list. Use a single product-type preference score computed from earlier purchases only. Set the exact support, rule, ties, slot count, alternatives and hold criteria in a separate registration before the first score. Challenge the alternative with a learned chooser trained only on earlier, fully resolved launches and a matched swap across similar targets. Give the automatic system every feature used to construct the rule. Separately measure gains from the candidate source and gains from ordering.

For each binary comparison let d be alternative hits minus incumbent hits. Report G = sum of positive d and H = sum of absolute negative d. The best fixed policy gains max(0,G−H). A perfect choice can improve on the best fixed policy by min(G,H). With symmetric correctness p on weighted decisions, the expected improvement is p(G+H)−max(G,H). Also vary sensitivity and specificity separately. Large wins may be harder to identify. Show 50%, 60%, 70%, 80% and perfect choice. None of those numbers measures human skill.

**Planning filter.** Pursue a prospective version only if the perfect gain above the better fixed policy reaches one extra hit per 100 answers, at 70% the gain is positive, and opportunity is present on at least two dates. Demand a further check against the strongest automatic chooser and the cost of mistakes. This threshold is a screening convention. A partner must define a worthwhile gain before any confirmatory study. Report the whole curve even on failure.

## B. Test archived human information without waiting for a partner

The [Good Judgment Project archive](https://doi.org/10.7910/DVN/BPCDH5) contains time-indexed survey forecasts. Its [codebook](https://dataverse.harvard.edu/api/access/datafile/2917350) separates first forecasts from revisions and distinguishes individual from team conditions. Verify actual file headers and event dates. Limit this branch to the first survey response per individual on unconditional binary questions with unambiguous resolution. Inspect delays, edits, repeated events and eligibility before committing a scorer.

Predict one outcome per question. Test whether a prespecified small early group improves squared probability error relative to a past-only base rate and a text plus history predictor. Preserve a matched wrong-question control. Include a same-time, same-size comparison using other forecasters where feasible. Distinguish learning which forecasters to trust from simply acquiring more contemporaneous information. Do not select forecasters on eventual accuracy. Keep outcomes together by question and event family. A thousand opinions on one event still produce one outcome.

**Boundary.** Success shows that the pipeline can detect time-stamped human information in a forecasting domain. It cannot establish founder knowledge, customer discovery, independent expertise beyond public news, or a novel forecasting method. If timestamps or coverage fail, report that and return to the relational question.

## C. Find a credible customer study

Rank candidate partners by observable outcomes on both selected and unselected accounts, verifiable timestamps for beliefs, independent launches, the cost of a question and a realistic alternative model. First request only a schema and aggregate counts. No outreach during this pass. A partner who observes only contacted prospects needs a separate randomized contact design. Missing labels cannot be coded as failures.

For a launch with natural follow-up, freeze the eligible population, list budget, prior evidence, timestamp, strongest historical and text comparator, expert answer and intervention before the outcome window. Keep the practitioner blind to rankings, list source and later events. Include pass, a matched misplaced answer, an equal-input nonexpert and a model with the same card text. Report absolute hits, changed slots, wins, losses, time spent and uncertainty clustered at the actual independent unit. Use [the existing packet](paired-advice-pilot.md) for binary choices only after adapting it to audience lists. A 28-day prospective outcome cannot mature in 48 hours.

Run precision simulations on independent historical launch blocks, with stale advice and concentrated mistakes. Separate the value at zero feedback from the value of learning. Only if the former is promising, reserve 5 and 20 early labels, remove audited accounts and evaluate later first outcomes. Compare fixed trust, zero trust and pooling over completed past launches.

## D. Independent research fallback

If no source supports a credible value test, preserve the negative evidence and examine checkpoint choice as a separate benchmark question. Under the selected Wiki checkpoints masking closed 7.35% of the first-link gap. At matched epoch 26 it closed 80.45%. Verify ranks from stored artifacts before any new computation. A repeat-only adjustment that vanishes for unseen pairs must preserve their ordering, which is a useful implementation invariant. Replication across graphs and seeds is a later decision. A Wiki result does not count toward founder evidence.

## Operating rules and outputs

Four waves of three Astra assignments cover data, implementation, independent audits and adversarial review. The lead owns integration, pre-registration and scoring. Each analyst gets a disjoint deliverable. Keep reviewers blind to outcomes where feasible and label every other check as a reanalysis. Commit explicit predictions and scorers before decisive runs. Never alter a prediction to rescue it. Record uncertainties, negative controls, failed runs and promising surprises separately. Respect the existing lockboxes and keep data outside git.

Start at **zero paid compute units**. The existing artifacts support the first pass. No external model calls with project data, new purchases, outside messages or participant recruitment. If a route requires a person, the sprint still produces a feasibility result, a ready-to-review instrument and a clear statement of the evidence missing.

**Decision memo format.** What changed our mind? What is the strongest objection? Which claim is supported, ambiguous or contradicted? What one experiment would change the decision? Include the exact command, prediction, result, denominator, practical threshold and the next stopping condition.
