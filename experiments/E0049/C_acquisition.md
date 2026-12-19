# From predictive information to four-plus success

**The gap is between locating the right outcomes and merely assigning them more mass.** Doubling the best-dispersed 20-board four-plus probability costs as little as .001192 bits per draw if the affected event is already known. That particular alternative supplies just .06915 bits across 58 rows, far below even the necessary 2.7504 bits for a 5%-size, 80%-power test. A small theoretical price does not imply a learnable opportunity.

## Exact bound

Given the past, choose event A without seeing the next set. Let U(A)=q and P(A)=p. Factoring each probability into event mass and within-cell conditional probability gives, in bits,

    D(P||U) = d(p||q) + p D(P_A||U_A) + (1−p) D(P_out||U_out)
    d(p||q) = p log₂(p/q) + (1−p) log₂[(1−p)/(1−q)].

The last terms are nonnegative. Equality holds for a density ratio p/q on A and (1−p)/(1−q) outside it, apart from zero-mass cells. This constructs an attaining law for any known event with 0<q<1. An unknown source with that KL need not align with the event. The construction may lie outside a restricted model family.

A predictable adaptive basket satisfies the same identity conditional on the past, including any independent random seed. Average over histories and dates. Joint convexity gives mean KL ≥ mean d(pₜ||qₜ) ≥ d(mean pₜ||mean qₜ). For an outcome-chosen basket or oracle basket this reasoning fails. If q varies, using the true orbit or event masses is tighter.

For K, the null count law is uⱼ = C(K,j) C(50−K,5−j) / N. Four-plus is u₄+u₅ and five is u₅. Simultaneous specified probabilities p₄₊, p₅ cost the three-cell KL of (1−p₄₊, p₄₊−p₅, p₅) relative to its null, attainable for feasible targets by conditional uniformity. Do not sum two binary bounds. For lower bounds on both rates minimize this convex objective over the feasible inequalities. For K13, doubling four-plus and multiplying five by five costs .008907 bits, while doubling both leaves the same .007423 price as four-plus alone. For an intersection of several actions use atoms of their event partition. The unique interior minimum with linear expectations is an exponential tilt of U by the action indicators. Empty atoms impose constraints.

For a specified elevated mean H, the minimum is at vⱼ ∝ uⱼ exp(βj). Subtract D(P||v) from D(P||U) to get (β E H − log Z)/ln 2, then solve β for the desired expectation. Maximizing expected count is not equivalent to maximizing either tail. For constrained fields these are lower bounds only.

| Action | Uniform ≥4 % | Uniform 5 % | Bits to double ≥4 | Bits to double 5 |
|---|---:|---:|---:|---:|
| K7 | .072023 | .000991 | .000402 | .00000552 |
| K10 | .408352 | .011894 | .002288 | .0000663 |
| K13 | 1.309351 | .060743 | .007423 | .000339 |
| K14 | 1.795295 | .094489 | .010243 | .000527 |
| K20 | 7.591893 | .731749 | .046938 | .004117 |
| 20 dispersed boards | .213332 | .000944 | .001192 | .00000526 |

**Exposure matters.** A K20 basket represents 15,504 internal sets. It is not a 20-board slate. One five-set covers 226 four-plus outcomes, including itself. Two such neighborhoods can only overlap if the boards share at least three labels. The verified December freeze shows twenty distinct sets with maximum overlap two, so 4,520/N is attainable. The exact-five union has size equal to the number of distinct five-sets. With repeated five-sets, extra PB choices do not increase it. With overlap, enumerate the union and substitute q. No new portfolio was built. Containment says nothing about which internal boards get selected. Four-plus can also occur with one winner outside the basket. For a basket and a slate, exact five by an internal board implies containment. Account for that nesting rather than multiplying marginal probabilities.

Moving four-plus to **1%** for the best-dispersed slate requires at least .010984 bits per draw. Moving exact five to **1%** requires .086149. These costs differ by nearly eightfold. Doubling a very small event can still be operationally negligible. At IID the probability of at least one four-plus hit in 58 maximally dispersed attempts is about 11.65%. Failure on 58 dates would be unsurprising. Exact fixed-horizon first sample sizes for doubling are 648 dates for K13 four-plus, 14,918 for K13 complete containment, 4,247 for the 20-board four-plus event and 960,067 for 20-board exact five. For 1% four-plus instead of .2133%, 551 dates suffice under the constant-rate alternative. All are design examples, not time forecasts. The log20 column of information.csv is a drift calculation under the minimum-divergence oracle, never an e-process crossing guarantee.

## Controlled recovery

All results are simulations or integrated hypothetical laws. None estimates the true Main bias. See protocol.md and the exact CSVs. Pseudorandom assignments use 6,000 independent 58-row histories and 64 independent holdout draws per history in each cell. The fixed index is known in one arm. In the other, the learner knows the bias strength but must infer which label is affected. The unknown-location likelihood is proportional to [9p/(1−p)] raised to each count. Average predictions over all 50 locations. For uniform truth, use .15 in this learner as a deliberate stress test. The specified label learner estimates p under Beta(5,45).

| True inclusion | Oracle bits | Specified label, estimated p | Unknown label, known p | Specified / unknown K13 mean |
|---|---:|---:|---:|---:|
| .10 | 0 | −.003593 ± .000180 | −.000943 ± .000084 | 1.300 / 1.300 |
| .12 | .003033 | −.001849 ± .000213 | .000013 ± .000012 | 1.309 / 1.304 |
| .15 | .017652 | .010064 ± .000319 | .001308 ± .000105 | 1.332 / 1.322 |
| .23 | .103075 | .080002 ± .000667 | .064446 ± .000992 | 1.398 / 1.395 |

Values after ± are Monte Carlo standard errors of average next-set gain, clustered by simulated history. The .12 alternatives did not meet the positive recovery criterion. At .15 the unknown-location learner recovered roughly 7.4% of oracle information. At .23, deliberately large, both learned useful information. Under the null, terminal LR≥20 occurred in 1/6,000 and 0/6,000. At .15 these counts were 139 and 0. At .23 they were 3,349 and 2,762. Learning a modest positive average and reliably detecting it in one sequence are different tasks.

**Shared effects.** The overlap of a future line with a known group has a hypergeometric law tilted by exp(βH). Simulating specific label assignments adds nothing to estimation of β. The entire sufficient statistic distribution over 57 transitions was convolved and a fixed ridge MAP fit integrated against it. For the previous five-set, β=.10 supplies .003115 oracle bits and the estimate loses .005315 bits. At β=.50 it retains .079508 of .091809 bits and test power is .8024. The null rejection rate is .0354. For a known K13 group, β=.35 gives .084851 oracle bits, .073494 estimated bits and .8012 power. Null rejection is .0418. These effects sharply alter group counts while preserving complete exchangeability inside each group. No inference about a new individual identity follows.
