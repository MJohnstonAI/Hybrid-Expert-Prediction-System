# HEPS Main · When geometric rules converge

**No-go for eliminating candidates or boosting agreement.** This retrospective audit found no reliable benefit. The single-cell test kept 43 of 250 winning numbers, compared with 44.8 expected at the observed pool sizes under independent uniform draws. All five families never met at a single cell. Do not select a new threshold from these data.

## Handover · 20 December 2026 SAST

The change from the earlier HEPS geometry studies is one missing cell shared by multiple rule families. The previous pair analysis required two missing labels, and the previous bridge analysis allowed connections across different occurrences. Here, one specified hole must do the work. The number is counted once per date, at its strongest cell. A separate calculation allows distinct locations.

This is a private, exploratory diagnostic with insufficient evidence for predictive use. No repository edits, changes to scoring authority, registered experiments, boards or predictions. The first 57 Main five-sets in Main.csv agree with the main-branch data/draw_history.jsonl through 15 December, Git blob 8827cfd616a0b8c0c18eb673136c3b8f24a486f5. The 18 December result is a separate previously reconciled working observation. Only five Main numbers enter. Rows 1–8 are warmup. Each of 50 targets from 30 June through 18 December uses all earlier data only. Results were known from prior investigations, so this is never a blind test. plan.md was fixed locally before the new counts, with no trusted external time seal.

**Next action.** Retire this hard filter. Retain the map as a way to audit why signals agree. A small effect across separate positions remains unresolved. Any future test needs a single frozen rule, new draws and comparison against the same frequency and recency controls. Do not use this archive again to select a threshold. No actual board success or PowerBall inference follows from a retained basket.

## What happened

Each of 6,141 unlit historical cell opportunities includes an old position and the date on which it was evaluated. The two most recent past draws illuminate every earlier occurrence of their labels. Neither recent row enters the grid. Rows increase by date and columns increase by sorted value. Full definitions are in plan.md. Repeated numbers can occupy several cells. Placement counts do not increase the number of observed draws.

| Simultaneous families | Cell occurrences | Distinct number-date cases at that maximum | Winners |
|---|---:|---:|---:|
| 2 | 414 | 331 | 33 |
| 3 | 113 | 109 | 9 |
| 4 | 8 | 8 | 1 |
| 5 | 0 | 0 | 0 |

Repeated appearances yield 535 qualifying cells, 448 distinct number-date cases, and 47 dates with at least one candidate. Of the eight four-family cases, only 26 on 11 December hit. Its historical cell was 11 August, S3. Marks 22 and 39 on 7 August and 15 and 39 on 14 August surround it diagonally. Completing the X also completes a chevron. In general every X contains a chevron involving each potential hole. A missing corner of the X can be an arm of a V, and the missing centre can be the point. A plus with a missing arm also completes a chevron using that arm as its point. The plus with its centre missing need not do so. Of 62 cross or star cells, 58 also completed a chevron. Only one of those 58 had an available chevron and cross/star using disjoint supporting labels. The other 57 necessarily reused supporting labels. The independence column in overlap.csv is a descriptive product of pooled rates. Geometry, position and density vary, so it is unsuitable as a significance test. Even disjoint local witnesses may depend on the same anchors or background connectivity.

All five families occurred across separate cells of the same number three times. The candidates were 26 for 4 September, 19 for 22 September and 08 for 4 December. None hit. This is far too little evidence to estimate that event's effect.

## Frequency-matched comparison

Within each draw, compare only numbers outside the recent anchors with the exact same count of past appearances. For each stratum with m flagged and c controls, multiply the number of control hits by m/c. The combined denominator is the sum of m. This estimates the rate controls would have at the same exposure mix. Exclude strata without both groups from rate comparisons. Unmatched flags still count for the hard filter.

| Contrast | Matched flagged hits | Weighted control hits at equal exposure | Difference in percentage points | 95% block resampling range, pp |
|---|---:|---:|---:|---:|
| At least two families at one cell | 38/399 | 41.06/399 | −0.77 | −4.25 to +2.65 |
| Add RECENT5 and E0030 group matching | 29/317 | 28.46/317 | +0.17 | −4.62 to +5.24 |
| Compare only against exactly one family | 38/371 | 45.27/371 | −1.96 | −5.56 to +1.60 |
| Two with disjoint supporting labels | 8/104 | 12.13/104 | −3.97 | −8.99 to +1.84 |
| Three or more at one cell | 10/111 | 13.35/111 | −3.01 | −8.47 to +2.88 |
| Combine families anywhere for the same number | 47/449 | 41.18/449 | +1.30 | −3.11 to +5.10 |
| Three preceding draws illuminate older cells | 58/583 | 62.37/583 | −0.75 | −5.65 to +3.65 |

