# HEPS Main | When a pattern excludes the best four-match boards

**Keep the last-digit rule out of hard board selection.** For every possible previous digit sum, 20 boards that all fail the rule can cover at least 1,490 rule-compliant results at four or better. Twenty boards forced to pass it can cover at most 1,380. The outside boards give up exact five whenever the winning line obeys the rule.

20 December 2026 SAST · Main only · Post-hoc diagnostic · INSUFFICIENT_EVIDENCE for prediction · experimental · No slate or authority change

## Why this happens

A five-number board covers itself and 225 alternatives at one substitution, giving 226 possible Main results at four or better. A rule on possible winning results and a rule on which boards to select answer different questions. A board just outside a pattern can have many ways to enter it by changing one number.

E0028's primary last-digit sum absolute delta (LDSAD) is the absolute difference between the sums of the five final digits on successive draws. Its discovery band is 11 through 13 inclusive. With a previous digit sum of 20, allowable next sums are 7–9 and 31–33. Of 2,118,760 legal outcomes, 161,200 meet that condition. The best in-band board covers 67 of those outcomes. A total of 4,904 outside boards each cover 75. Twenty with disjoint four-plus neighborhoods attain 1,500. An in-band portfolio cannot exceed 20 × 67 = 1,340. This example uses the 15 December state, without the next outcome in the calculation.

With equal probability across the 161,200 qualifying outcomes, these numbers imply 0.931% versus at most 0.831% for four-plus. Conditional exact five is zero versus 20/161,200 for 20 distinct in-band boards. Even perfect advance knowledge of the band would leave a difficult problem.

## Why the bound is rigorous

1. Every final digit appears on exactly five labels from 1 to 50. Enumerate the 2,002 multisets of five digits. A multiset with digit counts c(d) represents the product of Choose(5,c(d)) across digits. For a given board with digit sum s, count its own admissibility once. For every label removed with digit x and every replacement digit y, add 5−c(y) if s−x+y passes. Replacements are outside the original line. This counts each distinct one-swap outcome once.
2. Independently enumerate every legal five-set. For each of its five four-subsets, count the legal fifth labels making a passing outcome, excluding the retained four. If the board passes, subtract four duplicate self-counts. The two computations agree on all maxima, band sizes and zero-coverage counts. Total neighborhood counts also equal 226 times the number of passing results.
3. Any one passing board reaches at most 69 passing outcomes. The union of 20 therefore reaches at most 1,380. For a constructive lower bound, the program searches outside the band in descending order of admissible neighborhood size. It accepts a board only if no triple is already used. With at most two labels shared, two boards cannot both match four numbers of the same result. Their counts add exactly. The search found 20 compatible abstract blocks for every state, covering 1,490–1,500 passing outcomes. A lower bound needs only a feasible construction. No claim of global optimality where the number falls short of 1,500. No dated selections are saved or supplied.
4. Digit reversal d → 9−d is a bijection between equal-sized digit classes. It maps previous sum t to 45−t, preserves absolute differences and every intersection size, and transfers the construction. The 23 paired rows in bounds.csv cover all 46 states. The count gap is a finite combinatorial result. It is not 46 independent historical successes.

For a model assigning equal mass per outcome within each of the two regions, let a be the probability per passing result and b the probability per failing result. For a portfolio covering C cases, H of them passing, its four-plus probability is bC+(a−b)H. When a exceeds b, the constructed outside portfolio beats every passing-only portfolio for this objective, since it has maximal C = 4,520 and strictly larger H. Under uniform draws a=b and the pattern confers no predictive benefit. Arbitrary differences in probability within either region require direct weighting. This argument does not justify selecting outside-only boards for real draws.

## What happened after discovery

The primary band appeared 11/26 times through 1 September. The following check covers 4 September through 18 December. Thirty targets are canonical and one is a separate working observation. Historical outcomes were previously accessible. This is a retrospective check with earlier draws only for each mask. All 2,118,760 legal boards were considered at every target. The three comparison rules are intentionally literal screens, not reproductions of full HEPS experts.

