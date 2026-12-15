# What can a split tell us about choosing an audience?

Theory only. All examples are synthetic. The unit is one launch with two disjoint, frozen lists of \(n\ge2\) accounts each. Both lists' binary outcomes are observed under the same conditions. The payoff is hits on the chosen list. This setup cannot identify the effect of contacting anyone.

## Hindsight, information and a deployable rule

Let \(R,K\) be hit totals, \(D=R-K\), and \(\mu=E D\) over the target population of launches. Let \(X\) denote information available before the decision and \(\theta=E[D\mid X]\). A rule chooses replace with probability \(a(X)\), using independent randomization. Its expected gain over keep is \(E[a(X)\theta]\). The best rule replaces when \(\theta>0\). Subtracting the better fixed action gives

\[
V_X=E[\theta_+]-\mu_+=\tfrac12(E|\theta|-|\mu|),\qquad
H=E[D_+]-\mu_+=\tfrac12(E|D|-|\mu|).
\]

Conditional Jensen gives \(0\le V_X\le H\). For a realized panel, replace expectations in \(H\) by panel averages to get the descriptive hindsight gap. A positive \(V_X\) requires conditional means of both signs. Even then a finite training sample may fail to reveal the rule. For a frozen automatic comparator \(b(X)\), the relevant ceiling is \(E[\theta_+-b(X)\theta]\). Adding advice \(Z\) to an optimal automatic rule has value \((E|E[D\mid X,Z]|-E|\theta|)/2\). More precise forecasts that never change the optimal action add zero decision value.

**What is unidentified?** With the full joint law of observed \(X,D\), \(V_X\) is identified. The value of unrecorded advance knowledge is not. Hold all recorded features constant. In world A each account independently flips a fair coin after the decision. A private advance vector \(Z\) of independent fair bits is irrelevant. In world B the same kind of private vector determines each outcome exactly. Every recorded outcome vector has probability \(2^{-2n}\) in both worlds, hence all randomized splits also have the same law. Yet \(V_{X,Z}=0\) in A and \(V_{X,Z}=H>0\) in B. For \(n=2\), among 16 equally likely vectors, 4 have \(D=1\) and 1 has \(D=2\), giving \(H=6/16\). Both worlds allow conditional independence given the private vector. No split reveals whether a practitioner sees it.

## Bounds with genuine replicates

Suppose two measurements \(A,B\) in full-list hit units have conditional means \(\theta\) given \(X\) and zero conditional covariance. Then \(m=E[AB]=E\theta^2\). Since \(\theta^2/n\le|\theta|\) and \(E|\theta|\le\sqrt m\),

\[
\max\{0,(m/n-|\mu|)/2\}\le V_X\le
\min\{H,(\sqrt m-|\mu|)/2\}.
\]

The moment bounds alone are sharp for bounded conditional means. For the upper bound mix \(\pm\sqrt m\) to attain mean \(\mu\). For the lower, if \(m\ge n|\mu|\), assign probabilities \((m/n^2\pm\mu/n)/2\) to \(\pm n\) and the rest to zero. Otherwise mix zero and \(m/\mu\) with probability \(\mu^2/m\) on the latter. The all-zero case is immediate.

A more direct lower bound, if \(E[B\mid X,A]=\theta\), is \(E[g(A)B]-\mu_+\le V_X\) for any fixed \(0\le g\le1\), by conditioning. This assesses transfer of a specified action. A same-window measurement cannot be used at launch. Neither bound establishes that a person knows the useful part of \(X\).

## Complementary samples without replacement

In the design of `scripts/field_split.py`, choose \(s\) accounts uniformly without replacement in each arm independently, \(0<s<n\). Let \(U\) be the support hit difference, \(W=D-U\) the remaining difference, and set \(A=nU/s,\ B=nW/(n-s)\). Denote averaging over partitions alone by \(E_S\). With outcomes fixed,

\[
E_S A=E_S B=D,\qquad
T=E_S[AB]=D^2-\frac{R(n-R)+K(n-K)}{n-1}.
\]

