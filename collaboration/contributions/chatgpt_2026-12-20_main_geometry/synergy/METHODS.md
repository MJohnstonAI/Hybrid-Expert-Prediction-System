# Does rewarding agreement help HEPS Main?

20 December 2026 SAST · **INSUFFICIENT_EVIDENCE** · experimental, private diagnostic, no slate authority.

**No-go for the proposed combination.** Adding the interaction reduced the cumulative proper score by 0.086 nats versus identical main effects. Its likelihood ratio was 0.918, far short of the reference threshold of 40. It trailed geometry alone by 0.594 nats. This is a failure to demonstrate an incremental benefit, not a universal verdict about combinations. No new board selections, PB forecasts, experiment registration, production changes or repository writes.

## Provenance and timing

The 58 known Main five-sets in Main.csv cover 2 June to 18 December 2026. [Pinned main](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/tree/a18598aefb6060eb7065eed89c73da14a47659d2) contains the first 57 through 15 December. The [18 December draw](https://www.powerball.net/southafrica/results/2026-12-18) is a separate working observation. No older data or separate ball enters any feature. The two graph events and original search were known beforehand. The study is post-hoc even though every target is excluded from its own inputs. The design in plan.md preceded these new scores, without a public or independent timestamp.

Rows 1 to 8 are warmup. Forecast laws use earlier rows only. For each target 9 through 58 the study reconstructs the graph, enumerates every one of 2,118,760 possible outcomes and fixes all normalization constants. It then reads the realized result to index its probability. New observed and expected feature counts update only after scoring. The arithmetic covers 105,938,000 candidate outcomes across the 50 evaluation dates, but only 50 realizations. The separate sensitivity analysis ends on canonical row 57. No frozen HEPS records were rescored as new predictions.

## Definitions

For each date, mark values in the preceding two draws on the older table of sorted Main lines. Inspect four consecutive cells in a vertical or unit-slope diagonal, and a centre with four orthogonal or four diagonal arms. Exactly two unlit cells bearing different labels form an edge. Repeated edges count once. New calculations reproduce every edge and each distribution of linked labels in the preceding shape audit.

G5 is one when every label in a candidate five-set has at least one partner inside the set. Connectivity across all five is not required. G2 requires any edge. R is how many members came from the recent two-draw union. G5 is only possible when R=0. This makes comparison within R essential. No prior exposure to the recent pair can masquerade as an independent geometry signal. The U mass of each R stratum is preserved except in the explicitly labelled RawG diagnostic.

The three views of a candidate sorted displacement are H, the five signs, ties as their own state, V, the sum of the five absolute displacements, and D, the absolute change in decimal final-digit sum (LDSAD). Each uses all exact categories including unseen states. In an earlier transition with known preceding set, enumerate the uniform legal mass of each feature value. Accumulate those probabilities as E and observed counts as C for the transitions ending before t. Each residual is (C−E)/(C+E+2). S is their equal average. F denotes S>0. These are fixed design choices, not fitted optima. No independence assumed, no reuse of the historical 11–13 rule as a hard filter.

On the uniform legal-line baseline, normalize the following weights separately within R and retain the uniform P(R).

| Name | Meaning |
|---|---|
| U | Uniform |
| H, V, D | 1 plus the indicated residual |
| P | 1+S |
| G | 2 to the power G, where G is G5 or G2 |
| Blend | Equal mixture of normalized P and G |
| B | Main effects only. Weight (1+S) times 2 to the power G, normalized jointly. This specifies a single log-linear model, without treating the components as independent likelihoods. |
| I | Explicit interaction applied to B |
| Pure | The same interaction applied directly to U |
| RawG | Geometry weight normalized globally without controlling repeats |
| noH, noV, noD | Corresponding leave-one-feature-out versions using the mean of the other two residuals |

Within each R, form the 2×2 table of B masses for G and F. Add z to cells 00 and 11 and subtract z from 01 and 10, choosing z so that the cross-product odds ratio doubles. The ratio increases strictly for positive cells, giving a unique solution by bisection. A zero cell forces no change. Preserve conditional probabilities within each cell. This defines I over every legal set with full support. Both margins and every P(R) remain identical to B, isolating the extra value of agreement. It measures one explicitly defined synergy, not all possible nonlinear combinations. Pure provides an interaction-only check.

## Findings and controls

Per-date values are log probabilities relative to uniform. Positive cumulative gain is better. Mean loss is minus log probability in nats per draw, lower is better. The prior local E0049 history.csv is copied as comparators.csv. The same 50 dates for frequency, RECENT5, E0030, E0039, E0042 adaptive and E0048 F3 are aligned exactly. These are archived comparison scores, not fresh independent estimates. No baseline's PB, K13 or board credit transfers.

| Contrast | Total nats | First 25 | Last 25 | Without two examples | 95% block sensitivity range |
|---|---:|---:|---:|---:|---:|
| G5 I minus B | −0.086 | −0.005 | −0.081 | +0.015 | −0.969 to +0.685 |
| G5 I minus G | −0.594 | +0.198 | −0.792 | −0.411 | −2.432 to +1.367 |
| G5 I minus Blend | +0.081 | +0.032 | +0.049 | −0.328 | −1.150 to +1.540 |
| G5 I minus adaptive | +0.00023 | −0.743 | +0.743 | −1.330 | −3.219 to +3.231 |
| G2 I minus B | −0.427 | −0.211 | −0.216 | −0.453 | −1.978 to +1.174 |

The interaction lost against B even before the separate working observation was appended. It gained 0.228 nats on 15 December and lost 0.329 on 20 November. These are the two known G5 results. G5 alone scored +1.285 nats versus uniform, but −0.076 when their two scores were omitted. The original histories remain in the training prefix. This exclusion is an influence check only. The 10,000 paired circular four-draw block resamples use seed 20261220, with tails at 2.5% and 97.5%. These are descriptive sensitivity ranges for observed log differences, not confirmation intervals after selection.

G5 Pure lost 0.039 nats versus uniform. The G5 interaction increments after dropping H, V or D were −0.037, −0.223 and −0.166 nats respectively. None fixes the direction. The broader G2 equal blend scored +0.166 versus uniform despite its two component scores of −0.445 and −0.508. This is possible when components hedge each other's probability errors. It did not beat the incumbent and omitting the two known examples left −0.096. Changing covariance through the explicit G2 interaction reduced the score. Do not turn this observation into a new tuned weighting scheme on the same history.

## An upper bound on power for this interaction

This derivation concerns the specific test of B versus I, fixing the initial 8-draw history and using 50 further draws. It does not assume the real lottery obeys either model. It cannot bound all approaches to learning. Treat the models as simple sequential laws, each allowed to update with its own observed prefix under the same fixed algorithms.

In one R stratum, let p(s) be the normalized 2×2 table with fixed margins and log odds ratio increased by s from the B table. Let x(s) be its 11 cell. Its four cell derivatives are x′ times (+1,−1,−1,+1). Differentiating log odds gives

    x′(s) = 1 / Σᵢ [1 / pᵢ(s)] ≤ 1/16.

The inequality is Cauchy–Schwarz for four cells summing to one. With any structural zero there is no change. Conditional laws within cells stay fixed. Thus the full conditional KL divergence equals the table KL. Differentiation gives

    d D(p(s) || p(0)) / ds = s x′(s).
    D(p(log 2) || p(0)) ≤ (log 2)² / 32 = 0.0150142 nats.

The distributions give equal mass to each R stratum. For G5 only R=0 can contribute, and its probability is at most C(45,5)/C(50,5) = 0.576639 since two prior draws have at least five distinct labels. By the KL chain rule this pointwise cap applies even as the prefixes change. The whole 50-draw KL is at most 0.43289 nats for G5 and 0.75071 for G2.

For a rejection event with probability at most 0.025 under B, and power π above 0.025 under I, data processing requires

    π log(π/.025) + (1−π) log((1−π)/.975) ≤ D(I || B).

The per-comparison level is .025 for two planned interactions. Inverting gives at most 27.06% power for G5 and 37.91% for G2. Even an optimal test needs at least 284 or 164 evaluated draws respectively to have any chance of 80% power under these assumptions. These are necessary lower bounds, not sufficient horizons or recommendations to wait that long. The observed conditional KL sums of 0.01076 and 0.51787 nats use this particular sequence of histories and are not universal or unconditional bounds. Neither the power bound nor a raw score is a post-selection p-value.

## Twenty-board interpretation

The probability model failed the first gate, so the portfolio stage was not entered. No board optimization backtest, PB score or new slate was generated. Instead consider the two historically identified G5 dates as idealized capacity exercises. For any board b, sum the probability of its 5 four-subsets being contained in the winning set, then subtract four times the exact mass of b. This counts each outcome matching at least four exactly once. We evaluate every possible centre, even outside the graph. The sum of the top 20 masses bounds the union of covered outcomes from above. It need not be attainable because the regions may overlap. For exact five, the top 20 distinct masses are attainable for that separate objective.

| Idealized law given G5 | Four-plus upper bound | Exact-five maximum |
|---|---:|---:|
| 20 Nov, flat within event | 15.489% | 0.1676% |
| 20 Nov, B within event | 15.402% | 0.2280% |
| 20 Nov, I within event | 15.904% | 0.3200% |
| 15 Dec, flat within event | 21.555% | 0.3720% |
| 15 Dec, B within event | 21.923% | 0.4722% |
| 15 Dec, I within event | 23.659% | 0.5929% |

These are different hypothetical distributions, each assuming advance knowledge of G5. A higher model-implied ceiling does not establish a higher realized probability. For contrast, under the unconditional uniform law, 20 boards cover at most 4,520/2,118,760 = 0.2133% at four-plus. Exact five is 20/2,118,760 for 20 distinct five-sets. No shadow oracle receives forecast credit.

## Reproduction and handover

In the extracted directory run sh run.sh using g++ with C++17, Python 3.10+, NumPy and SciPy. Tested with NumPy 2.3.5 and SciPy 1.17.0. No network or repository writes are required. Main.csv and comparators.csv are input projections. Archived counts and edges are regression checks. study.py and census.cpp rebuild features and legal support. results.py produces scores.csv and contrasts.csv. cells.csv contains joint masses before and after the interaction. power.py computes analytic ceilings. validate.py checks independent dynamic programs for all 171 transition feature histograms, target indexing and edge exposure, all 100 two-way table adjustments and direct flat-neighbourhood counts. brief.py renders a fixed-snapshot narrative. Use this code only with this exact snapshot. The model functions accept historical prefixes; the report text and regression inputs are intentionally specific to this archive.

**Next defensible action.** Preserve the graph as an experimental event monitor. Before any later validation, freeze the rule, timestamps, code, prefix, edge list, count of qualifying outcomes and forecast probabilities under uniform and the frozen incumbent. Track whether G5 occurs and how well probabilities were calibrated. Keep membership in the graph separate from ranking within it. Do not infer that the all-five event itself will repeat or reweight the model after a miss. Any eventual prospective experiment needs its own size, power and decision plan. No monitoring, filing or independent timestamp is claimed here.
