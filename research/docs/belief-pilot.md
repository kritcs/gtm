# Can founders forecast action and subsequent use separately?

**Proposed feasibility pilot · 16 December 2026 KST.** Synthetic example only. No one contacted. No study enrolled. This is a candidate design for review before gathering data. It tests founders forecasting other people. The [MovieLens finding](field-decision.md) concerns self-forecasts.

## Two questions, frozen before invitations

At each of five independent startups, take the next scheduled batch of twenty distinct accounts already due to receive the same automatic invitation through ordinary operations. Exclude previous trials and known commitments before fixing the roster. Require a complete account history and record 0–20 earlier fully resolved comparable outcomes per startup. One founder answers independently per startup. One roster is one startup block. These proposed numbers are for a workflow check only.

Give the founder dated account facts and randomize card order. Hide baseline scores. For each item allow a probability from 0 to 100 percent or a pass. Define T as the scheduled invitation time. Use a common cutoff before the earliest invitation.

1. What is the chance this account starts its first recorded trial within 30 days from T?
2. If it starts during that window, what is the chance that two distinct people on the account use the product within seven days of trial start?

Set the exact qualifying usage event before the study and exclude passive or automated opens. Team use is a proposed proxy for fit. Alternate choices need a new plan. Log all scheduled cards, passes, time spent, team identities, submission times and delivery deviations. Resolve every roster through day 37. Only confirmed starters enter the second outcome. No conditional value is imputed for nonstarters.

## Freeze and compare

Choose a credible existing policy before collecting answers. Use all legitimate earlier information, including activity, account properties, intent and prior contact. Freeze the model, training cutoff, eligible data and fallback for zero local labels. A cross-company model trained without the target startup is a possible fallback. Document what each input reveals and compare against existing operator choices when available. The tool accepts fixed probability forecasts and does no training. An uninformative baseline would make the study uninterpretable.

For each endpoint average the founder's probability and the corresponding automatic probability equally. Retain the automatic probability on passes. Rank by the first event only. Freeze two top-five lists per startup and break ties by a common randomly preassigned priority. Keep choices hidden from sales and leave all invitations and follow-up unchanged. Count trial starts among the five, including displaced hits. This measures the information in a shadow ranking. A claim about changing actual outreach would require a separate intervention.

**Specificity control.** Within startup, match accounts with the same pattern of completed questions and at least one answer. Require both baseline risks within ten percentage points. Greedily match closest pairs by the largest of the two absolute differences, breaking ties by the preassigned priorities. Exchange the two answers together. Unmatched accounts keep their own answers. Freeze this third list with the others. Report unmatched cases, nonidentical answers and changed choices. A comparison with no changed answers provides no evidence of specificity. This is one falsification check, with no claim of exchangeability.

Score Brier loss (mean squared probability error) separately on the identical observed outcomes for all three predictors, including passes. Compute incremental top-five hits against both automatic and exchanged answers. For any missing trial outcomes, let S be observed hits on additions minus hits displaced. Bounds are S minus unknown displaced accounts through S plus unknown additions. A zero requires complete ascertainment. Report per company and per card, plus time per request. [Acquisition costs and denominators](belief-cost.md) matter even for volunteers.

**Decision.** The proposed minimum conditions for designing a larger study are independently verified locks before invitations, ≥75% response to each question, ≥95% ascertainment of trial starts and at least three companies with both a starter and a changed list. Examine whether the gains are actually distinguishable on changed accounts. If coverage or informative disagreements collapse, redesign before asking more founders. Five companies cannot support an efficacy claim. Size any subsequent study from the observed frequency of outcome differences and the smallest economically useful gain, retaining whole companies as inference units. Require a positive lower limit net of cost against deployment and incremental performance over strong automatic and matched controls. Founder expertise beyond every possible recorded signal remains unidentified. Randomizing access to a private dated brief among independent assessors with the same public inputs could test that narrower source of information.

## Offline rehearsal

From research/ use a fresh private directory. The example writes both fictitious files at once for testing. In live use the independently sealed forecasts must precede collection of the follow-up file. A locally saved digest alone cannot prove timing.

```sh
dest=runs/field/demo-local
mkdir -p runs/field
.venv/bin/python scripts/belief_pilot.py --example "$dest"
digest=$(.venv/bin/python scripts/belief_pilot.py freeze "$dest/forecasts.csv" "$dest/freeze.json")
.venv/bin/python scripts/belief_pilot.py score "$dest/freeze.json" "$dest/followup.csv" --sha256 "$digest"
```

Use synthetic codes S01 and A01 style. Keep any lookup key separately at the company. Do not commit or upload participant records. For live work record the printed digest with an independent timestamp and retain an independent copy before invitations. The read-only file resists accidental editing. The digest is not a signature. Investigators must separately confirm eligibility, delivery, timing and follow-up.

| Input | CSV fields | Coding |
|---|---|---|
| Forecasts | startup,account,n_prior,priority,base_event,base_use,founder_event,founder_use | 20 unique accounts per startup. Integer prior count 0–20 and unique integer priorities. Use decimal probabilities in [0,1]. Empty founder cell means pass. |
| Follow-up | startup,account,event,use | Every frozen key exactly once. Use 0, 1 or ? for events. Use 0, 1 or ? for usage among starters, NA otherwise. |

[Scorer](../scripts/belief_pilot.py) · [Tests](../tests/test_belief_pilot.py). The fictional 100-account example has one observed gain and one loss. Unresolved outcomes widen the net range to −1 through +1 over baseline, even though the gain over swapped answers is bounded between +1 and +2. This checks arithmetic only.

## Before choosing a sample size

The [company-level planning calculation](../results/belief_sprint.md) uses a deliberately restricted scenario where each company's two top-five lists differ by at most one hit in total. If 20% of companies see a different hit count and the assisted list wins 70% of those, a one-sided exact sign test at .05 has 23.4% power at 50 independent companies and 78.6% at 200, ignoring costs. The expected gross gain is .08 hit per company. Paying the equivalent of .10 hit per batch would exceed that gain. None of these rates has been observed in startups.

Run `.venv/bin/python scripts/belief_planning.py` for the complete sensitivity grid. Use the real distribution of signed differences, costs, missingness and shared company effects to design a subsequent study. Do not treat 100 cards from five companies as 100 independent replications.

## Follow-up implementation · 16 December 2026

The [automatic comparison and verification guide](automatic-pilot.md) now supplies a runnable synthetic rehearsal, including a zero-local-label option using earlier companies, a graph feature ablation, a matched exchange, an operational ranking check, and a blinded dispute queue. The [evidence on missing reports](../results/six_verification.md) motivates tracking every name first and verifying unresolved disagreements separately. The proposed study remains unstarted.
