# E0050 | Mathematical and audit notes

The [first research commit](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/880ed1803a15ca761d710f890575303c4984a60c/experiments/E0050/protocol.md) fixed the primary rule before its implementation. [The supplementary specification](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/7f84aa5365a0012e77547338529ef24f3089fc6b/experiments/E0050/extension.md) followed the first scores and preceded the long L, position-swap and diagonal diagnostics. The diamond discovery preceded both. These commits document workflow. They cannot create prospective evidence.

## Provenance

The [main baseline](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/tree/a18598aefb6060eb7065eed89c73da14a47659d2) had 57 Main observations, from 2 June through 15 December 2026. The [18 December working observation](https://www.powerball.net/southafrica/results/2026-12-18) completes history.csv. The separate [22 December outcome](https://www.powerball.net/southafrica/results/2026-12-22) is supplied by history() for illustration only. No earlier data or other game enters. The original discovery_cells.csv records the twelve diamond witnesses from the earlier draw-1783 investigation. The preceding contribution is [PR 16](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/pull/16). Inputs for comparator fields are the 350 rows in benchmarks.csv from its synergy/comparators.csv, filtered to rows 9–58 and the seven stated arms. F3 is the Main E0048 identity field, adaptive is E0042. Comparison uses archived log probability ratios to uniform and tie averages on matching dates. These are discovery benchmarks. E0049 tested ordered historical paths on a separate branch. This study uses relative positions and missing pairs. No scientific priority claim.

## Conditional law and control

Let L be the union of the preceding two draws, n = 50 − |L| the outsiders and k the number selected outside L. Both laws preserve the exact hypergeometric mass C(n,k) C(50−n,5−k) / C(50,5) and uniform choice within the lit subset. Each motif yields a simple graph G on outsiders with m edges, degrees d_i. Let h be the number of completed edges in a five-set, and D the sum of degrees of its k outsider members. If k<2 or m=0 the ratios are one.

### Full-set law

The conditional probability of a k-subset under a planted pair is h / [m C(n−2,k−2)]. Its ratio to uniform is h C(n,2) / [m C(k,2)]. The mixture ratio at strength w is

    R = 1 + w [ h C(n,2)/(m C(k,2)) − 1 ].

The expected h under this uniform condition is m C(k,2)/C(n,2). This identity gives exact normalization on all legal sets, including unselected sets. Zero pair hits reduce probability without ever erasing a legal result.

### Additive control

A forced pair contains i with probability d_i/m. If it misses i then the other k−2 slots include i with probability (k−2)/(n−2). Its excess inclusion over k/n is therefore

    δ_i = (n−k)/(n−2) [d_i/m − 2/n].

The indicator covariance under uniform fixed-size sampling has diagonal k(n−k)/n² and common off-diagonal −k(n−k)/[n²(n−1)]. On sum-zero directions its eigenvalue is k(n−k)/[n(n−1)]. Since the δ_i sum to zero, dividing by that eigenvalue supplies the additive projection coefficients. The resulting density ratio is

    A = 1 + w (n−1)/(n−2) [ n D/(k m) − 2 ].

The uniform mean of D is 2mk/n. Thus A is normalized and gives the same conditional and unconditional one-number probabilities as R. At n≥40 and w≤.25, A is at least 1−.5×39/38 > .48. R−A is orthogonal to constants and individual hit indicators under uniform given k. A can still have dependence from fixed-size sampling. This is a precise comparison against an additive law, not a proof about every conceivable pair representation. Identical marginals force the same ranking for expected basket hit count. The four-plus tail can differ.

### Learning and comparison

Each of the 52 types has three strengths, prior weight 1/156. With weights q before reveal, the exact mixture ratio is Σ q R. After scoring, q becomes q R / Σ q R. The additive arm uses the same past-only q for each step but replaces R by A. It does not refit q on its own losses. This isolates the pairing term at a common allocation. The reset law always uses equal weights. The two blends take the arithmetic average of law probabilities with the incumbent. They are fully normalized. Joint log gains sum ln(ratio) over dates. The mixture gain equals log-mean-exp of the 156 complete path gains. The maximum requires separate calibration. The 50-row score is never multiplied by the number of placements.

### Extra checks

The single-blank fixed rule changes the conditional mass by .9 + .1 × h n/(m k) when m,k>0. L4 pools types M01, M03, M06, M12, M15 and M20. T4 pools M02, M13, M14 and M41. Repeated labels in a pattern are excluded. Rotating a time axis into a sorted-rank axis is a pooling assumption that may miss directional effects. A 3×3 family cannot measure arbitrary scales or long-range migration.

A proposed sorted cell (x,j) has exact uniform probability C(x−1,j−1) C(50−x,5−j)/C(50,5). To compute the union probability q of at least one exact match, start c[0]=1 and iterate x=1..50, then j=5..1, adding c[j−1] into c[j] only when (x,j) is unflagged. Each surviving increasing set is counted once. Then q=1−c[5]/C(50,5). Use ratio 2^I/(1+q). For the separate identity test, within each block of equal cumulative and last-five counts, condition on the number selected. With m flags in a block of n and k selected, X is hypergeometric. Multiply the uniform mass by 2^X/E[2^X] within each block. The actual k indexes a pre-defined conditional law. This prevents the overall history count from masquerading as a slot improvement.

## Calibration

The simulator draws fresh uniform rows by sampling five different labels and sorting them. Intact-row permutations keep the historical five-sets together and rebuild every past feature. Each planted replicate selects one type uniformly. After eight independent rows it draws a provisional uniform row to obtain the correct repeat composition. With probability w on eligible draws, retain its lit members, inject a uniform edge and fill the remaining slots uniformly without replacement. Every next feature depends on this updated history. The oracle metric estimates average conditional KL to uniform by simulation of actual oracle log scores. The learner metric is a sequential out-of-sample gain including parameter uncertainty and cold start. Simulation rates refer to a terminal threshold and are distinct from sequential crossing probabilities. The seed for each stream is 20261223 + 1000000 × scenario index + replicate index, with both indices zero-based.

Two post-score controls are explicitly retrospective. First, multiplicity.py counts every legal outcome containing four distinct endpoints from two edges of the same type and takes a set union over types. Second, calibrate.cpp reruns the same 14 supplementary comparisons on the original random histories. Its maximum is over ten geometric scores, two exact slot scores and two number-only scores. The upper-tail estimate is (1 + count ≥ observed)/(1 + replicates). It calibrates this bounded set under the specified complete null only. It does not undo earlier discovery or prove absence of weak signals.

## Reproduction record

- The clean rebuild reproduced all output CSVs, figure and HTML byte for byte on the tested platform. The optional raw runs are regenerated by run.sh. Scripts write only in this experiment directory.
- Nine automated tests passed. They check catalogue size, rank reflection, shape and extended arm equivalence, analytic normalization and marginal matching on tiny complete universes, exact rank-event counts by direct enumeration of all 2,118,760 lines, C++/Python agreement, posterior chronology, original diamond edges and simulation sizes.
- Node checked all 3,264 date-and-rule combinations and seven quick examples against Python counts. UI logic uses a minimal DOM stand-in. Visual browser rendering was not tested.
- daily.csv leaves comparator fields empty on 22 December. edges.csv and placement_flags.csv are opportunity ledgers with outcomes marked. swap_witnesses.csv keeps all source witnesses, whereas swap_dates.csv deduplicates proposed cells. opportunities.csv includes the predictable type weights and six score ratios per date and type. expected_hits in types.csv conditions on outsider counts. simulation.csv reports Monte Carlo standard errors for mean bits and Wilson intervals for pass rates. merge_passes counts the two likelihood gates only.
