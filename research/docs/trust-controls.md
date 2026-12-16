# What can a shuffled trust control establish?

**Decision memo · 17 December 2026** · [Registered tests 66–68](../results/early_trust.md) · [Audit functions](../fprior/trust_audit.py)

A convincing demonstration of learned trust needs to show what early outcomes contributed. An adviser who stays near the model may be safer to follow simply because they rarely move it. Shuffling learned weights destroys that relationship along with any real expertise.

![The comparison changes sign between a random reassignment and the active mean in both periods](early-trust.svg)

## Two forecasters, no information

Suppose a fair coin determines the outcome. The model predicts .50 every time. Two advisers always give .70 and .75, with weights .80 and .20 respectively. All inputs are constants. The forecasts contain no information about the next flip. For a probability p the expected squared loss is .25 + (p − .50)².

| Assignment | Combined probabilities | Expected Brier |
|---|---|---:|
| Model only | .50 and .50 | .2500000 |
| Give each adviser the mean weight .50 | .60 and .625 | .2628125 |
| Original weights | .66 and .55 | .2640500 |
| Swapped weights | .54 and .70 | .2708000 |
| Uniform mixture of original and swapped assignments | Random | .2674250 |

The original pairing beats random reassignment by .003375 while hurting the model and losing to the common weight. No luck or noise in the estimates is needed for this result. The weights were fixed in advance.

For any fixed simultaneous roster, let x be each adviser's deviation from its baseline prediction and w the learned weight. Under uniform permutation each receiver has the same weight mean and variance. Expanding the square yields

    Expected shuffled loss = loss using mean weight + mean(x²) × variance(w).

This is a conditional identity for squared loss. It requires a uniform permutation including the original pairing. With strata, apply it separately within each stratum. Deterministic cyclic shifts, forced derangements and top-k selection require their own calculations. Averaging losses over permutations differs from scoring the mean prediction. Beating the mean still cannot by itself isolate extra information about the outcome.

## Use in a relational benchmark

1. **Define one prediction time and one exchange unit.** Record a baseline, the advice and the held-out target. If each founder supplies many forecasts and gets one learned weight, exchanging account rows breaks the unit of assignment. Exchange founders only within comparable panels and preserve their entire histories. With only one founder in a panel, mark this comparison unavailable.
2. **Keep history and labels separate.** Use the same early cards, same later batch and same automatic model. Freeze the donor model before the cutoff. Compare the adaptive update against the very same pipeline with an outcome-independent weight based on early disagreement. Log what feedback was already visible to each source. Keep the unique outcome count fixed when pooling.
3. **Separate decisions from errors.** For the founder study, prioritize verified gains over the historical donor model, operator order and founder alone on the actual fixed shortlist. Capture responses before invitations and log any abstentions. Carry unresolved outcomes through [paired verification bounds](../results/joint_verification.md). Never convert an unknown into a zero for convenient scoring.
4. **Test for information first.** If a founder consistently changes which previously unseen accounts make the list and those replacements perform better across independent firms, then test whether withholding feedback about the early outcomes changes that gain. If explicit labels add nothing over a simpler policy, keep the simpler policy as the benchmark.

The first comparison is whether the advice helps with new accounts at all. A successful weighting experiment in sports cannot settle that question. The [field protocol](identity-study.md) separates access to identity from structured information. No outreach has occurred.

## Reproduce the toy calculation

From research/ with the project Python environment, run the following.

```python
from fprior.trust_audit import audit_group, path_bound

rows = [audit_group(.5, [.7, .75], y, [.8, .2], [.5, .5]) for y in (0, 1)]
mean = {k: sum(r[k] for r in rows)/2 for k in rows[0]}
print(mean)
print(path_bound(mean["slope"], mean["path_cost"]))
```

The last call reports the best common step in hindsight from the supplied blind weights toward the personal weights. First average slope and squared movement with the analysis weights. Optimizing each game separately would expose the learner to that game's outcome. The bound applies only to the specified line segment. [Tests](../tests/test_trust_audit.py) cover the fair coin, direct enumeration and degenerate cases.
