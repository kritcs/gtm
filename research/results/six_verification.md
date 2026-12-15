# Which missing outcomes should a team verify?

[Source, population and attribution](six_purchase.md) · [Founder pilot](../docs/belief-pilot.md) · [survey terms](https://www.newyorkfed.org/privacy/termsofuse)

> Source: Survey of Consumer Expectations, © 2013-26 Federal Reserve Bank of New York (FRBNY). The SCE data are available without charge at [www.newyorkfed.org](https://www.newyorkfed.org/microeconomics/sce) and may be used subject to license terms posted there. FRBNY disclaims any responsibility or legal liability for this analysis and interpretation of Survey of Consumer Expectations data.

## Registration 59 · Follow-up effort after the decision

**Motivation.** The 2024 comparison left the signs unresolved. Leave that period closed. Use the existing 14 development dates from 53 only to design a verification protocol. No new forecast model, fitting, changes to policies or scoring of purchase values. The code reads an empty/nonempty flag from the label column. This is a schedule simulation on historical missingness. No attempt will be made to find or contact any participant. A verification here assumes perfect retrieval of every missing report for one household. Real retrieval may be impossible. It costs one verification per person, separate from any historical training budget.

**Fixed question.** For each date, compare Individual against B and against Individual using the matched exchange in the purchase prediction, holding the forecast for response fixed. Same definitions as 56. For a person-category outcome i and reference j, let dᵢⱼ be the difference of inclusion indicators divided by six times that category's quota. A category appears at most once per person per date. If missing outcomes admit any binary completion, the width of the interval for gain vs j is the sum over missing outcomes of |dᵢⱼ|. The sign of each nonzero difference is the same across comparators at that outcome because the proposed list is common and deterministic. Reverse all missing-insider and missing-outsider assignments to attain both extremes jointly. Shared outcomes in a more general repeated design must have signed weights combined before taking absolute values.

**Three distinct goals.** Verifying one outcome removes exactly its absolute weight from width regardless of the answer. It raises the lower endpoint only if that answer favors the proposed list. A verified hit on an added name or verified non-hit on a displaced name raises the floor. No schedule can guarantee a win if an adverse completion already defeats the claim. Exact identification requires resolving every unknown with any nonzero coefficient. Necessity follows by flipping a single uncovered outcome, sufficiency by cancellation of everything outside this set. These statements concern observed list comparisons under unchanged behavior. They cannot price a new contact's causal effect.

For a household h sum these absolute weights over its categories to get two columns A. With b checks choose at most b rows S to minimize the maximum, over columns, of the remaining column sum. Use mixed-integer linear programming with a continuous variable bounding both residual sums, single thread, 30 s cap per optimization and checked primal and dual residuals. In the binary two-column case a shared row weakly dominates either single-column row. After choosing every available shared row or exhausting budget, reduce whichever residual count is larger. Balancing the counts minimizes their maximum at every prefix.

**Design.** Use after-record missingness by household. Compare the optimum to descending summed weight (ties by ascending numeric code), 1,000 nested uniform permutations of all missing households and of only those with any dispute. Use seed 5900+YYYYMM, all missing first then dispute-only draws. Evaluate the maximum residual width within each draw before averaging. Use b = 0, 5, 10 and 20 checks **per date**, clipping to eligible people. Also count how many checks would suffice for exact coverage without knowing who would subsequently return. Average dates equally and report both worst and typical difficulty.

| Prediction | Hold iff |
|---|---|
| V1 After routine follow-up | At most twenty additional checks suffice for exact gains on at least seven dates. |
| V2 Targeting | At ten checks, optimal mean worst width is less than half that from uniform missing-household checks. |
| V3 Cheap alternative | At ten checks, restricting random checks to disputes recovers at least 75% of the possible mean reduction from uniform missing to optimal, with positive denominator. |
| V4 Before routine follow-up | At most two dates admit exact joint coverage with twenty total checks. |
| V5 Computational | Replayed list memberships match directly, solver returns certified answers within normalized tolerance 1e−8, and no chosen residual violates the cross-checks. |

Any unmet prediction fails. Stop V1–4 on V5 failure. These are design calculations for the realized rosters. A tight bound can be negative. A small improvement in width cannot demonstrate a prediction gain.

**Precedents.** [Tan and Clarke, pp. 3–4](https://arxiv.org/pdf/1408.3587#page=3) maximize differences between systems on partially judged rankings. [Carterette, Allan and Sitaraman](https://ciir.cs.umass.edu/pubfiles/ir-475.pdf) study efficient judgments for distinguishing retrieval systems. [Sawade, Landwehr and Scheffer](https://proceedings.neurips.cc/paper_files/paper/2012/file/92fb0c6d1758261f10d052e6e2c1123c-Paper.pdf) study active model comparison. We use the direct precision-at-fixed-capacity specialization with bundled household reports and a common decision against two alternatives. No claim of priority.

Run in a fresh process after 53. HiGHS can retain a thread pool initialized by an earlier solver in the same process. During synthetic testing the first binary shortcut could overspend on unbalanced inputs. Fixed by projecting the allocation onto its feasible integer range before real scoring.

```sh
.venv/bin/python -m scripts.six_width
```

## 59 · Scoring (written after the run)

Frozen in `efc6b3a`. **V1–5 hold in this design exercise.** Across 14 dates the largest of the two remaining interval widths is shown in reported purchases per 100 slots. Smaller is better. These are unresolved widths, not gains. The number of checks is per date. Random columns average the within-draw maximum, then average dates.

| Checks | Random missing | Random dispute only | Largest summed weight | Minimize worst width | Dates with enough checks for exact coverage |
|---:|---:|---:|---:|---:|---:|
| 0 | 6.23 | 6.23 | 6.23 | 6.23 | 0/14 |
| 5 | 5.80 | 3.75 | 3.14 | 3.00 | 2/14 |
| 10 | 5.37 | 1.74 | 1.39 | 1.23 | 6/14 |
| 20 | 4.50 | .30 | .19 | .15 | 13/14 |

Before routine response, verifying every disputed household requires 40–110 checks per date (median 76.5), so none can be fully covered at 20. Once ordinary reports are available, 46–121 households are missing per date (median 60.5) and the relevant subset is 1–27 (median 11.5). In chronological order the exact verification counts are 12, 16, 7, 18, 11, 3, 1, 10, 14, 8, 13, 7, 27 and 13. At ten checks, even choosing uniformly among disputes captures 87.8% of the possible improvement over uniform missing checks. The computational audit passed throughout, including independent reconstruction of the actual selected sets. The run took 1.91 s with about 225 MB peak and the same pandas precision warning.

**Practical implication.** Make disagreement visible to the evaluation team, keep outcome verification blind to scores and direction, and attempt routine ascertainment on the whole roster first. An outcome absent because the respondent has left may be impossible to recover. These figures do not measure retrieval success, audit cost, random response, a change in yield or reduction of sampling uncertainty.

## The two top-five comparisons in the proposed founder pilot

Let C be the chosen five, B the ordinary model's five, E the exchanged-answer five. Only (C Δ B) ∪ (C Δ E) can affect the two incremental hit counts. This set is contained in C ∪ B ∪ E, so **at most 15 distinct account checks** settle both counts when retrieval succeeds. Disjoint lists attain the bound. An overlapping account appearing on all three lists costs nothing for these differences. This does not settle absolute list quality, forecasts across all twenty, team use, or comparisons against any additional arms.

[The offline planner](../scripts/belief_trace.py) checks a frozen roster and its digest, prioritizes shared disputes before balancing residual counts, and emits a shuffled two-column review queue. Its nested choice is optimal for the maximum remaining width at every fixed budget on the two binary contrasts. Automated synthetic tests checked every prefix against enumeration. An initial test fixture expected two disputed accounts, but the exchanged list added a third. Corrected the synthetic expectation before using the tool. On the original fictional five-startup demonstration, 15 checks across all five rosters would suffice before routine resolution and two afterward. Neither queue was sent to anyone. [Workflow and restrictions](../docs/automatic-pilot.md).
