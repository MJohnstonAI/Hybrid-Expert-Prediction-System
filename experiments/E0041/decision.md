# E0041 · Main combination-shape replay

**Decision:** `INSUFFICIENT_EVIDENCE`. **Architecture status:** experimental. The specified model failed the comparison required for further use. It has zero slate or acquisition authority.

Each unordered Main line was scored before updating the histogram with that draw. The 49 targets ran from 19 June through 4 December 2026. The numbers in the final column are paired mean model-minus-comparator losses. A negative value favors the circle model.

| Field | Mean exact-line log loss (nats) | Circle minus field |
| --- | ---: | ---: |
| Circle pair distances | 14.566497 | 0 |
| Uniform | 14.566342 | +0.000155 |
| Five-draw recency | 14.562278 | +0.004219 |
| E0030 incumbent | 14.566615 | −0.000118 |
| Cumulative frequency | 14.581938 | −0.015441 |
| Same algorithm on one shuffled labeling | 14.560282 | +0.006215 |

The descriptive 95% paired block-bootstrap interval is [−0.01677, +0.01563] nats against uniform and [−0.03771, +0.04634] against recency. Both include zero. A single arbitrary relabeling outscored the numerical circle. That control checks how easily a favorable descriptive result can arise from the choice of geometry. Adopting the shuffled labeling would be post-hoc selection. The experiment scored historical outcomes with known results, with zero prospective targets. The Main series mixes known and unknown mechanisms.

**Interpretation.** There is a useful distinction for HEPS: a model can rank full lines differently while every number has an identical individual probability. Such an effect would be invisible to expected K13 hits. The proper score tests the full combination hypothesis directly. The present numerical spacing rule supplies no demonstrated predictive advantage.

**What portfolio geometry can deliver.** As a separate arithmetic comparison at the three-line Main budget, every line covers 226 results with at least four matches: the exact line plus 5 × 45 one-number replacements. Three lines that share at most two numbers pairwise have disjoint coverage, so the chance of at least one four-plus Main match under uniform is 678/2,118,760 = 0.03199985%. For three distinct lines chosen uniformly at random, the corresponding chance is 1 − C(2,118,760 − 226, 3)/C(2,118,760, 3) = 0.03199645%. The difference is 0.00000340 percentage points. Both cover exactly three five-match outcomes. This control measures exposure alone and assigns no predictive credit to E0041. [Earlier HEPS coverage experiment](../E0040/decision.md)

**Verification.** The ratio of learned to uniform line probability is the mean, over the ten pairs of the line, of the learned distance probability divided by its fair-game probability. On circles of 8, 9 and 10 labels, exhaustive enumeration matched direct pair-then-completion probabilities for every legal five-set, recovered uniformity with an empty history, and gave total mass 1 with every coordinate's inclusion equal to 5 divided by the circle size. Reproduce the 50-label replay with `python experiments/E0041/replay.py`. [Design](protocol.md)

For the 4 December target, independent enumeration using the 53 preceding draws also summed the actual 2,118,760 legal line probabilities to 1. The largest absolute difference from 0.10 across all 50 inclusion probabilities was below 6 × 10⁻¹⁵, and the direct winning-line probability agreed with the replay formula.
