# Can two audience choices justify a question?

**Proposed preregistration for a partner-side screen.** No partner data, advice or evidence of forecast skill. All examples are synthetic. No data transfer is needed.

## Freeze before opening historical follow-up

Choose the vendor and launch frame, calendar, independent training period, cutoff and stopping date in advance. Record every exclusion and retain launches with no hits. Use one question per launch when the paid add-on has 5–50 early buyers. Remove prior buyers, commitments and active deals. Require at least 120 eligible accounts, 80 common slots and 20 distinct accounts on each exclusive side. Freeze K (incumbent), R (replacement), tie rules and the deployment choice based only on available inputs and older completed releases. Verify comparable billing coverage across both audiences under normal operations. Count first settled payments during the half-open 28-day window starting at cutoff. Count absence only after full follow-up. Keep unresolved outcomes unknown. Stop if access, timing, silent evaluation or comparable ascertainment cannot be established.

Agree beforehand on incremental question cost C including passes and missed deadlines, and a constant positive planning value V per net additional correctly listed buyer. The prediction is that perfect selection can beat deployment by more than C/V hits per scheduled question and beat both fixed policies by more than zero on these historical launches.

- Advance to a precision study only if both lower bounds clear their respective hurdles strictly.
- Stop if the deployment upper bound is at most C/V or the best-fixed upper bound is zero.
- Otherwise defer and reconcile missing labels. Separate upper endpoints need not be attainable together.

This is a descriptive screen for room to improve. Perfect selection uses hindsight. Accounting value assumes savings scale with net hits. No incremental purchases or deployable profit follow from passing this screen. Before any prospective study, separately register recruitment, permissions, blinding, timestamping, block-aware uncertainty, matched swaps, nonexpert controls and the treatment of shared vendors, people and release dates. Lock the pass rule and use the same denominator for all policies.

## Local usage

From the research directory with Python 3.10 or newer, run

```sh
python3 scripts/field_feasibility.py --example --cost 6 --value 60
python3 scripts/field_feasibility.py --input /private/path/aggregates.json
python3 scripts/field_feasibility.py --input /private/path/answered.json --fallback K --cost 6 --value 60
```

The first command uses three invented decisions and illustrative amounts from the planning checklist. Perfect selection gains 2–4 hits over deployment and 1–2 over the better fixed policy. The example answers gain 0–3 and −1 to 1 respectively. Charging all three questions gives a net range of −18 to 162 versus deployment. These are checks of arithmetic only.

The local file is a JSON array. This invented one-row example illustrates the schema.

```json
[
  {"id":"d1","eligible":120,"slots":20,"k_hits":1,"k_unknown":2,
   "r_hits":2,"r_unknown":0,"default":"R","answer":"pass"}
]
```

- Use a unique opaque decision ID. Keep keys and files local. Supply only the listed fields. The CLI prints aggregate JSON and no decision IDs.
- Give nonnegative integer counts. `eligible` covers the whole pool. `slots` is the size of **each** exclusive side. Shared slots cancel. Hits and unknowns are disjoint within each side. Remaining slots are verified misses. The general calculator checks capacity for two disjoint groups. The partner verifies the common list, eligibility and study-specific sizes separately.
- `default` is the pre-outcome deployed K or R, which may vary by decision. Omit `answer` everywhere for historical screening. Otherwise supply K, R, pass or timeout on every row after decoding randomized sides. Pass and timeout retain deployment unless `--fallback K` or `--fallback R` is specified. Choose K to keep the incumbent as in the draft inquiry protocol. Switches and displaced slots include fallback changes versus deployment.
- Provide both decimal amounts in common units or omit both. Cost applies once per row even for timeouts. Net equals V times incremental hits minus total cost. Monetary values and break-even rates are exact rational strings. Rates under `hits_per_question` are rounded for display. Strict profit requires more than break-even. The labels all, some and none refer to feasible completions without probability weights.

## Why the bounds are sharp

For each decision the completed R minus K gap can take every integer from observed R minus observed K minus K unknowns to observed R minus observed K plus R unknowns. This assumes each missing slot can independently take either binary value in the **feasible set**. It imposes no statistical independence or random missingness. If records share an outcome or external totals constrain completions, the ranges can be conservative. Use one distinct outcome per account and launch.

Against a given baseline, orient each gap toward the other choice. A perfect chooser takes the positive part, a prespecified answer takes the signed gap on switches and zero otherwise. Sum row minima and maxima separately. Divide by all questions for rates.

Against the better pooled fixed choice, perfect gain is the smaller of total positive gaps P and total negative magnitudes N **on the same completion**. The minimum is the smaller of their separate minima. For the maximum, same-sign rows take their largest magnitude. Each interval crossing zero can contribute its positive endpoint to P or its negative magnitude to N. Interior assignments are dominated by one endpoint. The dynamic program retains the largest N for each attainable P after each row. Maximizing the smaller total over final states gives the exact upper bound. Storage scales with total ambiguous positive capacity and time with this capacity times the number of ambiguous rows. A single gap ranging from −1 to 1 has zero perfect gain over the better fixed choice, even though each separate upper bound is one.

For recorded actions, gain over fixed K depends only on R selections and gain over fixed R only on K selections. These disjoint rows allow both maxima together and both minima together. Every interval is marginal to its comparison. Bounds describe missing-label ambiguity on this cohort and exclude sampling uncertainty.

Synthetic checks run with `python3 -m pytest -q tests/test_field_feasibility.py`. They enumerate binary completions for all 2,916 pairs of one-slot decisions with two defaults and three answers, plus asymmetric multi-slot examples, timeouts, ties, invalid inputs and exact break-even cases.
