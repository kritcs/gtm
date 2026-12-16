# Do specialists know which individual will act?

[Plan](../docs/third-party-plan.md) · 16 December 2026 KST

### Commercial sources screened first

The [B2B consulting study](https://www.mdpi.com/2571-9394/2/3/15) compares salespeople with a model on closed opportunities. We found no public deal-level forecast release. [GitLab describes snapshots](https://handbook.gitlab.com/handbook/enterprise-data/marketing-analytics/marketing-analytics-data/marketing-analytics-data-l2r/) with [controlled access](https://handbook.gitlab.com/handbook/enterprise-data/data-governance/data-management/). [Maven's company is fictional](https://mavenanalytics.io/data-playground/crm-sales-opportunities). [Olist](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist) does not document a human forecast of a later lead outcome. This screen does not establish that no such release exists.

## Registration 61 · Is the court archive usable?

The [Supreme Court Forecasting Project](https://wusct.wustl.edu/) recorded legal specialists' predictions for new justice–case pairs. [Ruger et al., pp. 1168–71](https://wusct.wustl.edu/media/man2.pdf#page=20) describe posting before oral argument, later coding outcomes and exclusions for ambiguity. The authors attest to timing. We have no independent time receipt. The authors [corrected an input bug after the term](https://wusct.wustl.edu/data.php.html). The archive's machine therefore serves as a retrospective reference. Expert slots are anonymous and local to a case. The published comparisons are known. No pristine holdout, actual probabilities, stable expert ID or claim about customers.

Before registration we read the paper's methods, website notices, archive headers, an example feature row, one historical row, HTML structure on the first two cases with disposition words masked, and the membership lists in a template. No accuracy calculation or association screen. The command-line HTTP client received a 403 for the data description, available via the public web page and Python requests. No sign-in. Use public static pages only, no scripts executed from them. Keep all raw inputs private. No redistribution license established.

**Roster.** All numeric case links in [the case index](https://wusct.wustl.edu/cases.php.html). Parse each posted model, expert and actual division into disjoint reverse and affirm sets covering all nine distinct members. Abstention, recusal, ambiguous text or missing membership makes that column unknown. Require a displayed argument date, a complete model and at least two complete experts for eligibility. A fully linked case adds all nine known actuals. Preserve unknowns. Check optional matching to the authors' final input dockets separately. Never add replication-only cases. Two readers independently reconstruct all vectors. Count expert variation within eligible cases from their fraction predicting reversal.

| Intake prediction | Hold iff |
|---|---|
| D1 | At least 65 cases listed |
| D2 | At least 60 fully linked cases |
| D3 | Every page fetched, parsed and both readers agree exactly |
| D4 | At least 40 eligible cases with some variation across justices in the fraction predicting reversal |

Require D1–3 for model scoring. D4 is a warning about scope. Report every failure. Fix technical problems with a fresh registration before re-running. No predictive comparisons here. From research/ run `.venv/bin/python -m scripts.court_intake` after publication. Cache once under ignored runs/third/court/. [Reader](../scripts/court_intake.py) and [independent implementation](../scripts/court_check.py).

## 61 · Scoring (written after the run)

D1 and D4 hold. 76 cases listed and fetched, 61 varying panels. **D2 fails** with 59 complete out of 66 eligible cases. **D3 fails.** 75 pages agreed, covering 324 complete vectors. The one discrepancy was a model column. The split-on-whitespace reader treated two comma-joined surnames as one token. Inspection of out-of-vocabulary tokens also found a single-letter error in one surname. Stopped before scoring. Original local vectors digest `7f9e2b4542fd741b31f80187489b1a7a4e817314a67b2691c2bf13ca65881c64`.

## Registration 61a · Text corrections only

Recognize the comma between Souter and Thomas as a delimiter and the unique typo Ginsbug as Ginsburg. A corrected ballot must still be a disjoint partition of all nine justices. Apply uniformly before checking complete ballots. Keep incomplete votes, recusals, split opinions and unexplained text unknown. No reconstruction from a majority count or another ballot. D1–4 and all thresholds unchanged. Reuse cached pages and the same command, preserving the prior result separately. Add a count of eligible docket links for the optional historical comparator. The initial index and final replication archive have respective SHA-256 digests `f777cae561c0e03c30d6cda5173bb45aa8b732028f47bfc4e41d4fee1c22b56c` and `f6227c64177fa9188ceeb4ea703fa46e94a49e691037642270e0c045a88c253a`.
