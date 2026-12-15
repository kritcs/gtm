# A good forecast can answer the wrong question

**Research decision · 16 December 2026 KST** · [Two-page brief](field-brief.pdf) · [Beliefs experiments 40–47](../results/belief_sprint.md) · [Retail and MovieLens experiments 31–39](../results/field_sprint.md)

**My bet for the paper is to test what the expert actually knows before learning how heavily to weight their answer.** A person can know what they will like while offering little help to a specific model trying to predict which relationship will appear. The closest evidence comes from one archive of people assessing themselves. We still need a founder forecasting other people's actions.

## One answer, two targets

[GroupLens](https://grouplens.org/datasets/movielens/ml_belief_2024/) asked people how they expected to rate unseen movies and how sure they were. At each month start we took eligible responses from the prior month, excluded previously rated pairs and waited 28 days for a recorded rating. Four monthly cohorts supplied the first training examples. The next nine supplied 16,301 candidate pairs from 2,239 respondents. Every model fit used only completed earlier cohorts. Independent implementations agreed on all 23,373 keys and binary events across training and evaluation.

| Question | Evidence | Decision |
|---|---|---|
| If a rating appears, can the person predict its stars? | Among 74 later records from 58 people, direct expectations had mean squared error .936 versus 1.397 for the platform. Adding the answers to a rolling regression reduced error from 1.078 to .819. | **Positive on selected outcomes.** Among 29 rated targets with a matched alternative, using another expected rating from the same person raised error from 1.216 to 1.759. |
| Can the model choose which movie will receive a rating? | With one choice per eligible person-month, adding the answers changed 447 of 1,971 choices. It gained three hits and displaced three. Both policies captured 15. Mean log loss moved from .026536 to .026575. | **Failed the registered gate.** Only six choices had different hit outcomes. Resampling whole users or months allowed both gains and losses. The tie cannot establish equivalence. |
| Could a perfect controller choose between the models? | It could capture 18 of 53 possible hits. A same-width prefix of the original graph ranking already covered 19. | **Check candidate coverage before learning trust.** Even perfect switching between the two first choices could recover only three of 38 misses. |
| Could expanding the shortlist help? | Four sources gave a promising hindsight result at a width chosen after inspection. On a total budget of four, using the forecast for the last slot scored 31 hits. The graph choice gave 30 and platform score gave 32. | **Stop this policy.** Two additions and one displacement against the graph choice. The ranking was sensitive to how ties were resolved. |

The main graph model also knew platform scores, source, earlier recommendation exposure, profile and film activity, graph-neighbor information and earlier forecast summaries. The difference between the two models was access to the current answer. Correct answers did worse in log loss than swaps between comparable movies for the same person. Swaps between people for the same film looked favorable, with just four pairs having different outcomes. The archive cannot establish whether an earlier response influenced later behavior or reporting.

**Where the contribution might lie.** [Aridor et al.](https://doi.org/10.1145/3640457.3688158) established the collection and a relationship between expectations and subsequent behavior. [Chen, Zheng and Zhu](https://arxiv.org/pdf/2611.06696) already show self-forecast skill, use incidence modeling in their analysis of selective rating and identify the clock issue. Our positive star result is a limited replication. The promising research question is when the same elicitation improves a forward **decision about a new edge**, at fixed capacity and after displacement. Priority for that narrower contribution remains unverified. [Related work and caveats](belief-prior.md).

**Limits.** Only 74 of the 16,301 pairs have observed star values. The absent ratings are zero for the record-appearance endpoint and remain unknown for preference. Those targets use different samples and losses. Prompt timestamps are shared across batches and platform score availability is uncertain. Correcting a five- to six-hour clock offset reduced median disagreement on 5,127 duplicated events to 42 seconds. It cannot prove exact answer times. The archive comparison concerns recorded behavior among respondents. It does not identify the value of asking, viewing, a sale or founder expertise.

## What changes for a relational benchmark

1. **Make the target explicit.** Collect the probability of an action by a fixed deadline separately from conditional value. Report target denominators and missingness for both. Train, validate and compare at the actual decision time.
2. **Audit coverage at the same capacity.** If model A picks one item and model B another, the only additional hits a perfect switch could recover are cases where B hits and A misses. Compare their union against the same number of unique candidates from A. Price each question against deployment, including passes, timeouts and displaced hits.
3. **Separate a targeted signal from improved decisions.** On MovieLens 1M the twenty-label split gained 6.79 expected ratings over a different movie's answer but lost 46.23 to the better fixed list. On retail, 81–88% of the absolute audience difference came from launches with exactly one purchase among the forty candidates. If a random probe captures it, no purchase remains to win. Otherwise the probe ties. A fair-tie majority therefore earns zero over a coin on these launches. A person with independent information could still help.
4. **Check who supplies the signal.** On MovieLens 1M two lists of forty shared 21.26 people on average at a common origin. A favorable fair-tie sensitivity of +14 became −10 on removing one person's recorded hits. Report repeated people, coverage of nonzero differences, fallback behavior and deletion sensitivity. Thousands of rows can depend on very few outcomes.

The [mathematical note](field-theory.md) gives a lower bound on conditional decision value under explicit independence, random sampling and monotonicity assumptions. Shared shocks break the interpretation. [Independent review](field-proof-review.md) and [prior art](field-prior.md) explain why this is a diagnostic. No observed panel verifies all the assumptions. Neither successful nor failed splits recover the value of a signal nobody recorded.

## What to do next

**Prioritize a small, prospective measurement study.** The [offline founder protocol](belief-pilot.md) separates first trial within 30 days from team use conditional on starting. Test whether the starter forecast improves a fixed top five over the same automatic policy and matched wrong-account answers. Keep invitations unchanged. A five-startup rehearsal checks data quality, cost and disagreement frequency. It cannot establish a population effect. Size a larger study from independent companies and informative differences before scaling recruitment. In a [hypothetical planning case](belief-pilot.md#before-choosing-a-sample-size) where 20% of companies see different hit counts and founders win 70% of those, 50 companies give only 23.4% power before costs.

**What would change my mind.** If dated, complete records show enough recoverable events and account-specific forecasts beat the strongest credible automatic policy, exchange control and cost hurdle across independent companies, the trust-learning problem becomes worth pursuing. If the conditional-use answer alone helps, the next product question is post-trial prioritization. If neither helps, retire that elicitation. A broad claim about the limits of relational models still needs stronger models and additional time-clean domains.

| Reusable deliverable | What it checks |
|---|---|
| [Paired-list report](../scripts/field_report.py) | Exact expected score after ten observations per side, temporal score, fixed actions, tie policies and exchanged decisions. Accepts aggregate CSV. |
| [Feasibility bounds](field-feasibility.md) | Whether any answer could cover its cost given uncertain follow-up and a real deployment comparator. |
| [Founder pilot](belief-pilot.md) | Local freeze, independent receipt, two endpoint scores, wrong-account exchange, and exact missing-outcome bounds. Synthetic rehearsal only. |

All work here used local CPU. The registered ledgers preserve failed hypotheses, input stops and amendments. No paid run, reserved benchmark, external model submission, new participants or commercial deployment was involved.
