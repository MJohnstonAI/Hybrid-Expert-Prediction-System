# E0054 | Friday Main decision and agent handover

24 December 2026 SAST · **INSUFFICIENT_EVIDENCE** · experimental · paper research only

**Keep the existing 7 adaptive, 7 E0039 and 6 RECENT5 benchmark.** Both proposed changes failed their screens. Use the input and coverage checks for review. No new prediction, slate, freeze or production change. This research does not establish the benchmark as optimal.

## What prevented four matches

All 15 South African Main targets, 3 November through 22 December, used 44–58 strictly earlier draws starting 2 June. Eight Tuesdays and seven Fridays. Results were known before the design. These are target-excluded replays. The original 18 December artifact was separately verified for integrity.

| Stage | Result | Interpretation |
|---|---:|---|
| One of the three actual K13s held at least four | 2/15 | Only RECENT5 on 24 November and 4 December |
| Four winning labels appeared anywhere on the 20 boards | 2/15 | Identical dates, so crossing baskets could rescue zero additional dates on this window |
| Existing layout reached four on one board | 0/15 | Best Main was three on 24 November and two on 4 December |
| Regrouped layout reached four | 0/15 | Same best counts on both dates |
| Exact five, four-plus with PB, exact five with PB | 0/15 each, both policies | PB belongs to the same board |

The three baskets together retained 39/75 winning labels. Of these 38 actually appeared on a board. The one deployment loss was 10 November, from three winners in the union to two deployed. It could not have supplied the fourth. For 13/15 targets, changing the arrangement alone had no route to four. Under uniform draws the deployed pool sizes imply 35.9 winning labels and 2.289 dates with at least four labels, close to the observed 38 and two. These sums of conditional expectations use the realized designs. No significant edge follows.

| Basket | Hits / 75 | Zero / 15 | Four-plus / 15 | Five / 15 | Average total hits with random cutoff ties | Best possible four-plus dates with hindsight |
|---|---:|---:|---:|---:|---:|---:|
| E0042 adaptive | 19 | 3 | 0 | 0 | 17.42 | 4 |
| E0039 hard | 18 | 2 | 0 | 0 | 18.91 | 0 |
| RECENT5 | 23 | 4 | 2 | 1 | 21.44 | 2 |

A uniform K13 has 19.5 expected hits across 15 dates. Even perfect hindsight inside the existing cutoff ties could make a single K13 contain four on only 6/15 dates across all three arms. The four extra dates were 3, 6, 13 and 17 November. Under random tie resolution the adaptive arm's expected total was just 0.02165 four-plus dates, conditional on the realized winning labels. On 3 November four specific winners would need all four open places among 28 candidates, one choice out of 20,475. Hindsight sets a ceiling and gives no implementable ranking.

## Can the other HEPS models resolve RECENT5 ties?

Use equal weights for the two seven-board models. Preserve the full RECENT5 law outside the tied identities and every count of winners inside. The update **lost 0.37546 nats** to plain RECENT5. It helped on five dates, hurt on eight and had no effect on two. Omitting any single score with all later predictions held fixed leaves a loss between 0.229 and 0.555 nats. There were 27 winning labels in the 15 tie groups. Dates are the units of evaluation.

| Full probability law | Cumulative log ratio to uniform, nats |
|---|---:|
| Cumulative frequency | +0.7712 |
| RECENT5 | +0.2028 |
| E0030 | +0.0215 |
| Uniform | 0 |
| B, the .35/.35/.30 reference | −0.1086 |
| RECENT5 with conditional tie update | −0.1727 |
| E0039 | −0.3740 |
| E0042 adaptive | −0.4179 |

**The update was too weak for the screen on this window even if it had always favoured the right identities.** Holding each date's inputs and actual tie-winner count fixed, summing the best possible log gain on each date gives +1.9165 nats, a likelihood ratio of 6.80. The declared hurdle was +2.9957 nats, or 20. This ceiling is specific to the tested probability rule and those counts. It says nothing universal about stronger future signals. The retrospective score penalizes the tested direction. It does not establish the opposite direction. Stop before changing any seats. Frequency's positive comparison is about 2.16 times uniform likelihood on this reused window, insufficient grounds to reweight.

## Does a better layout salvage the same numbers?

There were 184,838 admissible pair repartitions examined across successive steps, including repeat visits. The search made 57 exchanges, replacing 82/300 original Main lines. Twenty final lines could not be assigned to any single original K13. The per-number counts, PB schedule, 20-line budget and disjoint four-plus coverage held on every date. No repairs or fallbacks. Best Main improved on two dates, worsened on one and tied on twelve. Only one date reached three in each policy. The best Main score with the correct PB reached one on 8/15 dates before versus 6/15 after and never exceeded one.

| Predeclared engineering check | Required | Measured |
|---|---:|---:|
| No reduction in six modeled probabilities within numerical tolerance | 15/15 | 15/15 |
| All three modeled four-plus probabilities strictly higher | ≥8/15 | 2/15 |
| Mean relative four-plus gain under B | ≥1% | 0.0358% |

B's mean modeled four-plus probability moved from 0.243414% to 0.243502%, about **0.000088 percentage points**. Exact-five mass rose 0.0570% in mean relative terms. The full probability laws are identical between layouts. Across the 13 changed dates the median relative advantage on the changed four-plus outcomes was just 0.0467% under B. A small error about which combinations deserve more mass could erase this. The two policies disagreed on about 0.0930% of uniform legal outcomes per date on average. No claim of global optimality.

Under independent uniform draws, either predictable disjoint layout covers 4,520/2,118,760 outcomes for four-plus (0.21333%) and 20/2,118,760 for five (0.000944%). The probability of zero four-plus successes over 15 such draws is 96.85% for one policy. The two policies share data and many boards. Multiplying their failure probabilities would be wrong.

## Handover for Friday 25 December

- The research input has 59 rows through 22 December. Pinned main has 57 through 15 December. Preserve the supplements and the original source metadata. Run the read-only checker before using a supplied artifact. A passing hash cannot establish that a forecast existed before the result.
- The three K13s contain 23 distinct labels, three common to all. Adaptive adds zero unique labels but can still group them differently. A random five-set lands at least four inside at least one basket in 73,780/2,118,760 cases (3.4822%). All five are in at least one in 3,714 cases (0.1753%). These are input opportunities. They are much larger than the fixed 20-board coverage. Do not add the three individual basket probabilities.
- Adaptive fills every tied seat. E0039 has four seats among five labels identical under every checked component. RECENT5 has eight among fifteen, or 6,435 cutoff choices. Its peers distinguish nine weight profiles, but their tie update failed. Keep the existing priority. Neither shape convergence, historical partners nor a shared movement code earns a veto from these tests.
- For the next authorized prediction, retain the source snapshot, its draw-value and full-record hashes, priority, joint fields, candidate baskets, 20 ordered boards and separate PB schedule. Pin the immutable artifact externally before reveal. Score excluded identities, represented identities, same-board results and log loss separately. See [the read-only checker](check_freeze.py).
- For research, require a prospective source of identity information to show enough potential log gain before running another ranking study. Require positive normalized full-set evidence and count winners gained **and displaced** at the same K before evaluating boards. Do not spend the next cycle searching rearrangements, tie seeds or filters on these 15 results.