The primary contrast has 840 actual controls with 86 hits before weighting. There are 176 mixed strata and 87 with variable allocation of observed winners across 44 dates. The exchangeable expected flagged count conditional on observed stratum totals is 38.58, distinct from the reweighted controls. Control outcomes and stratum totals are used for evaluation only. The paired circular bootstrap resamples 50 dates in blocks of four with 10,000 replicates. This is a sensitivity range on the observed sequence, with changing grid size and overlap. It provides no correction for method selection. No single result is confirmatory.

## Full-set scoring

Start with a uniform distribution over all 2,118,760 legal sets. Within each frequency and anchor block preserve the distribution of the number drawn. For every possible set, conditional on h of n members drawn from a block, tilt by the product of selected weights divided by the mean product across its possible h-subsets. The latter equals the degree-h elementary symmetric polynomial divided by C(n,h). This specifies a full legal probability law before the result is known. Therefore log gain against the baseline is the sum over blocks of selected log weights minus log normalizers. Under the primary weights of 2 for flags and 1 otherwise, the normalizer is E[2^X] with X hypergeometric. Matched log increments are shared by baselines exchangeable within the same blocks. No E0048 comparison is inferred.

The primary log gain was −5.519 nats, split −2.182 and −3.338. Through canonical row 57 it was −5.766. Omitting the two prior discovery scores of 20 November and 15 December gave −5.920. The reference gate of ln(20) failed. More restrictive matching gave −0.081. The fixed additive law weighting by 1.1 raised to the number of different families anywhere gave −0.016. An additional factor of two for convergence at one cell cost another 8.117 nats against that law. These findings reject the specified boost as an advancement candidate. The model size and assumed direction limit the inference.

## Acquisition

The hard pool ranged from 0 to 27, averaging 8.96. Only 37/50 pools had room for four. The filter cannot select a recently lit number, excluding 41/250 winners by definition. This alone left at most 37 dates eligible for four and 22 eligible for five. The hard filter retained four or more on 1/50 dates and five on 0/50, compared with 0.935 and 0.106 expected dates from uniform pools of matching sizes, using the exact hypergeometric tail. For 1 December 19 numbers retained 12, 13, 19 and 31, missing 43. The four-family candidate 34 missed. On 18 December 10 numbers retained only 06.

To separate ranking from variable pool size, sort all 50 by maximum cell score, including zeros. Integrate ties exactly at 13 seats. Compare with shuffling labels within each frequency and eligibility block at the same occupied seats. The program sums over tie-seat allocations with their multivariate hypergeometric weights, convolving the within-block winner counts.

| 13 seats per date | Expected retained out of 250 | Dates with ≥4 out of 50 | Dates with 5 out of 50 |
|---|---:|---:|---:|
| Geometry, ties averaged | 66.415 | 0.823 | 0.085 |
| Matched shuffle | 65.028 | 0.705 | 0.036 |
| Uniform | 65.000 | 0.655 | 0.030 |

These are expectations over randomized choices on historical outcomes. The tiny ranking difference does not demonstrate usable acquisition. No optimization of 20 boards followed the failed gate.

## Reproduce

Run from this folder with Python 3.10 or later, NumPy and SciPy. Run `python study.py`, `python verify.py`, then `python build.py`. Optionally run `node ui-test.cjs` for the HTML logic checks. The HTML runs offline. Use the draw selector and individual rule buttons. The hit and miss shortcuts are illustrative hindsight examples.

- cells.csv gives every qualifying historical cell, date and supporting coordinates. A vertical bar separates alternative witnesses. A bridge lists pairs of adjacent marks in different qualifying components.
- candidates.csv covers 50 labels on 50 dates. max_cell is the maximum at one position. union is the family count across positions. distinct_support requires a pair of different families with disjoint supporting labels at one cell. The final column is the revealed outcome.
- dates.csv and retention.csv give daily diagnostics. scores.csv and summary.csv contain the exact matching calculations. Null expectations and weighted controls answer different questions. Intervals are fractions. Low-coverage bootstraps exclude samples with zero denominator.
- verify.py independently checks every label and cell by candidate-centred geometry, connected component labelling, hypergeometric normalization, weighted control hits and matched K13 means. The E0030 log ratios also reproduced all 50 earlier archived values locally. Browser logic was exercised with a simulated document in Node. Native rendering was not verified.
