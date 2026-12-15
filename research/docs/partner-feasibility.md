# Can a founder spot the next buyers of a paid add-on?

**Proposed feasibility screen · 15 December 2026.** No partner contacted or data verified. Start with counts. Collect no forecasts until historical launches show enough room for a useful decision.

## First choice of partner

Look for a founder-led software vendor with repeated self-service add-on launches. Consider a warehouse platform releasing a paid returns module. Should the team reserve scarce onboarding capacity for the usual highest-ranked prospects or merchants with unusually frequent manual returns? Every eligible merchant can buy through the same checkout. Billing records purchases even for merchants left off both planning lists. The relationship is new to the module, although the platform already knows the merchant.

Prefer a portfolio of such vendors with independent release schedules. A single vendor can test its own planner. A sales pipeline that records only contacted leads cannot answer this question.

## Draft inquiry · unsent

> Could you reply with rough totals from the last year, using whatever report is easiest? How many add-ons reached 5–50 paying accounts, how many separate release weeks did that cover, and roughly how many eligible nonbuyers, first purchases and unknown billing outcomes were there over the following 28 days? Can you track purchases equally for accounts your team never contacted? A list of available field names and which dates they record would help. Estimates or “unknown” are fine. Please leave out names, individual records and small identifying counts.

## Checklist before asking for advice

- [ ] **Establish coverage.** Choose one scheduled cutoff per launch while it has 5–50 customers. Freeze all eligible billing accounts, excluding earlier module buyers, commitments and active deals. Reconcile checkout, reseller and sales channels to a common ledger. Verify how far history extends. Count launches with no later sales.
- [ ] **Assign roles.** Complete project-specific review and agree on permitted uses, access, retention and deletion before recruitment or data transfer. Obtain voluntary informed consent from forecasters, including a withdrawal process. Document founder responsibilities, familiarity and access to private forecasts. The vendor keeps identity keys and verifies customer data permissions. A blinded coordinator prepares cards. An independent custodian timestamps records and releases outcomes only after reconciliation.
- [ ] **Lock two lists.** On older completed launches select the strongest policy using activity, purchase history, relationships and all dated card text. Keep its first 80 accounts. Compare its final 20 with 20 distinct outsiders ranked by manual returns per shipment under a frozen minimum volume and tie rule. Require 120 eligible accounts and enough qualifying outsiders. Log exclusions before outcomes. Freeze a learned automatic choice between lists using the same inputs.
- [ ] **Ask once.** Randomize the order of two anonymous audience summaries. Hide scores, ranks, list source and pipeline. Ask “Which group of 20 will contain more first-time buyers of this module over the next 28 days under normal operations? Choose A, B or pass.” Pass keeps the incumbent. Seal the mapping, policies, answer and time with an independent timestamp before follow-up. Count missed deadlines separately and retain the default in the denominator.
- [ ] **Separate prediction from persuasion.** Keep both lists and advice out of sales, messaging and onboarding systems. Audit contact, discounts and exposure by group. If advice affects treatment, drop the prediction test for that cohort and report the breach. To measure incremental sales, separately randomize outreach versus usual care within both audiences with known assignment probabilities and complete billing follow-up.

## Proposed data dictionary

These are requested fields for a partner-side analysis. Availability is unknown. Use opaque keys, UTC timestamps and a recorded business timezone.

| Grain | Fields and meaning |
|---|---|
| Launch | `vendor_id, launch_id, module_id, cutoff, early_buyers, release_block` identify the decision, prior customer count and shared timing risks. |
| Launch × account | `account_id, eligible, exclusion_reason, history_start, available_at, shipments, manual_returns, prior_spend` capture eligibility and dated inputs known by cutoff. Keep account keys stable across launches. |
| Launch × account decision | `launch_id, snapshot_id, policy_version, card_version, account_id, list_part, score, auto_pick` reproduce each launch's common 80, incumbent 20, alternative 20 and remaining pool. |
| Launch × forecaster | `expert_id, role, access_level, order_key, pick, locked_at, seconds` distinguish founder and control, randomized order, answer, pass or timeout. Restrict access to the mapping. |
| Launch × account follow-up | `contact_at, offer_id, first_paid_at, observed_through, missing_reason, y` record treatment and first settled module payment in [cutoff, cutoff + 28 days). |

Set `y = 1` for a verified qualifying payment and `0` only for verified absence over the full window. Otherwise leave it unknown. Report linkage failures, outages and loss to follow-up by list and contact status. Bound each difference by assigning unknowns in the two exclusive groups opposite outcomes, then reversing them. Shared accounts cancel. Withhold a positive conclusion if plausible missing outcomes erase it.

## What would justify the cost?

Illustrative planning assumptions only. If a question takes two minutes at $150/hour plus $1 of administration, it costs $6. If correctly anticipating one additional buyer saves $60 in rush onboarding costs, break-even is **$6 / $60 = 0.10 extra buyers correctly listed per question**, or 10 per 100. Count displaced hits as losses. Confirm the savings and all costs with the partner before registration. No additional sale is implied.

1. On earlier independent launches compute the perfect gain per question as the mean of `max(hits_A, hits_B) − hits_auto`. Drop if even this ceiling cannot beat the agreed threshold. Replay errors concentrated on the largest decisions, stale answers and passes. Simulate precision by resampling independent vendor and release blocks, preserving shared accounts and founders. Defer if feasible recruitment cannot distinguish a worthwhile gain.
2. Before prospective collection register sample size, block definitions, missingness rules and simultaneous intervals. Compare against both fixed lists, the automatic chooser, a time-matched nonexpert and answers swapped among comparable launches while preserving override counts after decoding A/B to keep or replace. Report hits, changed slots, wins, losses, passes, minutes and dependence on each vendor. Require a simultaneous lower bound above break-even versus automation and above zero versus matched swaps. Require a positive lower bound versus both fixed lists to claim value from varying the choice by launch. A tie with nonexperts leaves founder-specific expertise unresolved.
3. Stop if timing, permissions, blinding or unchosen outcomes cannot be verified. Report imprecision as inconclusive. Only after a useful zero-feedback result test learning from completed earlier launches on fresh releases.
