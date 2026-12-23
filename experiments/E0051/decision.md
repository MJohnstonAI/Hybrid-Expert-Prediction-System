# E0051 | Friday strategy and HEPS agent handover

23 December 2026 SAST • Main • **INSUFFICIENT_EVIDENCE** • experimental

Keep the 7 adaptive, 7 E0039 and 6 RECENT5 paper benchmark for comparison. No challenger passed the predictive screen. The allocation is an existing reference without demonstrated superiority. Do not promote any method, switch tie seeds after inspecting results, publish picks or change the ledger. The next decision concerns a prospective test of the co-occurrence feature alone. This handover does not start that test.

## What mattered on the 15 most recent draws

After eight warmup observations, the 51-date replay includes the 36 targets through October and every Tuesday and Friday from 3 November to 22 December. The 15 recent dates were previously seen. Both board policies use identical baskets. The table shows numbers retained, then the most Main matches on any one of 20 boards. The final column is the best Main score on a board with the correct PB under the existing policy.

| Date | Adaptive | E0039 | RECENT5 | Existing | Alternative | Existing with PB |
|---|---:|---:|---:|---:|---:|---:|
| 11-03 | 1 | 1 | 1 | 1 | 1 | 1 |
| 11-06 | 2 | 2 | 0 | 2 | 2 | 1 |
| 11-10 | 2 | 1 | 2 | 2 | 2 | 0 |
| 11-13 | 1 | 2 | 0 | 2 | 2 | 1 |
| 11-17 | 3 | 2 | 1 | 2 | 2 | 0 |
| 11-20 | 2 | 1 | 0 | 1 | 1 | 0 |
| 11-24 | 0 | 0 | 5 | 3 | 3 | 0 |
| 11-27 | 1 | 1 | 1 | 1 | 1 | 1 |
| 12-01 | 0 | 0 | 1 | 1 | 1 | 0 |
| 12-04 | 1 | 1 | 4 | 2 | 3 | 1 |
| 12-08 | 1 | 1 | 2 | 1 | 1 | 0 |
| 12-11 | 1 | 1 | 2 | 1 | 1 | 1 |
| 12-15 | 0 | 1 | 0 | 1 | 1 | 0 |
| 12-18 | 3 | 3 | 2 | 2 | 2 | 1 |
| 12-22 | 1 | 1 | 2 | 1 | 1 | 1 |

RECENT5 retained 23/75 winner identities, adaptive 19/75 and E0039 18/75. A random K13 has expectation 19.5. The corresponding averages over random cutoff ties were 21.44, 17.42 and 18.91. The three baskets together had 39/75, including 38 actually used on a board. Only 2/15 dates offered at least four in any single basket. On the other 13 even perfect assembly restricted to those baskets could not succeed.

* **24 November.** All five reached RECENT5, three above cutoff plus two drawn from a tie of thirteen competing for seven places. Under random tie assignment the chance both tied winners got in was 26.92%. With actual baskets fixed, 25/128 alternative equal-score orderings delivered four-plus, including one exact five. The same 128 orderings delivered zero four-plus on every other recent date. This is one sensitive historical outcome. No seed earns predictive credit.
* **4 December.** Four winners were among 15 labels tied for eight remaining seats. The chance of keeping all four under uniform tie resolution was C(8,4)/C(15,4) = 5.13%. The actual ordering retained them. Of 1,287 available RECENT5 lines, nine would hit four. There were 881 lines strictly ahead of even the best of those nine. All six boards selected at least two of the five higher-ranked labels. None of those five won, making four impossible. The same five-above and eight-of-fifteen cutoff structure occurs in the 59-draw field for 25 December. It says nothing about which numbers will win.

## Can interaction improve acquisition?

Cumulative joint log scores relative to uniform in nats. Higher is better. The comparison field B weights normalized probability laws by .35/.35/.30. These are declared research weights. The paper boards themselves imply no such forecast.

| Full probability field | First 36 | Recent 15 | All 51 |
|---|---:|---:|---:|
| Uniform | 0 | 0 | 0 |
| Frequency | −1.773 | +0.771 | −1.002 |
| RECENT5 | −0.220 | +0.203 | −0.017 |
| E0030 | −0.052 | +0.022 | −0.030 |
| E0039 | +0.764 | −0.374 | +0.390 |
| E0042 adaptive | +1.032 | −0.418 | +0.614 |
| Reference B | +0.697 | −0.109 | +0.588 |
| B with geometry only | −0.160 | −0.105 | −0.265 |
| B with co-occurrence only | +0.183 | +0.548 | +0.731 |
| B with weekday only | −0.937 | −1.199 | −2.136 |
| B with three additive features | −0.843 | +0.029 | −0.814 |
| B with interactions | −1.284 | −0.589 | −1.873 |

