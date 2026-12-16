# Can a forecast predict a new action before it happens?

**Six-hour pass · 16 December 2026, 02:08–08:08 Korea time (15 December, 17:08–23:08 UTC).** Follow-up to [the decision memo](../docs/field-decision.md). New data only for empirical claims. No new variants of the MovieLens tests. No paid resources, participant contact or reserved products.

## Plan

| Korea time | Lead decision | What can change the recommendation |
|---|---|---|
|02:08–02:27|Freeze a new graph test with future outcomes. Screen archives for direct forecasts of an action by a deadline.|Discard sources with unclear ordering. Separate an explicit forecast from a public behavior signal.|
|02:27–04:00|Check eligibility and coverage, then train a credible history-only baseline on a development period if warranted.|Missing pairs stay in the accounting. Avoid selecting only people known to return in the future.|
|04:00–06:00|Evaluate incremental forecast information and matched swaps at a fixed decision budget. Keep a later window or external test untouched until the rule is fixed.|A small error improvement must translate to a decision. Separate conditional value, repeated actions and new edges.|
|06:00–07:45|Attack confounding by engagement, recommendation exposure, respondent attrition, uncalibrated scales and shared dates. Independently reproduce headline arithmetic.|No recycling a failed specification on a different slice. Report every failure and distinguish model uncertainty from unidentified outcomes.|
|07:45–08:08|Resolve final live outcomes, verify logs and decide the next field test.|Give the strongest surviving insight, its closest predecessor, the exact remaining gap, and a reproducible handoff.|

## Registration 49 • A genuinely future test on a public graph

**Question.** When a post has no visible discussion, does public attention improve the choice of which posts will next receive a reply? This tests a zero-training-label comparator. Public score is an observed behavioral signal. It cannot demonstrate an expert's incremental private knowledge. We do not display, manipulate, comment on or vote on any item. Ranking and earlier activity can affect exposure. No causal claim.