| Rule for admitting a board | Mean board pool retained | Exact winner admitted | Any four-plus board left | Mean random 20-board four-plus probability |
|---|---:|---:|---:|---:|
| No filter | 100% | 31/31 | 31/31 | 0.21312% |
| LDSAD 11–13 | 11.13% | 5/31 | 23/31 | 0.21550% |
| Previously observed five-slot HLR signs, ties distinct | 65.93% | 20/31 | 31/31 | 0.20937% |
| Previously observed five-slot VVD magnitude vector | 0.00343% | 0/31 | 0/31 | Infeasible on one date |
| At least one previously seen unordered pair | 94.72% | 30/31 | 31/31 | 0.21779% |

Reachability asks whether even one qualifying board existed anywhere in the pool. It gives no credit for finding it. With M qualifying boards and h matching four-plus, the probability of at least one success when drawing 20 distinct boards uniformly is 1−Choose(M−h,20)/Choose(M,20). For exact five replace h by the exact survival indicator. These are conditional randomization averages over already known outcomes. They are neither actual hits nor estimated future win rates. The unrestricted random baseline differs slightly from the non-overlapping maximum of 4,520/2,118,760. For VVD the 22 September pool had only 16 boards. The full-period matched comparison is withheld.

A fixed full-support diagnostic assigned 11/26 probability to the band, uniform within each region. Compared with uniform its mean exact-line log loss was **0.204 nats worse** over 31 draws, and 0.195 worse over the first 30. The 31 conditional uniform band probabilities sum to 3.45 expected hits along the observed history. Five actual occurrences give weak evidence at this scale. The band made a four-match impossible on 8/31 dates. No additional bands were searched. The slight random-portfolio difference is fragile. Removing one date at a time changes the LDSAD relative four-plus comparison from as low as −4.60% to as high as +4.49%. This is sensitivity analysis, not an interval estimate. No multiple-comparison winner is declared.

## Handover

Do not combine HLR, VVD and final digits as independent votes. The signed sorted displacement already determines their values given the previous line. Exact repeated VVD vectors were far too restrictive. An unrestricted historical pair match was too common to narrow the field much. Neither result rules out a calibrated residual on a shared feature. The E0029 adaptive oracle-K13 scheme was not tested here.

The research opportunity is to ask whether past pairings add anything once each label's frequency and recency are held fixed. A proposed negative control randomizes earlier draw memberships while preserving five distinct numbers per draw and individual frequencies separately within fixed time blocks, leaving the newest draw untouched. Check mixing and the effective number of distinct alternatives before using this control. Compare a single preregistered residual pair statistic to the frozen incumbent with normalized full-field scoring on fresh draws. Stop if it fails. Only after predictive evidence should a portfolio use the total probability of newly covered four-plus outcomes, while reporting exact five separately. No automatic changes to HEPS.

## Reproducibility

The companion archive contains the Main-only projection, design, code, per-date scores and bounds. With Python 3.10+ and NumPy (tested 2.3.5) run replay.py, geometry.py, certificate.py and verify.py in that order. The geometric follow-up was developed after the initial screen diagnostic. It is checked over the entire mathematical domain. Search uses deterministic seeds for a reproducible lower bound. No new experiment identifier, commits, publications, PB features or predictions.

[Main through 15 December](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/a18598aefb6060eb7065eed89c73da14a47659d2/data/draw_history.jsonl) · [18 December working observation](https://www.powerball.net/southafrica/results/2026-12-18) · [E0028](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/a18598aefb6060eb7065eed89c73da14a47659d2/experiments/E0028/decision.md) · [E0029](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/a18598aefb6060eb7065eed89c73da14a47659d2/experiments/E0029/decision.md) · [E0044](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/research/e0044-portfolio-certificates/experiments/E0044/decision.md)
