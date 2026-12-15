# Independent review of the split bounds

All examples are mathematical constructions. No outcome files were used. The identities in [theory note](field-theory.md) hold with the sampling and conditioning qualifications below. Neither certificate identifies the extra value of an unrecorded adviser.

## What the decision measures

Use the same population weights throughout. For two frozen, disjoint lists of n accounts, put D = R − K, θ = E[D|X], μ = ED. Assume both lists are fully scored under common conditions and action does not change outcomes. A randomized replacement probability a(X) earns E[aθ] above keep if its coin is conditionally independent of D. Maximizing pointwise and subtracting the better fixed gain gives V = Eθ₊ − μ₊ = (E|θ| − |μ|)/2. Thus V > 0 exactly when both strict signs have positive probability. Jensen bounds V by H = (E|D| − |μ|)/2. Against a frozen b(X) the optimum gain is E[θ₊ − bθ]. Apply the same maximization to (X,Z) and subtract Eθ₊ for incremental optimal advice value. It is zero iff, for almost every X, the refined conditional mean has one weak sign given X. Ties can change actions for free.

Even the entire outcome vector cannot identify unobserved Z's value. With X constant and four independent fair outcomes, independent private bits give zero value. Revealing the outcomes privately in advance gives H = (4 + 2)/16. Recorded laws, hence every independent split law, coincide.

## Two different uses of a moment

For replicates with common conditional mean θ and zero conditional covariance, m = E[AB] = Eθ². Hence m/n ≤ E|θ| ≤ √m. Combine with E|θ| ≥ |μ| and V ≤ H. Sharpness concerns only (μ,m) with μ² ≤ m ≤ n². For the upper endpoint take ±√m with mean μ. For the lower endpoint when m ≥ n|μ| take masses (m/n² ± μ/n)/2 at ±n and the balance at zero. Otherwise put mass μ²/m at m/μ and the balance at zero. If m = 0 use θ = 0. Fixing the observed law of D can restrict these constructions further. Zero covariance alone does not transfer to nonlinear actions. For X constant, A uniform on {−1,0,1}, B = 3A² − 2, means and covariance vanish but E[1{A>0}B] = 1/3. Conditional mean independence E[B|X,A] = θ suffices by iterated expectation.

Draw independent uniform size-s subsets per arm independently of outcomes, 0 < s < n. With support difference U and remainder W, put A = nU/s, B = nW/(n−s). Conditional on outcomes the means equal D. Hypergeometric variances add, giving
`T = E_S[AB] = D² − [R(n−R)+K(n−K)]/(n−1)`
by expanding U(D−U). This removes s only from T. For majority with fair ties, (g−1/2)W = (D sign U − |U|)/2. A singleton makes this zero pointwise.

Conditional **pairwise uncorrelatedness** of all account outcomes given X suffices for
`E[T|X] = θ² − n/(n−1) Σ_arm Σ_i (p_i − p̄_arm)²`.
Indeed cross-arm covariance vanishes and each arm with mean c and variance v contributes (nv − nc + c²)/(n−1) beyond θ². Substitute v = Σ p_i(1−p_i). Therefore V ≥ max(0, (ET/n − |μ|)/2). Positivity requires both E[T ± nD] > 0 **for this certificate**, which is sufficient only. Use valid one-sided tests for both signs with dependence across launches accounted for. Failure is inconclusive. ET may be negative. Even positive ET fails as a substitute in the upper bound. With n = 2 let X specify a deterministic winner equally often in either direction, winning by one with probability 3/4 and two otherwise, loser empty. Then ET = 1 but V = 5/8 > √(ET)/2.

## Monotone transfer

Condition on X, including any prior fixed before sampling for which the assumptions still hold. Assume conditional mutual independence of account outcomes. A weaker sufficient condition is conditional mean independence of the remainder from support outcomes given X and each partition S, together with the monotonicity of the partition expectation used below. Count replace hits and keep failures as successes. Let L be the sum of selected success probabilities and C the total across both arms. Then
`E[B|X,S] = n(C−L−(n−s))/(n−s)`.
For a common nondecreasing replacement probability g_X(U) in [0,1], h(S) = E[g_X(U)|X,S] increases weakly when any selected probability rises, by coupling Bernoulli draws with common uniforms.

In one arm designate a uniformly random selected index I. Given I = i, the rest is a uniform (s−1)-subset excluding i. Compare designation j with higher probability by transposing i and j in that subset and preserving the other arm. The selected set either stays unchanged or swaps i for j. Thus E[h|X,I] is ordered by p_I, including ties. Its covariance with p_I is nonnegative by averaging products of paired differences. Since E[p_I|X,S] equals the selected arm average, summing over arms gives Cov(h,L|X) ≥ 0. Factor the conditional payoff given S, then average to obtain
`E[g_X(U)B|X] ≤ E[g_X(U)|X] θ ≤ θ₊`.
Subtract μ₊ after averaging. This proves the lower bound n/(n−s) times the population per-launch gain above both fixed lists. The same argument covers coordinatewise monotone functions of the two signed counts. No symmetry of the risks is needed.

## Where it breaks

* **Weaker independence.** For n = 3, s = 2 draw six fair bits with odd parity on the first two in each arm and the other two free. Complementing keep bits preserves that parity. Any three bits are independent. X is constant, ET = θ = V = 0. Exactly one constrained bit is held out with probability 4/9. Then for 0,1,2,3 selected constrained successes the held bit is 1,0,1,0 and the mean action after averaging the free support bit is 0,1/4,3/4,1. Binomial weights (1,3,3,1)/8 give covariance 1/32. Otherwise held success means are constant given support. Thus E[gB] = 3(4/9)/32 = 1/24. A shared fair future shock making one arm perfect and the other empty also breaks the moment certificate, giving T = n² and E[gB] = n/2 despite V = 0.
* **Adaptive prior.** For n = 2, s = 1 fix both arms at (1,0). Reverse majority gives E[gB] = 1/2 while θ = 0. So does replacing iff the second replace index was sampled. This latter action is constant in U for each S. Monotonicity within each partition alone fails. A prior updated from support is covered if its final action is the same monotone count function across partitions. Selecting priors using held outcomes invalidates the argument. Conditioning on richer private risks or training history changes the target information set and requires rechecking the assumptions.
* **Comparator and timing.** With two same-date opposite singleton launches, n = 2, s = 1, action probabilities are 3/4 and 1/4, expected remainder gaps ±1/2. Total gain over best fixed is zero, over swapped actions 1/4. The script reports totals and uses the realized panel's better fixed list. Divide by launch count before rescaling. A realized panel does not establish either population bound statistically. Repartitioning cannot create independent launches. For exactly one purchase per account over two windows, the late difference equals minus the early difference, hence following the early winner loses half the expected absolute early difference versus a coin. A successful reversal can reflect depletion alone.

`scripts/field_proofcheck.py` independently enumerates synthetic outcomes and index partitions using rational arithmetic. The four small unit tests passed. The exhaustive run and its scoring are reserved for the lead after registration.

**Post-registration check, 15 December 2026.** The exhaustive synthetic run passed. See [scoring 36](../results/field_sprint.md). This verifies the stated finite cases.
