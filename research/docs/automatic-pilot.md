# A comparison that works at zero local labels

**Status · 16 December 2026.** Offline software and a fictional rehearsal. No partner, participants, commercial donor data or independent timestamp service have been obtained. This extends the [two-question founder pilot](belief-pilot.md). Before an empirical run, agree on eligible invitations and measurement, verify data permissions, register the exact comparisons and stop conditions, then obtain independent timing evidence. Nothing in this workflow sends messages or changes a sales queue.

## The decision

The unit is a startup's next scheduled batch of twenty distinct eligible accounts, all already due to receive a common invitation in ordinary operations. Nobody sees model or adviser rankings during the outcome window. Five companies can test feasibility. They cannot substantiate a cross-company claim. Use the original trial-start endpoint by day 30 and subsequent two-person active use within seven days of starting. Lock the qualifying usage definition in advance. Record invitation deviations and track through day 37. Absence of logging is unknown, not a failure to start.

**Strongest missing input.** Identify earlier nonpilot companies with comparable invitations, coverage and endpoint definitions. The code requires historical donor examples in both classes for starts and in both classes for subsequent use among starters. No proxy data will stand in for a real donor pool. A technically valid transfer fit can be poorly transported. Document why the companies are comparable and preserve the actual operational priority order when one exists.

| Policy | What is available when choosing five accounts |
|---|---|
| X0 | Logistic regression trained only on earlier companies. Size, missing size and counts of inbound replies, outbound contacts and pricing inquiries over the previous 30 days. |
| G0 | Same fit with distinct responding people linked to the account. This simple relational feature tests breadth beyond message count. |
| X and G | Corresponding donor models with an intercept adjustment from all 0–20 fully resolved earlier local accounts. Zero labels leave them unchanged. |
| H | Founder probability on each answered question. A pass uses G. |
| HG, HX | Half founder and half corresponding automatic probability, falling back to that model on a pass. |
| Exchange | HG after exchanging founder answers between similar accounts with the same answer pattern. The original pilot matching rule is unchanged. |
| Operator | Actual earlier priority rank when independently recorded. Missing is explicitly flagged. No retrospective proxy. |

Fit separate endpoint models. Donor-only median imputation precedes log(1+x) for employee count. Also transform counts by log(1+x). Standardize nonconstant columns on eligible donors, use summed logistic loss with half the squared slope norm as penalty and no intercept penalty. For each local adjustment hold slopes fixed and penalize half the squared shift. An intercept changes probabilities but cannot change a single model's ordering in exact arithmetic. It can change how a subsequent average with founder probabilities ranks accounts. No adjustment without endpoint-specific local support.

## Proposed field gate

For each comparison report changed positions, net confirmed starts and the direct sharp missing-outcome interval. Equalize companies, with five positions per list. The proposed primary test requires HG's mean lower endpoints to be positive against G, X, H, the recorded operator order and the matched exchange. A nonpositive mean upper in any complete required comparison defeats the joint claim. Otherwise leave it unresolved if any full comparison is unavailable or the lower tests fail. Do not treat an operator subset as the whole panel. Require independent startups, uncertainty and a prespecified cost hurdle before making a larger claim. Probability quality and conditional usage are separate. Score the same observed outcomes and show answer coverage and answered-only losses. Keep time per card, recruitment costs and all passes in a separate audit.

## Rehearse using synthetic files only

From research/, use a new destination each time. All five companies, three historical donors, identifiers, outcomes and timestamps in the example are fictitious. Keep the local files private. The script deliberately creates future records early for testing. In a real study inputs would arrive in separate phases.

```sh
umask 077
p=runs/six/automatic-example
.venv/bin/python -m scripts.belief_queue example "$p"
auto=$(.venv/bin/python -m scripts.belief_queue prepare "$p/accounts.csv" "$p/contacts.csv" "$p/auto.json")
.venv/bin/python -m scripts.belief_queue lock "$p/auto.json" "$p/answers.csv" "$p/locked" --sha256 "$auto" >"$p/receipts.json"
bundle=$(.venv/bin/python -c 'import json,sys; print(json.load(open(sys.argv[1]))["bundle"])' "$p/receipts.json")
graph=$(.venv/bin/python -c 'import json,sys; print(json.load(open(sys.argv[1]))["G"])' "$p/receipts.json")
outcomes=$(.venv/bin/python -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$p/followup.csv")
.venv/bin/python -m scripts.belief_queue score "$p/locked" "$p/followup.csv" --sha256 "$bundle" --automatic-sha256 "$auto" --followup-sha256 "$outcomes" --tracked-through 1750000000 >"$p/results.json"
.venv/bin/python -m scripts.belief_trace "$p/locked/G.json" "$p/check.csv" --sha256 "$graph" --followup "$p/followup.csv" --budget 5
```

