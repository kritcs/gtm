# How much of a forecast gain comes from moving names?

A method can reduce prediction error simply by changing confidence. The [court study](../results/third_party.md) checked one such transformation. Here is a stronger control for a fixed roster, given automatic scores B and the combined scores C, both frozen without seeing outcomes.

1. Keep the combined method's entire set of scores, including duplicates.
2. Assign the largest score to the first name on B's list, the second largest to the next name, and so on. Randomize uniformly inside each tie in B. Call this assignment Q.
3. Compare B to Q to measure the effect of changing the score distribution at fixed priority. Compare Q to C to measure the effect of moving the scores between names. For a fixed-capacity decision always use B's original priority as the reference. In particular, newly created Q ties do not change B's order.

Q uses the combined scores. It is a diagnostic and cannot be offered as a free baseline. Distribution change may itself contain useful expert information. The decomposition depends on using C's distribution as the common scale. It does not identify a causal mechanism. Also compare with a purely automatic control.

## Exact connection to decisions

For n items with shared binary outcomes y, define improvement as the Brier loss of the reference minus that of the new method. Expected loss under randomized tie breaking averages the squared losses of each possible assignment. Squaring the average assigned score would give an unfair advantage to tied groups.

Because Q and C are permutations of one another, their squared-score sums cancel. The assignment component is

    loss(Q) − loss(C) = (2/n) Σ_i y_i (C_i − E[Q_i]).

Sort C into descending values c₁ through cₙ. Write H_A(k) for the expected number of positives in the first k positions of ranking A. A rank's value equals the smallest score plus all score differences below that rank. Substitute this expansion on both sides, then cancel the smallest score because the total number of positives is common. The result is

    (2/n) Σ_{k=1}^{n−1} (c_k − c_{k+1}) [H_C(k) − H_B(k)].

A strictly increasing transformation of B has zero assignment gain. A list can improve at the intended capacity and still lose on this aggregate. Equally, large gains elsewhere cannot establish value at the operating capacity. Report a prespecified capacity separately.

For example, two accounts have outcomes 1 and 0. B assigns both .50. C assigns .90 and .10 in that order. Q loses .41 in expectation and C loses .01, so assignment gains .40. B loses .25, making the change in distribution cost .16 and leaving a net .24. The only interior capacity has a half-hit gain, weighted by the .80 score gap.

## What to check

For a missing binary outcome the coefficient on that outcome is fixed. Minimize and maximize each term over zero and one to obtain exact paired limits. This does not require random missingness. Compute the total and each component separately. Summing the worst endpoint of every budget would allow the same record to have contradictory outcomes. Limits describe the stated finite roster only.

[Direct calculation](../scripts/panel_rank.py) · [Independent reconstruction by rank and capacity](../scripts/panel_audit.py) · [Hand-built tests](../tests/test_panel_rank.py).

Prior work already separates calibration from discrimination and studies performance at different thresholds. See [Dimitriadis et al.](https://arxiv.org/abs/2301.10803) and the broader treatment of [monotone rearrangement](https://arxiv.org/abs/0806.4730). Here capacity is the number selected, in contrast to a fixed probability threshold. No priority claim for rearrangement or summation by parts.