Indeed \(E_S U=sD/n\), and the hypergeometric variance of \(U\) is \(s(n-s)[R(n-R)+K(n-K)]/[n^2(n-1)]\). Substitute into \(E_S[U(D-U)]\). **Every support size gives the same integrated cross moment.** Changing size can change the action's performance. With ties randomized, its advantage over a coin in remaining-list hits is exactly \((D E_S[\operatorname{sgn} U]-E_S|U|)/2\). A singleton contributes zero because either support ties or the remainder contains no hits.

Now assume conditional on \(X\) that account outcomes are independent Bernoulli with possibly different risks \(p_{ji}\) in arm \(j\). Write \(\bar p_j\) for each arm mean. Then

\[
E[T\mid X]=\theta^2-\frac n{n-1}\sum_{j,i}(p_{ji}-\bar p_j)^2.
\]

To verify, an arm total \(C\) has variance \(v=\sum_i p_i(1-p_i)\) and mean \(c=\sum_i p_i\). Its contribution beyond the squared mean contrast is \(v-E[C(n-C)]/(n-1)=(nv-nc+c^2)/(n-1)\), giving the result. Equal risks within each arm recover the replicate moment. With heterogeneous risks, substituting \(E T\) for \(m\) preserves only the lower bound. For example, one certain replace hit and all other risks zero give \(T=0\) even though \(\theta^2=1\).

**A falsifiable implication.** Under these assumptions, zero conditional choice value implies \(E T\le n|\mu|\). A sufficient population certificate for positive value is that both \(E[T-nD]\) and \(E[T+nD]\) exceed zero. For inference require positive lower confidence limits for both, accounting for dependence across launches at the independent sampling unit. Repeated partitions provide no extra launches. Failure to clear this threshold is inconclusive. If independence holds only after conditioning on private risks, this certificate concerns those richer inputs. It cannot be attributed to the displayed card.

There is also a direct guarantee for the majority rule \(g(u)=1\{u>0\}+\tfrac12 1\{u=0\}\) under the same independent-risk model, even with unequal risks. Conditional on \(X\) and the partition, support and remainder are independent. Let \(L\) be the sum of selected replace risks and selected keep **failure** probabilities. Then \(E[B\mid X,S]\) is an affine decreasing function of \(L\), while \(E[g(U)\mid X,S]\) is increasing in each selected probability. Their covariance over partitions is nonpositive. To see this, pick a uniform member of the selected set in one arm. Conditional on its value, the other \(s-1\) members are uniform among the rest. Comparing a higher and lower designated member, couple the remaining draws by swapping their identities. The higher designation either leaves the set identical or increases one probability. Thus the expected action is increasing in the designated probability, giving nonnegative covariance with that probability and, by averaging, with the arm sum. Add both arms. Consequently \(E[g(U)B\mid X]\le E[g(U)\mid X]\theta\le\theta_+\). Taking expectations yields
\[
\frac{n}{n-s}\left(E[g(U)W]-(E W)_+\right)\le V_X.
\]
The left side uses the population counterpart of gain_vs_best per launch, rescaled to full lists. A comparison with shuffled actions alone does not imply this quantity is positive. This proof uses a monotone count rule and uniform sampling, with no such guarantee for arbitrary fitted selectors.

## Two failures of replication

* **Disjoint accounts, shared future shock.** A fair coin drawn after launch makes every replace account succeed and every keep account fail, or vice versa. Constant advance information gives \(V_X=0\). Every nonempty support predicts the remainder perfectly, earning \((n-s)/2\) extra hits over either fixed action. The shock creates conditional dependence across accounts.
* **Disjoint windows, first purchases.** Each account independently buys exactly once, equally likely early or late. Both arms have identical risks. The later gap is exactly the negative of the early gap. Following the early winner loses \(E|D_{\rm early}|/2\) against a coin on the late window. Reversing the decision wins that amount mechanically. Even a successful reversal here measures depletion. A temporal study must specify the decision date, the remaining eligible accounts and the risk-set comparator.

A split can diagnose how observed hits travel between groups. To establish incremental practitioner value, record advance decisions and compare their realized payoff against a frozen automatic rule on fresh launches.