The interaction mixture trailed B by 2.461 nats and the additive mixture by 1.059 nats overall. It lost to B on 9/15 recent dates. Removing any one recent score still left a deficit of 0.152 to 0.858 nats, keeping subsequent predictions fixed. The gate required at least +2.996 nats against each of B, additive and uniform. Stop here for the interaction model. No acquisition or portfolio authority.

Geometry alone flagged 34 winners among 312 recent label-date flags (10.90%) and 57/611 overall (9.33%). These flags are dependent observations. Incremental recent log gain over B was only +0.0035, with an overall loss of 0.854. Avoid geometric pruning.

The co-occurrence diagnostic asks whether a candidate previously appeared with a different number from the latest draw, excluding the latest row when counting historical links. It flags 653/750 recent label opportunities, including 72/75 winners. This is a broad feature. Its conditional model beat B on 12/15 recent dates. Its +0.656 nats recent gain follows −0.514 earlier. Overall +0.143 nats is a likelihood ratio of only 1.15. The sign of the total can reverse if one score is omitted. Single-feature and interaction-family results are exploratory and share observations. No multiple-search significance is claimed. Do not retrospectively narrow the window or infer a board success rate.

## Can assembly protect against a wrong ranking?

The alternative is engineering research developed after seeing the two examples. It uses the original K13 rankings only. It covers more different ways the highest-ranked labels can miss. The non-RECENT5 boards stay fixed. All portfolios retain 20 boards, the original separate PB schedule and maximum Main overlap two.

If there are h labels above cutoff, a four-subset with j above has C(h,j) C(13−h,4−j) possible identities. A board with a above contributes a four-subsets with a−1 above and 5−a with a above. Overlap control prevents duplication. The alternative maximizes the minimum covered fraction across these nonempty classes. This protects coverage under uniformity within each class. It cannot guarantee coverage for a particular four-subset. When exactly four winners are inside K13 and the fifth is outside, the six boards always cover 30/715 four-subsets in aggregate.

For 4 December the original core counts were 2,2,2,2,2,5. The alternative used 0,1,2,2,2,4. For the possible classes j=0 to 4, coverage changed from (0,10,15,0,5) to (6,10,9,4,1) over denominators (70,280,280,80,5). The weakest fraction increased from zero to 9/280. Coverage of four high-ranked numbers fell from 5/5 to 1/5. The isolated maximin illustration in scenario.csv and the cross-arm constrained solution in assembly.csv can have different tied optima.

* Over all 51 dates the weakest fraction averaged 0.16% before and 2.86% after. The number of dates with a completely uncovered class fell from 42 to 7. The alternative changed 174 Main board memberships. It reduced the average model-assigned four-plus probability under B from 0.24556% to 0.24433%. These are model probabilities, not empirical success rates.
* The existing policy achieved at least three on 6/51 and 1/15. The alternative achieved 7/51 and 2/15. Only 4 December improved, from two to three. On the 49 dates excluding the two motivation examples there were zero changes to the best Main match. Both delivered 0/51 four-plus, 0/51 exact five, 0/51 four-plus with PB and 0/51 exact five with PB. No case for switching.
* Any one eligible board covers 226 outcomes. The disjoint neighborhoods give 4,520/2,118,760 = 0.2133% for four-plus and 20/2,118,760 for five under uniform independent draws. Zero four-plus on 51 dates has probability about 89.7% for one fixed predictable policy. The policies share history and boards. They are not 102 independent dates.

## Handover

Record the strongest engineering lesson. Check the coverage of scenarios where top-ranked numbers miss, even when headline K13 retention looks excellent. The robust design remains a diagnostic with a measurable cost. If further research is commissioned, freeze one co-occurrence probability update and its comparator before new results. Require full-set evidence, net K13 retention after displaced winners and matched 20-board outcomes in that order. Do not use it for Friday's picks based on the recent subset. No historical prediction was issued, no slate generated for 25 December and no production authority requested.
