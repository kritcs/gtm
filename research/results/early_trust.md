# Do twenty earlier outcomes tell us whose forecasts to trust?

[Plan](../docs/early-trust-plan.md) · [Prior panel result](expert_transfer.md)

## 66 · Eligibility, registered before any forecast scoring

**Study population.** The [FiveThirtyEight contest repository](https://github.com/fivethirtyeight/nfl-elo-game) lists five seasons. The 2017 CSV lacks a person key. Use 2018, 2019, 2021 and 2022 with the [historical model file](https://github.com/fivethirtyeight/data/blob/master/nfl-elo/README.md). Only the archived pregame probabilities enter as forecasts. Archived versions may differ from those shown live. Hold 2022 aside from predictive analysis until a separate decision. The [2021 rules](https://mysportsanalysis.com/blogs/sports-fivethirtyeight/how-to-play-our-nfl-forecasting-game) describe model visibility and revisions until kickoff. Readers may themselves use models. Person IDs identify accounts within season. There are no per-answer timestamps. This is an as-of-kickoff replay under those rules, with no claim to reproduce an independent expert or a live decision.

**Access and screening.** [Reader, Wayback timestamps, URLs and hashes](../scripts/early_intake.py). Place files as named in ignored runs/early/. The live archive redirected, a 2019 download hit HTTP 429 before a successful retry, and several season model snapshots were unavailable. Use one all-season snapshot. Also screened alternatives including professional macro forecasts and basketball research. Before 66, inspected file metadata, headers, a few isolated input examples, team names, week and outcome coding and schedule schema. No joint user probability and outcome analysis. Only share aggregate reports.

**Rule.** Reconstruct weeks from seven-day blocks starting with each season's first regular game. Validate every dated fixture in weeks 1–16 against the exact ordered week and team key. The outcome field must agree with a team1 win, loss or draw using the scores. Treat the forecast as team1 probability by file convention. Draws get target 0.5 for both error and fitting. This departure from contest scoring avoids replacing outcomes after observation. Keep recorded 50% forecasts because skipped games and deliberate indifference may be indistinguishable. Count distinct respondent keys, never pool identities across seasons.

Sort the calendar by date then team1 and team2, fixing **the same first 20 fixtures for all advisers**. This cap counts unique outcomes globally within season, even for a method pooling thousands of ballots. Require all 20 records for eligibility at every budget. This defines an early-active cohort. Small budgets mask labels within that cohort. They are not an online study of the first day of participation. Test on every fixture in weeks 6–16. No eligibility decision uses return, later accuracy or a later forecast. No ranking across asynchronous games.

| Gate | Hold iff in every season |
|---|---|
| A1 | Full one-to-one schedule coverage, unique fixture keys, no conflicting outcome, both model probabilities in [0,1]. |
| A2 | No duplicate account per fixture, missing account or invalid probability. |
| A3 | Support ends by week 4, at least eight calendar days before test, all eleven test weeks covered. |
| A4 | At least 500 eligible readers and at least 100 eligible respondents per test game. |

Run `.venv/bin/python -m scripts.early_intake` after committing. Any failed gate stops the original design. Report failures before changing any rule. Never load a held-out season into a predictive comparison as part of eligibility checks.

## 66 · Scoring (written after the run)

**A1–4 hold** at `0d775d2`. Each season had 240 matched games through week 16. There were zero outcome disagreements, duplicate keys, missing account IDs, invalid ballots or invalid model probabilities in scope. A mixed-type warning for unused historical columns led to setting low_memory=False on the schedule read after intake. Numeric fields were already explicitly parsed. All gates run again in the scorer.

| Year | Answered any of first 20 | Answered all | Returned at least once | Last support → first test | Test games | Min active | Active ballots | Recorded 50% | Draws early / test |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| 2018 | 7,621 | 2,169 | 1,630 | Sep 16 → Oct 11 | 162 | 1,063 | 212,321 | 1,711 | 1 / 0 |
| 2019 | 7,255 | 2,604 | 2,169 | Sep 15 → Oct 10 | 162 | 1,405 | 277,741 | 2,207 | 1 / 0 |
| 2021 | 5,578 | 1,937 | 1,604 | Sep 19 → Oct 14 | 160 | 900 | 202,117 | 1,427 | 0 / 1 |
| 2022 | 6,122 | 2,264 | 1,821 | Sep 18 → Oct 13 | 160 | 1,122 | 223,058 | 1,918 | 1 / 1 |

## 67 · What does getting the right person's history buy?

**Registered before scores.** Use 2018, 2019 and 2021. No predictive analysis on 2022. The primary task is combining one active adviser's forecast H with the statistical forecast B at kickoff. The adviser does not have to return at every test. B is elo_prob1. Repeat with qbelo_prob1 as a stress test of reference quality, without choosing the better result. Both sources may keep learning from public games. The outcome cap is on the combining rule only. Most later games share teams, participants and season conditions. The individual ballots are not independent outcome draws.

**Policy.** Write x = H − B and e = y − B, with fractional y on draws. Mask all except the first n common outcomes for n = 0, 1, 5, 10, 20. For person i use

    qᵢ = 0.25 + Σ xᵢ²,    aᵢ = 0.125 + Σ xᵢ e
    wᵢ = clip(aᵢ/qᵢ, 0, 1),    forecast = B + wᵢ xᵢ.

This minimizes early squared loss plus 0.25 times the squared distance from half trust, equivalent in curvature to one half-point disagreement. All weights freeze before the test. The main comparison is at **20 outcomes**. Smaller n describe the path. With zero labels every fitted policy starts at half.

**Competing explanations.** Include B, H, half trust and a single pooled weight from the clipped ratio of the means of a and q. Include a second label-free rule with weight 0.125/qᵢ. It sees the same early advice and assumes no directional correction is needed. A person who often departs far from the model will get less weight even if no outcomes are known. Beating random assignment alone could reflect this behavior.

At each game average squared error over the active eligible accounts, then average games within year and years equally. Also score all eligible accounts with B substituted for absent ballots. For a within-game uniform random reassignment of early weights (including self), expected loss is e² − 2e mean(w) mean(x) + mean(w²) mean(x²). Compare also with the deterministic common mean weight for those active, which removes weight variance. Both are diagnostics using the available panel. For a **single collective prediction** compare mean personalized prediction with B + mean(w) mean(x), simple crowd, half-crowd blend and B. No claims about gathering an entire crowd at one startup.

**Hardest fixed comparison.** For the same test averaging E, the unattainable best constant in hindsight is v = clip(E[xe]/E[x²],0,1). Let m = E[wx²]/E[x²]. When E[x²]=0 the policies agree. Writing L for squared loss averaged as above gives

    L(v) − L(local) = 2 E[(w−m)xe] − E[(w−m)² x²] − (L(m)−L(v)).
                     └─ alignment ─┘   └─ dispersion ─┘   └─ calibration gap ─┘

Expand the square and use E[(w−m)x²] = 0. The last two terms are costs. m uses later unlabeled inputs and v uses later labels. Neither is a deployment rule. Report the pooled and each season's hindsight benchmark. This is a diagnostic of the familiar [estimation cost of fitting forecast combinations](https://warwick.ac.uk/fac/soc/economics/staff/academic/wallis/publications/smithwallis_obes_09.pdf) in a setting with repeated advisers. [Forecasting forecaster accuracy](https://www.cambridge.org/core/journals/judgment-and-decision-making/article/forecasting-forecaster-accuracy-contributions-of-past-performance-and-individual-differences/914F973B8C6A9CDCD3F1EA7CF17048D2) already studies persistence. We make no novelty claim for either concept.

**Decision.** Choose one of two sides per fixture at kickoff. Give exact expectation for probability ties within 1e−12 of .5, and .5 credit for drawn games. Report expected hits and fraction of decisions changed under shared tie breaking. A top-five list across games would assume advance access to other forecasts. No such assumption here. Show deletion ranges for removing one season and one season-week, descriptive rather than confidence intervals.

| Prediction | Holds strictly iff pooled at 20 on ordinary Elo, except where indicated |
|---|---|
| P1 | Local Brier below half. |
| P2 | Local below uniform random reassignment. |
| P3 | Alignment positive but smaller than dispersion. |
| P4 | Local loses to the hindsight constant. |
| P5 | Local fails the deployment criterion below. |
| P6 | Independent implementation agrees within absolute 1e−10 for 235 values including every budget, season and pooled result on the primary reference. Failure blocks interpretation. |

Deployment requires lower individual Brier than B, H, half, pooled, blind, reassigned, active mean weight and the hindsight constant, and higher hit rate than each of the five deployable controls (B, H, half, pooled, blind). Require these inequalities pooled, after dropping each season and after dropping each season-week. For arithmetic ties within 1e−12 count no strict win. This conservative hurdle screens whether personalization is worth building for a decision. Losing to an oracle alone need not mean a policy lacks practical value.

From research/ run `.venv/bin/python -m scripts.early_audit > runs/early/check.json` then `.venv/bin/python -m scripts.early_trust > runs/early/discovery.json`. [Independent CSV reader](../scripts/early_audit.py) · [Primary and checks](../scripts/early_trust.py). Only aggregate statistics are output.

## 67 · Scoring (written after the run)

**P1 failed. P2–P6 held. Deployment failed.** Registration `4d7b778`. Across 484 test games, assigning each reader their learned weight reduced error relative to a random reassignment. Simply applying the active group's mean weight to everyone was slightly better still. The rule trained on disagreement alone beat the individually fitted rule in all six season by reference comparisons. These comparisons share outcomes.

The independent streaming implementation checked 235 primary quantities with a maximum absolute difference of 2.23 × 10⁻¹⁶ or less. This covers scores for B, H, half, pooled, local and random assignment, three hit rates, two moments and the seasonal pooled weights. The discovery checks exclude the blind rule and second reference. The [2019 descriptive comparison](https://rory-mcgurty.medium.com/a-comparison-of-reader-forecasts-versus-elo-based-forecasts-in-fivethirtyeights-nfl-forecasting-4ae6e9f2383f), found during the field-convention check, already discussed overall reader accuracy relative to Elo. Our registration asks about personalizing later weights.

### Reading the result

Brier loss, lower is better. QB denotes the quarterback-adjusted file field. All entries use identical accounts at a given game. The oracle is the best in-sample constant on that evaluation row.

| Reference, season | Model | Reader | Half | Pooled | Blind | Personal | Shuffled | Active mean | Oracle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Elo 2018 | .219688 | .227248 | .218906 | .218127 | .218212 | .218371 | .219739 | .218409 | .218123 |
| Elo 2019 | .212111 | .222422 | .212211 | .211877 | .210682 | .212836 | .214599 | .212858 | .210896 |
| Elo 2021 | .237235 | .242272 | .234395 | .234359 | .234783 | .234889 | .235860 | .234126 | .234100 |
| **Elo mean** | .223011 | .230647 | .221837 | .221454 | **.221226** | .222032 | .223399 | .221798 | .221107 |
| QB 2018 | .210174 | .227248 | .214362 | .212336 | .210792 | .213845 | .215780 | .214234 | .210172 |
| QB 2019 | .206434 | .222422 | .210144 | .207928 | .207141 | .209465 | .210545 | .208968 | .206415 |
| QB 2021 | .237183 | .242272 | .234693 | .234423 | .234337 | .235523 | .238052 | .235546 | .234371 |
| **QB mean** | .217930 | .230647 | .219733 | .218229 | **.217423** | .219611 | .221459 | .219583 | .217514 |

| Early labels | Pooled | Blind | Personal | Shuffled | QB pooled | QB blind | QB personal | QB shuffled |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | .221837 | .221837 | .221837 | .221837 | .219733 | .219733 | .219733 | .219733 |
| 1 | .223678 | .221282 | .224062 | .224062 | .219706 | .219014 | .220639 | .220387 |
| 5 | .222129 | .220865 | .223020 | .223937 | .218784 | .218201 | .219990 | .220641 |
| 10 | .221918 | .220981 | .222605 | .223668 | .218229 | .217712 | .220562 | .221803 |
| 20 | .221454 | .221226 | .222032 | .223399 | .218229 | .217423 | .219611 | .221459 |

The blind rule sees n early pairs of forecasts and zero explicit labels. Later forecasts can themselves reflect earlier results. This contrast tests the additional use of labels in the weighting formula. It cannot recover what readers would have said without any access to earlier games.

**Why shuffling is insufficient.** Conditional on one game, the random weight at any receiving row has the active mean and variance. For squared loss,

    loss(shuffled, in expectation) − loss(personal)
      = mean(x²) Var(w) + loss(active mean) − loss(personal).

The first term is always nonnegative. For Elo the apparent .001367 gain equals .001601 from the variance term **minus .000234** lost to the deterministic control. For QB, .001848 equals .001876 minus .000028. This is an arithmetic decomposition. The active mean uses contemporaneous information on who was present. Its difference from personal changes sign when some seasons are omitted. The more stable finding is the loss to pooled and blind.

**Why the hindsight constant wins.** Personal gain over the best fixed weight was .000921 alignment − .001744 dispersion − .000102 calibration = −.000925 on Elo, and .001096 − .002012 − .001181 = −.002097 on QB. The Elo hindsight constant placed .30879 on the reader, compared with .15108 for QB. These numbers cannot be deployed on those test games.

| Active side accuracy at 20 | Model | Reader | Half | Pooled | Blind | Personal |
|---|---:|---:|---:|---:|---:|---:|
| Elo | .626890 | .629753 | .634030 | .628809 | .629526 | .630505 |
| QB | .643428 | .629753 | .641613 | .642949 | .641786 | .641039 |
| Elo fraction differing from personal | .089175 | .118407 | .062321 | .060564 | .069495 | 0 |
| QB fraction differing from personal | .097757 | .096373 | .062799 | .063814 | .068860 | 0 |

At **63.83%** average participation, falling back to the model when absent yielded .222433 personal versus .221882 blind on Elo, .218870 versus .217552 on QB. Combining the entire panel changes the question. Across games, crowd alone scored .216243, half crowd .218236, crowd blended with the active mean .218724 and average personalized forecast .218602 on Elo. Corresponding QB figures were .216243, .216132, .215782 and .215647. A single individual cannot stand in for a crowd.

**Deletion checks.** Elo gain of personal over blind was −.00116 to −.00013 after deleting one season and −.00121 to −.00030 after deleting a season-week. Versus pooled these ranges were −.00074 to −.00039 and −.00069 to −.00045. Versus reassignment they were +.00117 to +.00157 and +.00131 to +.00141. Versus the model, the side-choice gain ranged from −.00220 to +.01488 on season deletion. On QB, the personal loss to blind was .00176–.00269 on season deletion and .00188–.00259 on week deletion. All deletions are descriptive. These verdicts do not establish that using labels is intrinsically bad.

## 68 · A test of smaller updates, registered before scoring 2022

**Separate confirmation season.** Keep the 66 roster and 67 evaluation. Only the twenty-label endpoint. Compare both references on the same 160 later games. Confirm the shuffle finding, the active mean and the blind comparison under a different season. Test one deliberately small update of the blind forecast toward the personalized forecast. A quarter is a coarse fixed choice motivated by the discovery ratio .000921 / (2 × .001744) ≈ .264 about m. The new anchor is the deployable blind forecast, so this ratio does not optimize the new path. Do not fit the fraction on the held-out year.

Let F be the blind forecast, D be personal minus F. For any common fraction t between zero and one,

    gain(t) = L(F) − L(F + tD) = t T − t² C
    T = 2 E[D(y−F)]       C = E[D²].

If T ≤ 0, no positive fraction along this particular path can help Brier loss. If 0 < T < C, there is a useful direction and full updating goes too far. Report the descriptive hindsight optimum clip(T/(2C),0,1) and maximum possible gain, with zero movement at C = 0. This bound covers the entire specified line, never all possible trust learners. Compute it only after freezing t = .25.

| Prediction | Hold iff, on **both** references unless specified |
|---|---|
| R1 | Personal beats random reassignment on Brier. |
| R2 | Personal loses to the same active mean weight for all. |
| R3 | Personal loses to blind. |
| R4 | 0 < T < C. |
| R5 | Quarter beats full updating. |
| R6 | The quarter step fails the joint decision gate, meaning it does not beat blind in both Brier and hit rate under both references with and without each week. |
| R7 | Independent scorer agrees to 1e−10 on all 28 aggregate values, otherwise stop. |

Require >1e−12 for strict gains. Report week deletions, no significance claim. 2022 passed coverage screening and has never entered an earlier predictive fit. It shares teams and potentially people with discovery seasons. The setup is a time check in the same contest.

After committing run `.venv/bin/python -m scripts.early_recheck > runs/early/recheck.json` and `.venv/bin/python -m scripts.early_replay > runs/early/held.json`. [Replay and decision gates](../scripts/early_replay.py) · [Independent calculation](../scripts/early_recheck.py).

## 68 · Scoring (written after the run)

**R1, R2, R3, R5, R6 and R7 held. R4 failed.** At `9d93838`, the 2022 comparison supported the caution about shuffling and the value of the outcome-blind control. It rejected our prediction that a small positive fraction of the update should help with both models. The quarter-step recommendation failed. The audit matched all 28 quantities within 1.12 × 10⁻¹⁶.

![Personal weighting beats random reassignment but loses to equalized active weights and early disagreement in discovery and 2022](../docs/early-trust.svg)

**A new season, 160 games, 223,058 responses.** Averaging active readers within games avoids treating 223,058 responses as independent outcome observations. Coverage was 61.58%. The rows use the same outcomes and readers.

| Policy | Elo Brier ↓ | QB Brier ↓ | Elo side accuracy ↑ | QB side accuracy ↑ |
|---|---:|---:|---:|---:|
| Model | .219022 | .215525 | .621875 | .628125 |
| Reader | .227144 | .227144 | .630442 | .630442 |
| Half | .217887 | .216981 | .638711 | .642946 |
| Pooled fit | .218325 | .215385 | .624509 | .628306 |
| Disagreement alone | .217488 | .214967 | .630378 | .634005 |
| Personal fit | .218085 | .216246 | .628271 | .632659 |
| Quarter step | .217516 | .215062 | .630310 | .634244 |
| Shuffled weights, expectation | .218119 | .216750 | — | — |
| Active mean weight | .217390 | .215214 | — | — |
| Best constant in hindsight | .217094 | .215042 | — | — |

**The conclusion changes with the control.** The personal fit gained .000035 and .000504 over shuffled weights, yet lost .000695 and .001033 to a common active weight. The randomization variance terms alone were .000729 and .001537. Omitting one week changed the sign of the Elo shuffle result (−.000058 to +.000089). It never reversed the loss against the active mean or disagreement alone for either model. The common early pooled fit is a different comparator. Personal weighting beat that fit on ordinary Elo in 2022 and lost on QB. Nor did winning on probability error guarantee winning the choice. Of the tabulated single-adviser decisions, half had the highest hit rate on both.

**Could any smaller fraction rescue the update?** On Elo, T = .00005239 and C = .00064874. Even choosing the fraction in hindsight gave 4.04% of the full move and a maximum gain over disagreement alone of **.00000106**. On QB, T = −.00007626 and C = .00120264, so **no positive common fraction** improved Brier on this realized sample. The slopes crossed zero under single-week deletions for both models. A population claim about the sign would be unwarranted.

The quarter step changed .575% and 1.266% of choices relative to blind. Its Brier loss exceeded blind by .000027 and .000094. These disadvantages persisted under every one-week deletion (.000006–.000044 and .000075–.000129). Hit differences were −.000068 and +.000239. Both changed sign on deletion. Compared with full learning, the quarter step did reduce Brier by .000569 and .001185. With model fallback, full personal loss was .218450 versus .218093 blind on Elo and .215980 versus .215225 on QB.

**Interpretation.** A rule that sees only early forecast disagreement beat explicit personal updating in every season against both references. That does not imply individual advice is useless. Even in 2022, the simple half blend predicted the winning side more often than either single source under both references. The whole crowd averaged .212932 Brier on these games. One customer outcome per account is a different setting. No conclusion about private founder information, prospective response, or ranking lift follows from this contest.

**Diagnostic export repair.** On inspecting the first output, the auxiliary key `cost` had been overwritten by C when two dictionaries were merged. The scorer had already verified both identities separately. The independent check used the distinct `C` field. Keep `cost` for the dispersion around m and `path_cost` for C. No edits to the preregistered formulas or the gates. Added a regression test where these terms differ. Rerun the frozen script after committing, requiring exact equality of every score, verdict and other diagnostic and recovering dispersion directly from the original moments. This is a serialization repair only.

[Implications and a counterexample](../docs/trust-controls.md) · [Reusable audit](../fprior/trust_audit.py)

**Repair verified · 17 December KST.** Replayed 68 at `5f6f01e`. After mapping the renamed C field, the original and new outputs matched exactly across 124 scalar entries, all single-week deletions, all gates and the audit result. The separately recovered dispersion was .0006981703 for Elo and .0013159786 for QB, agreeing with the original moments to 1e−14. The respective update costs C were .0006487445 and .0012026385. The fix changes no score or conclusion.
