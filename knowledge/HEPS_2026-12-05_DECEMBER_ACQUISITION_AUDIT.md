# What the first two December draws tell HEPS

**Evidence classification** `INSUFFICIENT_EVIDENCE`. **Architecture status** E0039 remains in shadow with zero production weight.

The Main incumbent's best 13 candidates carry only 1.308 expected winning numbers per draw under its own field, averaged over 49 draws. A random 13 carry 1.300. Both December draws scored better than uniform for the incumbent, but its full-window exact-line score still trails uniform. The highest-value change to the research scorecard is to show how much separation the field predicts alongside each observed hit count.

## Audit design

Research intent recorded before scoring on 5 December 2026, after the results were public. Test whether E0039 retained more winners at fixed K13 and assigned greater probability to the winning line than its incumbent. Score each existing, timely freeze using its original fields, canonical target ID and exact source-prefix hash. Keep both games separate. Record any missing target inside the original 52. Use all four frozen controls and the exact random K13 expectation of 1.30 winners per draw. Report raw observations only at this interim look. E0039's advancement screen belongs to its terminal review.

For Main, use the unchanged E0030 legal-line mixture from the sixth draw onward to measure how much the field itself expects its best 13 coordinates to retain. Sum the top 13 inclusion probabilities, compare with 1.30, and score the actual full line versus uniform, cumulative frequency and recent-five. Report both December targets and all 49 eligible targets through 4 December. In a separate bonus-ball comparison, carry forward E0025's previously selected unconditional Dirichlet model (two prior counts per ball), scoring from its 4 September shadow start against uniform. Report log loss and Brier. The formula replays confer no historical slate credit. No parameter search, pooled game scores or new authority requested. Failure to improve proper score leaves the predictive claim unsupported.

## Results and provenance

| Draw | Main five | PB | XTRA five | XTRA PB |
| --- | --- | ---: | --- | ---: |
| 1 December | 12, 13, 19, 31, 43 | 6 | 1, 20, 36, 43, 50 | 7 |
| 4 December | 4, 15, 21, 39, 46 | 16 | 7, 17, 29, 30, 40 | 10 |

The Main and XTRA ledgers each contain 54 draws from 2 June through 4 December. Both December rows in each agree with the published results. XTRA retains its official-verification-pending flags. The machine and method are unknown for both dates in both games. [1 December results](https://www.powerball.net/southafrica/results/2026-12-01) · [4 December results](https://www.powerball.net/southafrica/results/2026-12-04)

## The December 1 forecast was published before the draw

GitHub's branch activity records creation of the E0039 branch at commit `0174eab0efe0a314e577ca3fbcedaf3d46ce68c1` on 29 November at 14:39:59 UTC (16:39:59 SAST). The committed forecast targets Main ID 53 and XTRA ID 1777. Both forecast hashes and both 52-row canonical source-prefix hashes matched. Each entry below is winning numbers retained out of five, then exact-line log loss in nats. Lower loss is better. The uniform control uses a fixed seeded K13 for the hit count and the exact uniform distribution for the score. [GitHub activity](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/activity?ref=codex%2Fe0039-k13-acquisition) · [Committed forecast](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/0174eab0efe0a314e577ca3fbcedaf3d46ce68c1/experiments/E0039/freezes/2026-12-01.json)

| Frozen field | Main hits | Main loss | XTRA hits | XTRA loss |
| --- | ---: | ---: | ---: | ---: |
| Uniform | 2 | 14.566342 | 2 | 14.566342 |
| Cumulative frequency | 2 | 14.260794 | 0 | 14.856874 |
| Previous five draws | 1 | 14.618842 | 2 | 14.531830 |
| Incumbent | 2 | 14.564423 | 1 | 14.566952 |
| E0039 challenger | 0 | 14.650126 | 2 | 14.580423 |

Both challengers replaced **all 13** incumbent candidates on this draw. The Main discount displaced 31 and 43 and rescued none. The XTRA eight-draw absence premium rescued 36 and 50 and displaced 20. XTRA illustrates the risk of judging a probability model by its cut to 13 numbers alone. It gained a retained winner while assigning the actual five-number line less probability than the incumbent or uniform.

The registered branch contains no 4 December freeze. The original scorer returned `missing_forecast` for target 2 in each game. Record one scored and one missed among the first two scheduled targets per game. Under the existing rule requiring 52 complete pairs, the combined advancement screen cannot pass unless an independently timestamped, eligible pre-draw artifact is recovered. Keep the original horizon and remaining raw scores. [E0039 handoff and timing rules](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/0174eab0efe0a314e577ca3fbcedaf3d46ce68c1/experiments/E0039/HANDOFF.md)

## How much can K13 selection gain from the incumbent field?

For a 13-number set, its expected number of winners is the sum of its 13 anywhere-inclusion probabilities. This follows from linearity of expectation and requires no independence assumption across numbers. Choosing the 13 largest values maximizes expected hits **for this field and objective**. The bound does not apply to the probability of capturing four or five together, or to a genuinely more informative field.

| Main evaluation | Prior draws | Model-expected hits for best K13 | Actual incumbent hits | Incumbent minus uniform log loss |
| --- | ---: | ---: | ---: | ---: |
| 1 December | 52 | 1.307592 | 2/5 | −0.001918 |
| 4 December, formula replay | 53 | 1.308653 | 3/5 | −0.014164 |
| All 49 targets, 19 June–4 December | 5–53 | 1.308196 average | 61/245 | +0.000273 average |

The observed K13 counts use E0039's seeded tie priority and 14-decimal marginal precision. The expected-hit calculation is independent of tie priority to the shown precision. Fair selection expects 63.7 retained winners across the 49 draws. The incumbent field itself expects about 64.1 with its best K13. A different way to arrange the same 13 numbers downstream cannot change that retention. In future freezes, reporting this expected count beside 1.30 would distinguish a field that barely differentiates candidates from a compression rule that discards meaningful probability.

The cumulative-frequency baseline improved on uniform in both December draws yet averaged **+0.015597** nats worse across all 49. The five-draw recency baseline averaged **−0.004064** nats better than uniform on the same targets. That makes recency a relevant comparison for future challengers. These are descriptive comparisons over overlapping history with extensive prior model searches.

## Bonus ball

The September E0025 decision selected an unconditional model after comparing seven shrinkage settings. Keeping its selected setting fixed, the 27 subsequent Main bonus-ball targets from 4 September through 4 December averaged **+0.036387** nats log loss and **+0.009559** multiclass Brier versus uniform (positive is worse). Before the two December targets the model assigned PB6 probability 5/84 and PB16 probability 5/85, both below the uniform 1/16. The earlier exploratory improvement did not carry over to this later window. Keep uniform as the reference. This is a dated-rule replay, with no claim of 27 timestamped forecasts. [E0025 decision](../experiments/E0025/decision.md)

## Reproduction

Run `python scripts/audit_december_acquisition.py` with the E0039 commit available in the local Git object database. The audit reads canonical ledgers through the fixed cutoff and the original forecast blob. It reconstructs each frozen normalizer and inclusion field before scoring. The original E0039 scorer, pointed at the current ledgers, independently returned the same hit counts and log losses for all ten game/field combinations.

Main ledger validation, manifest check, stationarity advisory and the seeded 100,000-trial null simulation completed. The original E0030 tests passed 8/8 with their registered 21 August ledger and manifest from `2062541`. Against the December ledger, its historical loader deliberately stops at its cutoff in one test. The dated audit calls the forecast function directly on strictly earlier rows. Neither ledger nor any frozen forecast was edited.
