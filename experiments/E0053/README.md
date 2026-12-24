# E0053 | Geometry first, HEPS second

See the [decision and handover](decision.md) and the [pre-scoring plan](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/b7533b1ad284f158beeb588313c8b06527edf082/experiments/E0053/protocol.md). Evidence is retrospective. All target outcomes and prior overlap examples were known before this test. Only completed rows enter each forecast.

## Provenance

- [Pinned main](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/tree/a18598aefb6060eb7065eed89c73da14a47659d2) has 57 canonical Main rows through 15 December. The 59-row projection main.csv and four supporting modules (fields, geometry, catalogue and features) are included from [E0052](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/tree/e43dc71a8fbba718254f3f956fa2f492e009771f/experiments/E0052). Working supplements [18 December](https://www.powerball.net/southafrica/results/2026-12-18) and [22 December](https://www.powerball.net/southafrica/results/2026-12-22) stay separate from canonical authority. Targets start after eight draws. No bonus field or other games.
- A uses all flags from E0052's one-partner rule. One unlit cell completes a shape with one recent anchor in the same historical row and a penultimate anchor elsewhere. The B list contains historical pairs with two open cells in separate rows supported by unique anchors from the two latest dates. Each pair is counted once. No filter for availability of a matched alternative. The upstream E0030 classification in the feature code is used only to reproduce the E0051 diagnostic comparator. It cannot change geometric eligibility.
- Fields follow [PR 18](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/pull/18), including its partner-only sign mixture and the .35 adaptive, .35 E0039, .30 RECENT5 blend. The [PR 16](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/pull/16) movement family uses three transition codes from the preceding sorted set. The past residual for each exact code is (count − expected)/(count + expected + 2), with expected counts from uniform enumerations. One plus their mean is normalized within the number of repeats from the preceding two draws. Count/exposure state starts with the transition between rows one and two. No HLR or VVD votes or independence assumptions.

## Exact identity score

A geometry-only baseline gives all legal lines with the same number of successful proposals the same mass. For a legal five-set w, S(w) is the exact list of geometric proposals it satisfies, k its size. For any full-law HEPS field F and uniform U, the projected distribution is

    Q(w) = U(w) × F(S(w) | k) / U(S(w) | k).

Every value of k is handled before the result. Summing Q over each k recovers U(k), so Q is normalized. Given S, Q retains U's distribution over legal lines. The same factor applies to any count-only baseline with uniform conditional allocation given k. Thus the log score tests only the allocation of probability to specific geometric winners. On a no-hit date S must be empty and this score is zero. This is not a comparison to all possible ways of scoring geometry. Pair outcomes do not have equal combinatorial multiplicity. The code enumerates all 2,118,760 five-sets, grouping them by successful candidates or by the union of endpoints of successful pairs. That endpoint set determines the successful edges exactly because all proposed edges induced by the endpoints must have hit. Tests check this property including triangles.

The projected law's total divergence from U over these fixed designs is 0.00269 nats for individuals and 0.00361 for pairs with the primary source. The source probabilities distinguish identities only very weakly. These model-implied divergences do not estimate the lottery's true predictive information. Scores over earlier and recent periods are separate and sum to the full replay. No hypothesis passed the declared screen. The nine fields share inputs.

## Ranking and reproducibility

The separate half-list question uses F's raw marginal probability for a candidate or exact joint inclusion probability for a pair. It allocates the same number of places for every comparison on a given date. With m proposals, j realized successes and s seats, a random ordering retains s j/m on average, zero for an empty list. priority_check.py convolves the per-date hypergeometric laws for independent random orderings of the realized lists. Overlapping pairs are fixed in this diagnostic. It does not simulate the lottery.

Use Python 3.12 with NumPy and g++ supporting C++17. Run `sh run.sh` in this directory. No network needed. The two runs reproduced all CSV files byte for byte and five tests passed. In separate checks, all geometric denominators and hit counts matched E0052 over 51 dates. The seven reused source score series matched to better than 1e−12 and the prior movement model on the 50 common targets to better than 2e−12.

- daily.csv contains all 918 date-by-pool-by-field comparisons. Fractional retention results reflect tie averages.
- summary.csv totals each view. KL is the sum of the exact divergences of the projected distributions from uniform. Dropping one increment holds all later states fixed.
- source.csv contains the unconditional log scores relative to uniform and retrospective fingerprints of the pre-reveal allocations. They are not independent timestamps.
- random_priority.csv contains the additional equal-seat randomization reference. No best-of-search significance claim.