**Data.** Use the [official Hacker News API](https://github.com/HackerNews/API). Before freezing, checked the API, feed lengths, live clock and field names on one new item only. No later outcomes examined. Use only public listings and direct replies. Retain no titles, text, URLs or public bylines. All entity IDs, keyed author tags, timestamps and summaries stay local under runs/six/live. A keyed digest does not anonymize records. No linking across services. Report aggregate counts only.

**Time and roster.** Eight precommitted UTC origins starting 17:27 on 15 December 2026 at 30-minute spacing, last 20:57. The fixed clock in scripts/six_live.py takes priority. Start capture five minutes before each origin. Read the newest feed and top feed once, examine up to 180 newest items in listing order, stopping at 15 consecutive older items or the end of the request window. Space calls at least .4 seconds, one retry on transport error. Record failed lookups and any missed windows. No substitution of dates. Keep visible live stories aged more than 35 through 65 minutes at origin, of known submitter and score, with zero reported descendants and no children at capture. Windows are disjoint. Classify as question (Ask HN prefix or question mark), then Show HN, then other, using text transiently. Freeze before the origin. A missed origin is a collection failure, never a zero. A snapshot receipt shows file integrity and reported wall time, without independent certification of time of capture.

**Policies.** Each gets the same ceiling of 20% of eligible stories rounded up. All use the lowest integer post ID as final tiebreak. Recent ranks younger first. Meta prioritizes question then Show then other, then recent. Score prioritizes larger displayed score then meta. Feed prioritizes earlier placement in top 500 (missing set to 501) then meta. Strata prioritizes top rank bands 1–30, 31–100, 101–300, 301–500, unlisted, then class, higher score, exact rank and recent. Its matched control keeps its allocation to every joint rank-band and class cell. Make selections uniformly within each cell, including unchanged full or empty cells. The probability of inclusion is the selected fraction. This is a diagnostic of within-cell targeting. It does not match exact exposure.

**Outcome.** After the end of each two-hour interval, recheck the original posts. Count a binary hit if a visible direct reply by a different account is found with creation time in [origin, origin + 2h). A reply created between capture and origin cannot score. It does not remove a post. This is a new visible reply under the stated rules, not necessarily the first reply ever. A qualifying reply suffices. Check up to twenty listed children per story, stop after a hit. Unresolved parent, incomplete child list without a verified hit, or request failures that could hide a hit yield unknown, never a default zero. Deleted or dead replies do not count as visible. Follow-up is staggered starting 30 seconds after the horizon and time-limited to about eight minutes. Report the actual window. The API does not reveal all lost or moderated activity.

**Predictions.** H1, score gains strictly over recent. H2, score gains strictly over meta. H3, score does no better than feed. H4, strata does no better than its matched expectation. Score pooled total additional replies captured, with per-cohort accounting. For each difference sum the known outcomes times the difference in inclusion probabilities. Add negative weights of unknowns for the lower end and positive weights for the upper. Hold only if the entire range satisfies the prediction, fail on the opposite side, otherwise unresolved. Empty comparisons cannot pass. For a substantive recommendation require complete collection of eight nonempty cohorts, gains strictly above all three direct controls and positive within-cell targeting using lower bounds, and robustness to dropping any one origin on the direct comparisons. Otherwise stop. No strong inference from one six-hour interval, overlapping exposure, or one platform.

After commit run `.venv/bin/python scripts/six_live.py --collect` once. It resumes by skipping frozen files, never overwrites them and cannot backfill expired windows. Store the output locally and verify freeze digests before scoring. Only the synthetic tests may run before the registration. Append every failure and result below.

## Registration 50 • Direct purchase probabilities and the survey roster

**Before opening respondent rows.** Checked documentation, notices, file headers and hashes, and prior work. The [Survey of Consumer Expectations](https://www.newyorkfed.org/microeconomics/sce) household spending module asks for the probability of specific large purchases over the next four months and separately records reported purchases over the past four months. [Questionnaire](https://www.newyorkfed.org/medialibrary/media/research/microeconomics/interactive/downloads/sce_household-spending-questionnaire.pdf) · [survey calendar](https://www.newyorkfed.org/microeconomics/sce/sce-faq) · [sampling design](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr800.pdf). This is an archive of direct household intentions, with common-method and recall risks, no transaction dates, no seller identifier and no independent forecast receipt. It cannot identify a first-ever buyer or founder knowledge. Do not interpret any result as an operational or population forecast. The association is known from [Potter, note 37](https://www.newyorkfed.org/newsevents/speeches/2016/pot160519) and [Mijakovic, Appendix A2](https://andrejmijakovic.github.io/assets/draft_mpc_sep25.pdf#page=40).

**Files.** [NY Fed Data Bank](https://www.newyorkfed.org/microeconomics/databank) core archives 2013–16, 2017–19, 2020–24 and latest, plus the [spending module](https://www.newyorkfed.org/medialibrary/media/research/microeconomics/interactive/downloads/sce-household-spending-microdata.xlsx). Keep original core filenames and store the module as households.xlsx under ignored data/six/. SHA-256 pins in [the reader](../scripts/six_panel.py) must all match. Keep all input and row outputs private. The [data terms](https://www.newyorkfed.org/privacy/termsofuse) and source notices apply. No survey questions were administered here. The bank bears no responsibility for our analysis.

**Intake only.** Parse core date, ID and tenure. Compute panel month as one plus calendar months since first observed core participation. Require no ambiguous keys. Join same-month core to spending responses August 2016 through August 2026 where present. Retain nine raw checklist codes and seven raw percentages, no implicit zeroes. Month 2 through 8 with a same-month core row is a conservative proxy for being able to stay another four months. It is computed at origin. Contrast it with months 9 through 12. Count exact-next-wave records without reading later purchase values as outcomes. This is an unweighted decision sample. Check response coding, missingness and the calendar before any models. No association or directional outcome analysis. The clocks permit survey-wave ordering, with possible gaps or overlap at month boundaries.

S1 ≥95% same-month linkage across spending records. S2 higher return rate in months 2–8 than months 9–12. S3 ≥70% return for months 2–8. For both return tests require the successor month no later than the last released spending wave and include everyone with a linked core in the denominator. S4 ≥90% of spending rows have seven forecasts in [0,100]. S5 exact agreement across two separately implemented readers on all core and included spending key counts, date spans, and SHA-256 of sorted dates, respondent codes, core tenure and calendar age, nine raw checklist fields and seven numeric forecasts with missing values retained. Each holds iff stated. Stop on invalid inputs, failed S1 or S5, unresolvable category coding or broken calendar. Record S2–4 failures without changing age limits. Reserve January 2024 and later outcome windows for a later temporal check. Aggregate structural checks cover the entire release. Do not inspect future predictive performance while developing. The [missing-data helper](../scripts/six_bounds.py) has been tested on synthetic completions only.

Run after commit from research/ with two threads. Install openpyxl for read-only ingestion into runs/six/lib if needed. No spreadsheet is changed.

```sh
PYTHONPATH=runs/six/lib .venv/bin/python scripts/six_panel.py > runs/six/structure.json
.venv/bin/python scripts/six_panel_check.py > runs/six/other.json
.venv/bin/python -c 'import json; from pathlib import Path; d=Path("runs/six"); assert json.loads((d/"intake.json").read_text())==json.loads((d/"other.json").read_text())'
```

[Registration 50 scoring and subsequent SCE studies](six_purchase.md) include the source attribution, coding, missing-outcome assumptions and all audit rules.

### Freeze receipt 1 · before follow-up

Times in UTC on 15 December. Each hash covers one local frozen JSON snapshot and its policies. Identities and raw records stay local. Hashes cannot authenticate API truth or independently prove local wall time.

|Origin|Sealed|Eligible|Slots|Failed item reads|SHA-256|
|---|---|---:|---:|---:|---|
|17:27:00|17:22:41|22|5|0|bb00e45dbfd65e6c3658f142dbceb74d13ad6fc082db259be5048055b335fe92|

### Freeze receipt 2 · before follow-up

|Origin UTC|Sealed UTC|Eligible|Slots|Failed item reads|SHA-256|
|---|---|---:|---:|---:|---|
|17:57:00|17:52:47|30|6|0|bff012edc508418555983c7ea5a3f181216bff3476a7548296e87ee4a76dbaab|

## Evidence collected alongside the live test

The [three-page brief](../docs/six-hour-brief.pdf) covers the two archived studies and the next founder decision. The future public-graph test above is a separate behavioral comparison.

| Study | What changed | Evidence |
|---|---|---|
| [50–53](six_purchase.md) | An exact question improves aggregate probability accuracy in development. A smaller list change closes some of the uncertainty from missing outcomes. | Household self-reports, development dates only. |
| [54–55b](six_transfer.md) | A fitted weight distinguishes paired stress conditions yet loses narrowly to a fixed blend. Free local fitting fares worse. | Training-label restrictions simulated across six familiar categories. |
| [56](six_confirm.md) | Probability improvement transfers to 2024. The headline shortlist criterion is unresolved. | Three pre-reserved later dates in the same survey. |
| [57–58](six_attendance.md) | The exact offer adds little over nearby hypothetical offers. A single forecast improves error over recorded history. | Recorded visits to one facility in the following semester. |
| [59](six_verification.md) | A team can plan checks by the names on which lists disagree. | Outcome-free schedule replay assuming every record can be recovered. |

[Automatic pilot implementation](../docs/automatic-pilot.md) exercises the donor requirement, graph ablation, operator, matched exchange, time locks and blinded verification on fictional data. The primary missing evidence remains a founder forecasting other people's new account actions before independently tracked outcomes. The supplied graph evidence cannot substitute for it.

### Freeze receipts 3–4 · before any follow-up check

|Origin UTC|Sealed UTC|Eligible|Slots|Failed item reads|SHA-256|
|---|---|---:|---:|---:|---|
|18:27:00|18:22:47|37|8|0|3b4daa177e5bededb09b6b38512c186ab654cc223f0a5336817daf38c7dad7cb|
|18:57:00|18:52:48|28|6|0|5de7708ea23d2dc2a5b300c224355aa7619393f7b58d97b67bfee5904fa24a3f|

### Freeze receipts 5–6 · before their follow-up checks

|Origin UTC|Sealed UTC|Eligible|Slots|Failed item reads|SHA-256|
|---|---|---:|---:|---:|---|
|19:27:00|19:22:45|42|9|0|e30c252a663b797c4928725db075f0bbb364618fc7af9484aa6ead9172b5f9d1|
|19:57:00|19:52:41|24|5|0|90c3b4b9103598497e1aecd189c3339513fba7e0a8c35f8ed27d8bbd9d71effd|

### Freeze receipts 7–8 · before their follow-up checks

|Origin UTC|Sealed UTC|Eligible|Slots|Failed item reads|SHA-256|
|---|---|---:|---:|---:|---|
|20:27:00|20:22:33|26|6|0|7a625ed3c851437ff75cf1c092253ddf127f43cf8510185b1961f395e2441b9f|
|20:57:00|20:52:27|14|3|0|b2ec7bae3206257f0076fc0bc49febece81cf6dda6d6dbc7d06fb724505631b4|

## 49 · Scoring (written after the run)

**Stop. All four predictions remain unresolved.** The [collector](../scripts/six_live.py) froze eight nonempty cohorts on time. Seven follow-ups completed. The seventh **attempt** (20:27 UTC origin) logged a ValueError at 22:38:39 UTC, 219 seconds past the allowed 22:35 cutoff. The log cannot establish the cause of the delay. There is no follow-up file for those 26 stories. No substitution, retrospective reads or new run. One other story could not be validated. Of 223 eligible posts, 196 have resolved outcomes, including 10 with at least one qualifying direct reply. An unknown remains a possible hit or miss.

Times are UTC on December 15. The first column identifies the origin, and the second gives the follow-up read window. The last six columns show confirmed hits or the full range given unknowns. Matched is the expected count after preserving each stratum's selection quota. Each method has 48 slots in total.

| Origin | Follow-up | Posts | Slots | Known hits on roster | Unknown | Recent | Meta | Score | Feed | Strata | Matched |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|17:27|19:27:30–39|22|5|1|0|0|1|0|1|1|1|
|17:57|19:57:30–43|30|6|3|0|1|0|1|1|1|1|
|18:27|20:27:30–46|37|8|1|0|0|0|1|1|1|1|
|18:57|20:57:30–41|28|6|0|0|0|0|0|0|0|0|
|19:27|21:27:30–50|42|9|4|0|1|0|2|1|2|1.25|
|19:57|21:57:30–39|24|5|0|1|0|0|0|0|0|0–0.05|
|20:27|Missed|26|6|0 confirmed|26|0–6|0–6|0–6|0–6|0–6|0–6|
|20:57|22:57:30–36|14|3|1|0|0|0|1|1|1|1|
|**Pooled**|7 of 8|**223**|**48**|**10**|**27**|**2–8**|**1–7**|**5–11**|**5–11**|**6–12**|**5.25–11.30**|

**Paired differences in captured hits.** Each missing outcome counts once, with its signed difference in selection probability. Common selections cancel. These ranges cover possible completions of the roster. They do not quantify sampling uncertainty.

| Prediction | Changed slots | Known gained | Known lost | Full paired range | Verdict |
|---|---:|---:|---:|---:|---|
| H1 score > recent | 34 | 4 | 1 | −1 to +7 | Unresolved |
| H2 score > meta | 35 | 5 | 1 | −1 to +9 | Unresolved |
| H3 score ≤ feed | 28 | 1 | 1 | −4 to +4 | Unresolved |
| H4 strata ≤ matched | 69149/6820 | 11/12 | 1/6 | −123/110 to +113/44 | Unresolved |

**The recommendation fails on all three requirements.** Follow-up was incomplete, all four lower endpoints were nonpositive and the three direct advantages failed the leave-one-origin check. The minimum lower endpoints after omitting any one origin were −2, −3 and −5 respectively. Even omitting only the missed cohort gives +3 versus recent, +4 versus metadata and **zero versus the existing feed**. That last comparison is a useful warning about weak baselines. Public attention could reflect exposure or news value. These data tell us nothing direct about the incremental value of a founder.

**Audit.** All eight 500-item feed pairs were captured starting 300 seconds before their origins. Across 788 candidate lookups, every capture reached the 15-older-item stopping rule with zero reported errors. Seals preceded origins by 252–273 seconds. The seven completed follow-ups began 30 seconds after their respective horizons, ending 36–50 seconds after. Zero transport errors or pre-origin reply flags were recorded on those seven. A flag only covers children examined before stopping. The 19:57 missing outcome has reason `story`. The missed cohort has no such diagnostics. The collector exited successfully despite the logged missed window. Inspect the file inventory and the scorer's completeness check, never process exit alone.

After the collector finished, ran `.venv/bin/python scripts/six_live_score.py` once on the local files. The [scorer](../scripts/six_live_score.py) reconstructed the rankings and checked disjoint identities. A separate local calculation matched all 15 file hashes to the log, confirmed earlier freeze receipts in both repositories and verified all six policy totals and four paired ranges for each cohort, the pooled data and each omission. It assigned unknowns to each side's favorable extremes separately. This verifies arithmetic and file consistency. It cannot recover missing observations or independently authenticate API clocks.

## Decision after registrations 49–59

The best supported change to the proposed [founder study](../docs/automatic-pilot.md) is to preserve the incumbent list, freeze a simple transferable model and log exactly which accounts move. Ask separately about the action and subsequent use. Verify disputed outcomes without showing the verifier scores. Aggregate probability accuracy, action at a fixed capacity, and value conditional on action can give different answers. Evidence for better self-forecasts does not settle the central question of third-party private information. Keep the learned model on hold until that question has evidence from independent outcome logs.

### Follow-up after the six-hour window

[Registration 60](joint_verification.md) closes an operational gap in the pilot. The two-comparison review in 59 can finish while a founder-only or operator comparison remains undecided. Use the [five-comparison planner](../docs/automatic-pilot.md#verification-for-all-five-comparisons) for the full claim. The extra evidence is a mathematical argument and 21 synthetic checks. There are still no real partner forecasts.
