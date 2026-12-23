# E0050 · Geometry, paired numbers and position swaps

**Keep the maps for diagnosis. Leave the acquisition pool unchanged.** The 52-pattern learner lost 0.738 nats to uniform over 50 earlier Main targets. Pairing itself cost 0.048 nats against a control with identical inclusion probabilities for every number. The two exact position swaps are real examples. They supplied two winning numbers where matched histories suggested 1.97.

23 December 2026 SAST · HEPS Main · **INSUFFICIENT_EVIDENCE** · **experimental** · no predictive authority.

[Decision and cross-model handover](decision.md) · [Original design](protocol.md) · [Position clarification](extension.md) · [Method and validation](method.md) · [Offline explorer](HEPS-E0050-Explorer.html)

## What was tested

The original question was whether a shape could transfer across number identities. We generated every edge-or-corner connected four-cell footprint fitting in 3×3. Two sites are anchored by the preceding two draws, two are missing. Rotations, reflections and translations reduce the 348 oriented templates to 52 types. Each type predicts a graph of pairs of missing numbers, without fitting a separate parameter for any number or pair. Evidence is learned online by scoring every type against the next complete five-set. Tuesday 22 December inspired this study and has no weight in the comparison.

Across 50 targets there were 32,683 type-pair-date records but only 10,988 distinct pair-date opportunities. The 300 completed records represented 112 distinct pair-date hits. Each draw supplies one outcome. A broad search can easily give several names to the same match.

## Did the pairs help?

| Model | Total log gain vs uniform, nats | Mean log loss, nats | K13 winners retained out of 250 |
|---|---:|---:|---:|
| Uniform | 0 | 14.56634 | 65.00 |
| Cumulative frequency | −1.132 | 14.58899 | 62.53 |
| RECENT5 | −0.052 | 14.56738 | 67.28 |
| E0030 | −0.034 | 14.56703 | 61.35 |
| E0039 | +0.472 | 14.55690 | 79.03 |
| E0042 adaptive | +0.691 | 14.55252 | 73.42 |
| E0048 F3 | −0.081 | 14.56796 | 73.00 |
| Pair learner | −0.738 | 14.58110 | 68.92 |
| Same individual probabilities, additive control | −0.690 | 14.58014 | 68.92 |
| Fixed mixture, weights reset daily | −0.785 | 14.58204 | — |
| Half adaptive, half pair learner | +0.098 | 14.56437 | — |
| Half adaptive, half additive control | +0.115 | 14.56403 | — |

Fractional totals integrate the final cutoff ties conditional on each upstream field. The pair learner gained 0.047 nats over resetting its weights daily, but scored below uniform in both halves. Its primary likelihood ratio was 0.478 against the advancement reference of 20. The adaptive blend cost 0.593 nats versus the unmodified incumbent. Using identical one-number probabilities makes the pair comparison meaningful even when basket membership is identical. No K13 basket from the learned ranking retained four or more winners in these 50 cases, including across boundary tie resolutions. No paper boards were made.

The primary score was equalled or exceeded by 2,712/4,999 independent random histories and 2,792/4,999 intact-row permutations. The most flattering single choice, M19 at 10%, gained 1.595 nats and hit 11/858 pair opportunities versus 7.30 expected conditional on recent-number occupancy. Repeating the entire 156-choice search on random histories yielded an equal or better maximum 3,131/4,999 times. M19 was a hindsight leader, with no basis for choosing it now.

## When can a pattern be recovered?

The simulation chose one true type per history. On an eligible date the mechanism forced one pair with the specified probability, and sampled uniformly otherwise. A 10% setting does not imply a 10% improvement in a board's success rate. The oracle knew the type and the strength. The learner knew neither. Both were scored on the subsequent draw for each of 50 sequential updates per history.

| Planted pair probability | Oracle bits/draw | Learned bits/draw | Correct type ranked first | Learner LR ≥20 vs uniform | Oracle LR ≥20 |
|---|---:|---:|---:|---:|---:|
| IID | 0 | −0.0164 | — | 10/4,999 | 0/4,999 |
| 2% | 0.0045 | −0.0144 | 106/1,500 | 6/1,500 | 6/1,500 |
| 10% | 0.0884 | +0.0211 | 751/1,500 | 163/1,500 | 698/1,500 |
| 25% | 0.3839 | +0.2523 | 1,442/1,500 | 1,215/1,500 | 1,425/1,500 |

At the strongest setting the point estimate is 81.0% (95% Wilson interval 78.94–82.91%). Requiring a factor of 20 over both uniform and the identical-marginal comparison dropped this to 1,068/1,500 (71.2%). The full admission gate is more demanding. These results quantify sensitivity for a deliberately planted, unchanging mechanism. They do not show that real draws have it. At 2%, a positive oracle advantage coexists with negative learned performance.