The first digest commits the model inputs and automatic predictions before elicitation. In real operation independently record it and the normal operator ranking before answers. Record the second digest and component digests **before any invitation**. The demonstration reads local copies and uses an illustrative tracking watermark only for convenience. The joint batch requires all cutoffs to precede all receipts and every receipt to precede every invitation. Use separate batches if those windows do not overlap. A hash and a read-only file cannot authenticate an entry time, prove logs complete or certify who supplied a forecast. Preserve independent receipts and verify actual invitation and tracking clocks externally.

The score report includes the finite-list gate, every reference, changes in observed answers under exchange, unknown and positive outcomes on disputed accounts, and nonresponse. A tie with the exchanged list gives no positive gain over that control. A missing operator prevents a joint pass. Scores for conditional use remain undefined when there are no known starters with observed use.

The final command produces a shuffled roster of coded disputed accounts still needing verification. It omits scores, direction and list membership. Budget is per company. Only an authorized verifier should handle that queue. Keep its aggregate schedule report separate. Future checks that fail to establish a result remain unknown. Recompute from a new follow-up snapshot without overwriting the original. The [15-account bound](../results/six_verification.md) applies only to HG versus G and exchange. It does not eliminate the need for general tracking or the other comparisons.

## Input contract

Strict CSV headers in the order shown. Positive integer times are UTC epoch seconds. Startup, account, contact and person codes are S, A, C and P followed by digits. No names, message contents or contact details are required. One row per startup-account in each roster, and contact identifiers unique within a startup.

| File | Fields in order |
|---|---|
| accounts.csv | startup,account,role,priority,cutoff,invited,employees,employee_at,event,use,resolved |
| contacts.csv | startup,account,contact,person,kind,occurred,available |
| answers.csv | startup,account,received,founder_event,founder_use,operator_rank,operator_at |
| followup.csv | startup,account,event,use |

1. Use donor, local or target for role. Each pilot company has 20 targets with a common cutoff, unique positive tie priorities randomized before elicitation, and 0–20 separate local rows. All earlier rows have blank priority, confirmed event 0 or 1, use 0 or 1 only for starters and NA otherwise. Require resolution at least 37 days after invitation and strictly before the earliest pilot cutoff for donors or the respective company cutoff for local rows. Target labels and resolution are blank. Each invitation follows its row cutoff. Size and its earlier availability timestamp may both be blank.
2. Contact kinds are reply, pricing and outbound. Pricing also counts as inbound. Only occurrences in the preceding 30 days and available strictly before the cutoff count. An empty history implies verified absence of activity. Do not use the empty file to stand for missing instrumentation. Check identities, duplicate accounts across companies, historical snapshots and source availability outside the program.
3. Require one answer row per target, even on a pass. Record decimal probabilities in [0,1] or blank and a receipt after the latest cutoff in the batch but before the first invitation in the entire batch. Operator rank and timestamp are both blank for the whole company or form ranks 1–20 recorded strictly before the cutoff. The tool validates supplied times but has no access to the source queue.
4. Score after day 37 for the last invitation. Every target appears once with event 0, 1 or ?. Use 0, 1 or ? only for starters and NA otherwise. Supply the independent export digest and the time through which tracking has been reconciled. Missing records still take a question mark. The script checks the watermark, elapsed wall time and file consistency. It cannot verify actual delivery or completeness.

[Inputs](../scripts/belief_inputs.py) · [Automatic fits](../scripts/belief_automatic.py) · [Paired comparison](../scripts/belief_queue.py) · [Verification queue](../scripts/belief_trace.py) · [Integration tests](../tests/test_belief_queue.py)

## Rehearsal result

The walkthrough ran from the commands above. It exercised three fictional donors, five fictitious pilot companies with 0, 1, 5, 10 and 20 prior examples, an unavailable operator at one company, answers that pass, and incomplete outcomes. The finite-list check returned unresolved. The five-check plan across the five pilot rosters identified two missing disputed outcomes in total. No one was contacted. Synthetic tests also check the joint clock, absent operator orders, stale and future contacts, conditional denominators, wrong digests, edits to an individual forecast file, invalid local histories, late tracking and malformed records. The joint clock check was added after a code review identified that validating startup deadlines separately could allow impossible joint timing. These tests exercise the workflow. They cannot demonstrate that the donor model is competitive or that any founder has useful information.

