# Ordered paths and conditional identity

**REJECT the specified positive ordered-path rule as a current acquisition source.** It was possible to test a shared relation with meaningful power at a large effect. Main did not show the predicted direction. The reusable contribution is a way to isolate and measure within-group identity information on the legal five-set space.

## Why this representation was worth testing

Earlier centered co-occurrence sums discard the order of historical contacts. Two histories can have the same incidence counts and aggregated graph, yet a path from i through j to k may run forward in one history and backward in the other. Summing historical graphs makes these paths indistinguishable. A time-ordered product distinguishes them. This is a shared rule on roles. It never estimates a propensity for every pair.

The [published design](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/336c2b13635354c7ea2e208f96f84e0788684ecc/experiments/E0049/frontier_plan.md) preceded implementation, simulation and the new historical replay. It followed exposure to other results and the historical ledger. The exercise is discovery. Branch comparisons, prior registry and contribution reviews, and searches for commutator, antisymmetric, time reversal and orbit found no equivalent in the reviewed HEPS work. This is not a claim of global scientific novelty.

## Mathematical construction

For binary draw vector x form a centered symmetric matrix B with zero diagonal and Bᵢⱼ = 588xᵢxⱼ − 49(xᵢ+xⱼ) + 5 otherwise. This scales E0043's kernel. Its off-diagonal row sum is zero whether xᵢ is zero or one. For target t, exclude both the target and the latest anchor from the historical product. Compute

    C = Σ_{r<s<t−1} (B_s B_r − B_r B_s),      score = C x_(t−1).

C is skew-symmetric, annihilates constants, flips sign on reversing the older history and transforms by conjugation under relabelling. Thus scores sum to zero over all labels and also over anchor labels because xᵀCx=0. The scoring operation cannot simply raise every latest winner together. It can redistribute preference among them or among outsiders. This does not imply statistical independence from older features. Equal score ties use the fixed priority as a mark. The unmarked score is equivariant, while tie priority must move with labels to preserve equivariance.

The E0042 adaptive density is a mixture of two normalized product laws. Their item weights are 1+rᵢ/10 and (1+rᵢ/10)×.8^gᵢ, where r is the preceding five-draw frequency and g marks membership in the incumbent top 13. Within a common (r,g) cell each component is invariant to every label swap. Form disjoint extreme pairs within those cells using only past scores. Discard equal scores. One draw supplies only one outcome set.

### Conditional factorization

Fix the history and partition all legal outcomes into orbits under the disjoint pair swaps. Within an orbit each pair has a fixed occupancy 0, 1 or 2 and all unpaired labels are fixed. If m pairs split, exactly 2^m orientations are possible. Each has the same probability under any swap-invariant base Q, including uniform and the adaptive comparator. Thus the m sign bits are independent fair coins **conditional on this orbit and the past**. Occupancies are neither independent nor additional signs. This is the precise assumption enabling pooling beyond exact twins. It is stronger than equal marginal inclusion alone.

Let w be the number of high-member wins. Define Qₚ(W) = Q(W)(2p)^w[2(1−p)]^(m−w). Summing over orientations preserves each orbit's mass since (p+1−p)^m=1. Therefore this is a full-support normalized law for 0<p<1. Its incremental KL from Q is E_Q[m] d(p||.5), because orbit masses stay fixed. For one pair the high label gains (p−.5)Pr_Q(split) inclusion, the low loses exactly that. Under uniform this is ±.01837 at .60. For noninvariant bases, including general F3 mixtures, fair signs cannot be assumed. Condition on their actual orbit probabilities or renormalize the likelihood tilt separately in each orbit, which contains at most 32 orientations.

This argument extends to any predictable disjoint swap construction. Under a common p model each next revealed batch has conditionally IID signs given its occupancy. One can extend an unfinished stream with independent coins for a conservative fixed-count test that never rejects on noncompletion. Do not condition on a future total number of splits, which could depend on earlier signs. The ordered first 162 signs are the predeclared test. Full-field loss uses every target.

## Synthetic gate, then historical outcome

Each synthetic update begins with a fresh uniform set. Reorient its split pairs according to the planted p, recompute state and repeat. This samples exactly from the orbit-preserving alternative on top of uniform. It assumes a stable effect along this particular path direction. It does not simulate the physical lottery. The implementation uses vectorized rounding at 14 decimals for synthetic priorities and the repository scalar rounding convention on actual history. The invariant-sign proof holds for either predictable pairing.

| Planted p | Completed / 2,000 | Passed / 2,000 | Oracle bits per next row | Learned bits ± MCSE |
|---|---:|---:|---:|---:|
| .50 | 2,000 | 94 (4.70%) | 0 | −.01007 ± .00033 |
| .55 | 2,000 | 707 (35.35%) | .03137 | .02037 ± .00035 |
| .60 | 2,000 | 1,657 (82.85%) | .12622 | .11233 ± .00040 |

