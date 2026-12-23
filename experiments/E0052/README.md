# E0052 | Reproducing the two historical partner tests

Read the [decision and handover](decision.md) first. The [original protocol](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/c145d7f2510db143977da2ed9488dab2593fe334/experiments/E0052/protocol.md) preceded the new calculations. The [raw-count audit](null_note.md) is an additional diagnostic motivated by the observed totals. It cannot overturn a failed primary screen. All research is retrospective. In the formulas below, reference means the 7/7/6 probability blend. B in the results table denotes the second test.

## Provenance and reproduction

The [canonical Main ledger](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/a18598aefb6060eb7065eed89c73da14a47659d2/data/draw_history.jsonl) stops on 15 December 2026. main.csv is a projection onto the date and five Main values from [E0051](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/pull/18) with the two working observations [18 December](https://www.powerball.net/southafrica/results/2026-12-18) and [22 December](https://www.powerball.net/southafrica/results/2026-12-22). No canonical edit. fields.py and geometry.py follow E0051, catalogue.py follows [E0050](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/pull/17). [PR 16](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/pull/16) contains the earlier single-hole geometry investigation.

Use Python 3.12, NumPy 2.3.5, and g++ with C++17 on Linux. Run `sh run.sh` from this directory. Optionally run `node test_explorer.cjs` after building. The code uses no network or browser service. It regenerates the large intermediate tables reference_runs.csv and verify_edges.csv, both witness inventories and the offline HTML explorer. Changes in C++ standard library random sampling or floating point can affect the exact simulation streams or byte hashes. No pre-draw archive is modified.

Two independent runs on the same platform matched all 15 CSVs byte for byte. Seven numerical and geometry tests passed. Separate C++ enumeration checked all 2,117 observed pair-date identities. The JavaScript controls, highlights and results were exercised with a minimal DOM on all 2,413 listings. A local browser executable was unavailable, so visual layout was not verified. The explorer shows one witness per flagged number or pair. It opens on a known 22 December example. The initial example and the display filter have no effect on scoring.

## What is controlled

**Partner-only comparator P.** Every product component in the HEPS probability blend is exchangeable inside each E0051 block. Given its selected count, all subsets inside a block are equally probable. Reweight each selected linked label by an odds factor r. For a block of n labels containing m flagged, the normalizer given k selected is

    Z(k) = sum_j C(m,j) C(n−m,k−j) r^j / C(n,k).

A realized subset with j flags receives likelihood ratio r^j / Z(k). Conditional ratios multiply across blocks. The implementation multiplies Z(k−1)/Z(k) successively, with Z(0)=1. The two signs use r in {1.5, 1/1.5}. Their prior weights start equal and update only after each realized five-set. Reproduced the E0051 P log gain over uniform of 0.7310837274 nats.

**A.** The refined classes are subsets of the P blocks with identical link status. Noncompeting labels, including those outside the eligible pool, are untouched. The same conditional formula applies. A geometric support ties an anchor and the open number to one actual historical row. General convergence and number of distinct partners are controlled as declared. No inferred physical draw order. Given the realized class occupancies, the expected flags are the sum of k m/n across competing classes. The expectation is a diagnostic. Candidate count was unknown at forecast time.

**B.** For a legal five-set w, denote the numbers of eligible labels, historical pairs, geometric pairs and joint pairs by k, h, g and i. Build control C as the online mixture of nine P-based normalized count tilts in h and g given k. The signed challengers have density

    Q(w) = C(w) exp(s log(1.5) i + sum of offsets on w) / Z(k,h,g).

Z is the conditional mean of the exponential term under C in its cell. It preserves every cell mass exactly in real arithmetic. The 50 offsets enforce Q(label present)=C(label present) for each label. Their parameterization need not be unique. We require the probability constraints to hold. Multiplicative scaling converged for both signs on every date. Independent checks found maximum marginal error below 2.0e−10 and maximum joint-cell mass difference below 3.7e−13. The signed mixture inherits both properties. The 1.5 is a statistical tilt before offset correction. It is not a claim of a 50% increase in pair probability.

All 2,118,760 legal five-sets have positive mass and are evaluated before reveal on each date. hashes in seals.csv cover the two sign priors and six full distributions. Hashes document a reproducible replay, not historical timestamps. The signed log-gain increments sum to the log mean of the two cumulative signed likelihood ratios. Counts of label occurrences, pair opportunities, masks and simulated repetitions never multiply the number of real draws.

## Calibration and limits

For each arm independently sample one complete five-set per date under the frozen control or signed alternative. The learner updates only its sign probabilities between simulated targets. All external state and geometric histories remain fixed to the measured sequence of designs. These simulated paths test sensitivity of the conditional method. The unconditional pair-count simulation separately rebuilds geometry from fresh histories. See [raw-count note](null_note.md).

For fixed designs the total KL divergence of the planted product law from its control is the sum over the date-specific KL values. Each is evaluated over the exact support. For any event of rejection, the data processing inequality implies

    KL(alternative || control) ≥ p log(p/a) + (1−p) log((1−p)/(1−a))

where p is power and a is test size. For p = 0.8 and a ≤ 0.025 the necessary information is at least 2.455765 nats. Measured divergences range from 0.42937 to 0.45098 across four specified alternatives. Inverting the inequality gives bounds.csv. The estimate of necessary scored dates is ceil(51 × 2.455765 / measured divergence). The linear scaling assumption can fail as grids change or links saturate. This result is conditional on the chosen distributions, and it is independent of whether the mechanism exists in the actual game. Nothing rules out zero historical predictive information.

## Outputs

- recent.csv gives the 15 November–December dates with matched and raw counts. direct.csv and pairs.csv give the 51-date detail. given_counts_expected conditions on the realized k, h and g. expected_C is the unconditional pre-reveal expectation under C.
- scores.csv and comparison.csv give full-set log ratios to uniform and mean log losses. The A and B deltas compare to P and C respectively. Signed component scores are diagnostics. contrasts.csv includes the drop-one-increment sensitivity without retraining.
- single_witnesses.csv and pair_witnesses.csv record the first deterministic supporting formation for each flag. Row and rank indices start at one. The last coordinate in each triple of the pair file indicates a lit support. All occurrences are derived from rows strictly before both anchors.
- power.csv contains fixed-design endpoint crossings and Monte Carlo uncertainty. bounds.csv contains theoretical sensitivity limits. raw_null.csv reports inclusive upper-tail comparisons. Simulation and decision criteria apply only to the declared rules.