## Verification for all five comparisons

**Use this path for the joint claim.** The earlier two-comparison command can miss relevant accounts. The new planner works on a single locked batch with the same mature follow-up snapshot and three digests as the scorer. Preserve the complete operator order independently **before** asking for forecasts. Verify it is available across companies. A missing order blocks a joint pass, even with complete tracking. Do not infer it retrospectively or remove a company to make the comparison work.

For the fictional walkthrough above, reuse the shell variables and use fresh output paths. The illustrative cap of 20 is the maximum number of record checks per startup. This cap is independent of the 0–20 historical labels used in fitting.

```sh
umask 077
.venv/bin/python -m scripts.belief_joint "$p/locked" "$p/followup.csv" "$p/review.csv" \
  --sha256 "$bundle" --automatic-sha256 "$auto" --followup-sha256 "$outcomes" \
  --tracked-through 1750000000 --budget 20 >"$p/private-plan.json"
```

1. Reconcile routine tracking through day 37 across all accounts. For an actual study, obtain the correct independently attested time and digests. Retain unknowns. Decide the verification budget in advance.
2. The report uses **pooled counts** for its margins. Divide by companies to compare with the mean hit gains in the standard score report. A missing reference is excluded from the entire allocation, and the joint margin stays undefined. A complete comparison may still rule out a win.
3. The planner first minimizes the largest remaining width across complete comparisons and then the sum of those widths. Every requested check is assumed successful. The account selection uses only missingness and disputed membership, independent of known start values. The shuffled CSV identifies candidates for record review. It withholds the scores and direction of disagreement. Belonging to the queue can still reveal that a list disagreed.
4. Keep the private report from reviewers. Its minimum lengths describe **possible** proofs of a win or failure under the caps, potentially with a different set of checks. A null value means impossible given the present inputs and caps. Zero means already established. The routine scorer remains authoritative. A plan changes no observed result.
5. Have a separate authorized reviewer reconcile records without contacting accounts. Preserve the original records, queue digest, attempts, failures and supporting evidence. Use a new follow-up snapshot with the same roster and original resolved outcomes intact. Reconcile corrections separately. Leave unsuccessful checks unknown. Run the standard scorer again with a newly attested digest. Report both stages. Selectively observed probability losses do not establish full-roster accuracy.

The fictional exercise needed three records for the four complete comparisons. A fifth comparison was unavailable. No record review took place. The [five-way analysis](../results/joint_verification.md) explains how even a fully checked two-comparison queue can miss the decisive record.

## Separating the sources of a gain

The [court replay](../results/third_party.md) shows how a fixed average can make predictions more accurate even when it supplies no new individual information. Preserve the existing decision gate. Add this diagnostic to the prospective registration before any field use.

For each company let G be the frozen automatic forecast and let H be the founder's forecast when present. Compare these consecutive lists using the same priorities and the same twenty accounts.

| Step | Score on an answered card | Score on a pass | What can change |
|---|---|---|---|
| Starting point | G | G | Automatic reference |
| Shrink | Half G plus half the mean of all G | Same rule | Probability quality. The ordering is fixed. |
| Response pattern | Keep shrunk score | G | Ranks across answered and unanswered cards |
| Answer mean | Half G plus half the mean of supplied H | G | Group-level information and crossings with passes |
| Assignment | Half G plus half own H | G | Individual targeting and resulting replacements |

In a full response roster only the assignment step can change the ordering. With passes, the roster can change at the two intermediate steps as well. When everyone passes, the net change is zero. This is a fixed sequence of comparisons. It cannot identify the causal value of each ingredient. Cataloging response patterns is particularly important if the founder selectively answers the easiest cards.

Use the same verified follow-up, timestamps and locked batch as the standard scorer. Reuse the fictional shell variables above. Keep the output private.

```sh
.venv/bin/python -m scripts.belief_attribution "$p/locked" "$p/followup.csv" \
  --sha256 "$bundle" --automatic-sha256 "$auto" --followup-sha256 "$outcomes" \
  --tracked-through 1750000000
```

The [diagnostic](../scripts/belief_attribution.py) checks the original trial-start contrast. Positive gains mean improvement. Observed Brier is calculated on known outcomes only. Each component's bounds use the full roster and keep outcomes shared across both sides. Read the overall bounds directly. Adding per-step lower or upper endpoints can give unnecessarily wide intervals. This analysis does not change the gate, assess subsequent use, or demonstrate access to private facts. [Synthetic regression cases](../tests/test_belief_attribution.py) include all passes, complete answers and exhaustive binary completions.