## How special were the two December diamonds?

On 22 December the previous two draws illuminated 37 and 12 at a June diamond, leaving 30 and 48. A July diamond used 37 and 41, leaving 09 and 21. The support number 37 is common. Before this outcome, M51 (the diamond) completed just 1/349 edges across the 50 targets, with 3.02 expected conditional on the outside count. Its learned mass was 0.594%, below the starting 1/52. The learned K13 ranked only one winner inside for the discovery example. No hindsight four-hit forecast is credited.

An added descriptive multiplicity check counted the distinct legal five-sets that would complete two pairs with four distinct missing labels **within one type**. On this grid 2,601/2,118,760 (0.123%) did so for the named diamond. Across all 52 types, the union was 193,841/2,118,760 (9.15%). Conditional on exactly one repeat from the two recent draws the latter was 5.75%. The broader event appeared on five earlier dates (9, 20 and 30 October, 6 November and 1 December), versus a sum of 3.09 conditional-on-prefix uniform probabilities. This post-score audit does not correct for the complete research history. It explains why the apparent rarity depends on when the shape is named.

## L shapes, T shapes and diagonals

The supplementary analysis pools placements of the stated size over every orientation. Values below are completed distinct number-date or pair-date flags versus expected counts given the number of winners outside the preceding two draws. These counts are correlated. The last column scores the same fixed 10% pair probe for all families.

| Footprint | One missing, hits / flags | Expected | Two missing, hits / flags | Expected | Pair log gain |
|---|---:|---:|---:|---:|---:|
| Three-cell L | 79/917 | 94.72 | 57/5,989 | 52.35 | −0.015 |
| Four-cell L | 36/439 | 44.49 | 43/3,903 | 33.78 | +0.798 |
| Four-cell T | 19/237 | 24.13 | 26/2,215 | 19.23 | −0.339 |
| Three-cell diagonal | 53/529 | 53.44 | 25/2,867 | 25.16 | −1.027 |
| Four-cell diagonal | 7/82 | 8.26 | 6/704 | 5.85 | −1.696 |

The long L pair score was roughly flat in the first 25 (−0.001) and positive in the last 25 (+0.799). It appeared interesting on aggregate, yet the supplementary maximum reached that score in 2,849/4,999 IID histories. On 22 December four separate families (short L, long L, T, short diagonal) all selected the same winning pair 09–21. This shows why counting independent votes would mislead.

## Position exchange

![Two exact swaps and a miss](HEPS-E0050-Swaps.png)

In a sorted row A<B always implies A is to the left of B. A literal reversal when both appear together twice is impossible. Instead we ask whether two **separate** occurrences trade their earlier columns. In the first example, 32 at S3 is followed by 40 at S4. When 40 moves to S3, a 32 at S4 would complete the exchange. It did. The second example has 43 and 38 trading S5 and S4.

| Rule | Exact cells hit | Expected exact | Dates with a hit / active | Hits anywhere / number flags | Frequency and recency matched expected |
|---|---:|---:|---:|---:|---:|
| Four successive rows | 2/22 | 0.445 | 2/20 | 2/22 | 1.97 |
| Earlier adjacent pair, gap allowed | 18/723 | 15.86 | 17/50 | 66/637 | 68.51 |

The consecutive rule earned +0.949 nats on the exact-slot event but lost 0.305 on the matched number-only test. On its own, the slot score was reached in 144/4,999 IID histories (plus-one tail .0290). Looking across the 14 supplementary scores, 2,416/4,999 reached at least that much (.4834). Row-order counterparts were .0302 and .4976. The diagnostic correction was computed after inspection. Neither comparison supports intervention.

On 29 September, 43 was both the swap completion and part of the only earlier completed diamond pair, 24–43. These are two descriptions of one outcome. The overlap was noticed after scoring. For 22 December the tight swap called for 41 at S2. That cell held 17. The broader rule matched 0/20 exact cells. None of these reconstructions was frozen.

## Reproduce

Copy this folder to a scratch directory. Run **sh run.sh** with Python 3.10+, NumPy, Pillow, Node and g++ with OpenMP. It rebuilds the tables, calibration, tests and viewer offline. The compiled programs, intermediate runs0–4.csv and caches are disposable. Rendering uses Lato or DejaVu Sans. Numerical precision, fonts and standard-library random routines may differ. Download and open HEPS-E0050-Explorer.html locally to view every date and orientation. The explorer displays one placement per pair or number and counts each distinct proposal once per rule per date.

See [method.md](method.md) for derivations, simulation controls, provenance and checks. The original input, code, examples, all flags and all scores remain together. The historical examples were known before design. No official ledger updates, E0048 evidence additions, registration of retrospective predictions or production changes.
