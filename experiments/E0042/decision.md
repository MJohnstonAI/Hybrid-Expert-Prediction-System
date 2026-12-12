# E0042 · Main K13 tie averaging

**Evidence classification** `INSUFFICIENT_EVIDENCE`. **Architecture status** experimental. Keep the existing paper-trading arms. The new challenger fell short of its acquisition and probability-score criteria.

Across 49 target-excluded Main forecasts, the incumbent's 13th position split a tie on 37 draws. Averaging over every allowed upstream tie choice changed the final basket on 37 draws. The 49 draws are the evaluation units. Each supplied five winners, for 245 possible coordinate hits per arm.

| Main arm | Retained | Model-expected retained | Hits averaged over final ties | Draws ≤1 hit | Draws ≥4 hits | All 5 | Mean line log loss minus uniform |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seeded uniform basket | 76 | 63.70 | 63.70 | 22 | 2 | 0 | 0 |
| Cumulative frequency | 62 | 72.01 | 62.38 | 32 | 0 | 0 | +0.015597 |
| Five-draw recency | 61 | 68.28 | 67.33 | 33 | 2 | 1 | −0.004064 |
| E0030 incumbent | 61 | 64.10 | 62.93 | 33 | 1 | 1 | +0.000273 |
| Original E0039 discount | 77 | 65.35 | 76.71 | 24 | 1 | 0 | −0.002215 |
| E0042 averaged discount | 71 | 65.31 | 67.63 | 26 | 0 | 0 | +0.002234 |

Lower log loss is better. Final-tie averages hold each probability field fixed and integrate over its equally ranked final seats only. The exact random K13 expects 63.70 total hits, 29.94 draws with at most one, 0.64 with at least four, and 0.030 with all five. A single seeded random baseline can differ considerably from those expectations.

Relative to the original discount, the new rule lost 0.122 hits per draw (descriptive 95% paired block interval −0.245 to 0) and worsened log loss by 0.00445 nats (−0.00693 to +0.01496). Relative to recency, it gained 0.204 hits (−0.286 to +0.653) and worsened log loss by 0.00630 (−0.04738 to +0.06505). There is no evidence here to promote the challenger. Averaging probabilities over upstream ties improves log loss relative to the *average loss over those choices* by convexity. It need not beat a particular realized seed or improve the selected basket.

On 1 and 4 December, the averaged and original discounts each retained 0 and 1 respectively. Recency retained 1 and 4, and the incumbent retained 2 and 3. Only 1 December has an independently timestamped E0039 freeze. Both E0042 results and the 4 December E0039 result are formula replays. These two dates are included in the 49.

**Verification.** The analytic mixture agreed with explicitly averaging all six ways to fill two seats from four tied candidates, for every marginal and all possible tied-winner counts. The reconstructed E0039 matched its published 72 hits on targets 9–52 and all five stored Main baskets, expectations derived from their stored marginals, and line losses on 1 December. The canonical 54-row ledger and manifest passed validation. Run `python experiments/E0042/replay.py --seed-check`. [Design and controls](protocol.md)

**Post-hoc sensitivity.** Across the 64 additional tie priorities on the same draws, mean hits were 64.14 uniform, 62.41 frequency, 67.13 recency, 63.38 incumbent, 74.23 E0039 and 68.02 E0042. The middle 90% of E0039 totals ran from 70 to 79. Its mean loss delta changed from −0.002215 with the official seed to +0.003801 over the alternatives. E0042 stayed at +0.002234, and recency stayed at −0.004064. The original discount's historical advantage in retained coordinates survives this diagnostic on average. Its apparent advantage in line probability over uniform does not. These are 49 draw outcomes with repeated tie choices, never 3,136 independent draws.

A second, sequentially weighted recency model improved proper score in replay but retained fewer winners than the original discount. Its design was informed by the results above. [Follow-up design and results](recency_followup.md)