The learner estimates one common p by the Beta(25,25) posterior mean after 58 rows and scores the independent next conditional distribution by integration. The primary test itself uses no fitted direction. The .60 alternative passed the fixed gate. At .55 the study would usually miss the effect. A .55 one-sided 80% test needs at least 620 split signs, ignoring model selection. That is about 155 targets at this observed density, conditional on stable incidence and a fresh rule. The earlier twin requirement of 1,053 reflects a different two-sided three-test design.

**Main result.** Rows 9–58 supplied 1,133 disjoint pair observations and 201 split pairs on 50 dates. The uniform predictable expectation summed to 208.10. In the first 162 splits, 73 high members won (45.06%). The planned threshold was 92. For calibration the one-sided upper tail under .50 is .9093. The lower tail under .60 is .0000862. A fixed-binomial reference interval is 37.25–53.06%. These are discovery diagnostics, not fresh confidence claims. The full 201 signs had 94 wins and 107 losses. The incremental log likelihood was 94 ln(1.2)+107 ln(.8) = **−6.73813 nats**, or −.13476 per target. Adaptive alone gained .69098 nats versus uniform over these 50 targets. The combined law lost **6.04715 nats** against uniform. All advancement conditions failed. No reversal search, secondary directional test, assembly or next slate.

This approach provides 201 comparisons versus 19 qualifying exact-twin comparisons on these dates. They answer different questions. The relaxed conditioning is justified specifically by invariance of the comparator, not by equality of all historical summaries. It cannot rehabilitate E0047. The sign may contain any omitted identity variation within those groups. A positive result would still require testing against richer controls.

## Literature and screening rationale

The linked studies motivate the tools. None offers evidence for a lottery effect. The rankings in frontier_plan.md are research judgments. The methods below were screened, not all fitted.

| Source | Transfer to HEPS and reason to limit it |
|---|---|
| [Benson, Gleich & Leskovec, Science 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5133458/) and [Allen, Moore & Hébert-Dufresne, PRL 2024](https://doi.org/10.1103/PhysRevLett.132.077402) | Higher-order motifs retain relationships. Commutators isolate chronology discarded by aggregation. We combined these with conditional orientation tests. IID histories still produce many nonzero paths. |
| [Fasy et al., confidence sets for persistence diagrams](https://arxiv.org/abs/1303.7117) | Random complexes can have persistent features. A filtration, noise model and mapping to a future set must be specified. Searching scales across 58 snapshots is hard to calibrate. |
| [Williams & Beer, information decomposition](https://arxiv.org/abs/1004.2515) | Joint sources can contain information absent individually. A fixed conditional contrast is more defensible here than empirical multivariate entropy tables. IID future information is zero even if the history contains elaborate motifs. |
| [Willems, Shtarkov & Tjalkens, context-tree weighting](https://www.cs.cmu.edu/~aarti/Class/10704_Fall16/CTW.pdf) | Predictive coding pools contexts. A six-symbol overlap sequence already has 36 length-two contexts and 216 length-three contexts for only 57 transitions. Under IID the overlap law is fixed and nonuniform. |
| [Schneidman et al., Nature 2006](https://www.nature.com/articles/nature04701) | Maximum-entropy interactions can matter collectively in other systems. A fixed-cardinality null already induces negative correlations here. Free Ising parameters are unsupported. |
| [Miller & Harrison, JMLR 2014](https://www.jmlr.org/papers/v15/miller14a.html) | Adaptive mixture complexity does not automatically recover the true component count. Do not interpret latent clusters of draws as identified regimes. |
| [Rissanen, Automatica 1978](https://doi.org/10.1016/0005-1098(78)90005-5) | Count all model choices in predictive coding. Under IID the expected log gain of a normalized predictable code is nonpositive. |
| [Usman et al., PyCBC](https://arxiv.org/abs/1508.02357) | Match a known weak template against a calibrated background. Here the lack of a physical template makes searching a bank of motifs expensive. Fix just one before testing. |
| [Zaheer et al., Deep Sets, 2017](https://proceedings.neurips.cc/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html) | Share a relation under relabelling. Use a deterministic equivariant function before contemplating a learned network. Augmented permutations do not generate new outcomes. |
| [Johnstone, Annals of Statistics 2001](https://doi.org/10.1214/aos/1009210544) | A large sample eigenvalue can arise from noise. The constrained sparse indicators are not Gaussian Wishart data. Calibrate any frozen spectral statistic by exact legal-set simulation. |
| [Pérez-Ortiz et al., e-statistics and group invariance](https://arxiv.org/abs/2208.07610) and [Ramdas et al., safe anytime-valid inference](https://arxiv.org/abs/2210.01948) | Grounding for invariant tests and predictable evidence accounting. The specific disjoint-pair overlay and its proofs here are a HEPS application. |
| [Polyanskiy, information-theoretic methods](https://people.lids.mit.edu/yp/homepage/sdpi_course.shtml) and [Gottlieb, incidence matrix rank](https://www.math.purdue.edu/~gottlieb/Bibliography/5.pdf) | Data processing underlies the power and acquisition bounds. Inclusion-matrix rank separates pure interactions from aliases on the legal slice. |
