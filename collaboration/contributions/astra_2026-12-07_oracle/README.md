# Can HEPS eliminate 1,267 lines without losing the winner?

**Decision, 7 December 2026.** The published Main MEPF benchmark reproduces at 70/1,380 oracle pools. A model designed to extract pair and triple information invisible to individual ball rankings retained 10/1,380. Its full-line probability scores also deteriorated. **Evidence classification for the new architecture: REJECT.** Architecture status is **experimental**. Retain the decomposition as an audit tool. The historical evidence supports keeping MEPF as a Main research comparator. It does not establish a prospective advantage or justify eliminating tickets.

## What reproduced

I reran PR #9's Node implementation and separately reconstructed its equal mixture and both previous leaders in Python. Each lane has 54 canonical draws through 4 December, with the first eight used for warmup. Each of 46 targets has two streams of 15 oracle pools. Every pool contains the five winning coordinates and eight uniform decoys. All methods enumerate 1,287 combinations and select exactly 20 using the same tie keys. The 30 replicates measure sensitivity to decoys around one historical outcome. [Pinned source and all eleven submitted arms](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/tree/9eb6ea23ccd77a65b25b7612536e6b0de6766fff/collaboration/contributions/chatgpt_2026-12-07_mepf)

| Exact winner in Top 20 | Main out of 1,380 | XTRA out of 1,380 |
|---|---:|---:|
| Uniform expectation | 21.45 (1.554%) | 21.45 (1.554%) |
| Uniform, realized shared random tie keys | 25 (1.81%) | 26 (1.88%) |
| Five-draw recency | 36 (2.61%) | 6 (0.43%) |
| Previous game-specific leader | 43 (3.12%) | **53 (3.84%)** |
| Equal MEPF | **70 (5.07%)** | 30 (2.17%) |
| Degree 1 only | 33 (2.39%) | 13 (0.94%) |
| Degrees 1+2 | 10 (0.72%) | 12 (0.87%) |
| Pure interactions, degrees 2+3 | 10 (0.72%) | 11 (0.80%) |
| Full direct ranking, degrees 1+2+3 | 10 (0.72%) | 6 (0.43%) |
| Progressive elimination, 200 → 100 → 20 | 12 (0.87%) | 18 (1.30%) |

The native replay matches every archived count, date, cutoff and interval. One floating-point value differs by 2.28 × 10⁻¹² nats, the XTRA spectral-family log loss. Independent NumPy eigendecomposition gave 69 Main and 31 XTRA MEPF hits. Substituting only the submitted spectral distance matrices into the Python implementation restored 70 and 30 and every target-level count. The affected dates were 30 June Main and 10 July XTRA. Both previous leaders reproduced on every date with either solver. Implementations intended for exact comparison should pin the spectral solver as well as the decoy and tie seeds. The earlier 17-arm executable and its complete results were absent from the submitted package. Its separate championship remains unverified.

Main MEPF retained 376, 240, 154 and 70 exact winners at budgets 200, 100, 50 and 20. This reproduces the reported 27.25% and 17.39% at the first two cutoffs. Its Top-20 hits occurred on only **10 of 46 dates**. Three dates contributed 45 of 70 hits. Omitting just the highest-hit date leaves 51/1,350, or 3.78%. The archived draw-block 95% interval for the +1.96 percentage-point difference over the previous Main leader spans −3.55 to +6.96 points. The eleven published arms and earlier seventeen-arm search used overlapping outcomes. The interval is descriptive and unadjusted for that search.

## What its probabilities actually say

Main MEPF assigned **2.125%** average probability to the selected 20. Their observed rate was **5.072%**. The paired date-block interval for observed minus assigned mass spans **−0.31 to +6.79 percentage points**. In XTRA, the corresponding rates were 2.144% assigned and 2.174% observed. A single historical hit rate would make a poor substitute for a probability forecast.

There is a provable ceiling. Within a pool of size N = 1,287, each family's average midrank percentile is ½, including ties. Jensen's inequality gives Σ 4ʳ ≥ 2N. Each numerator is at most 4, hence each family assigns at most 2/N to a line. Including the one-fifth uniform component reduces that to 1.8/N. **Any 20 lines can receive at most 36/1,287 = 2.7972% under the published model.** This bounds its stated probability. Higher realized survival is possible. Ranking and probability calibration can therefore be assessed separately without changing a single selected line.

The fair-lottery null has an exact interpretation here. For each winner W contained in K, the oracle has the same probability 1/C(45,8) of producing K given W. Under uniform draws, Bayes' rule gives each of the 1,287 candidates equal conditional probability. Geometric rarity or a cleverly chosen cascade alone cannot improve on 20/1,287 in expectation. For a different decoy mechanism the likelihood P(K given W, history) matters. Actual pre-draw HEPS baskets also have to acquire all five winners before the assembly model can succeed.

## What the interaction test isolated

For each candidate line, count how many coordinates it shares with each of the last five winning lines. Under the uniform full-space law these overlaps have a known hypergeometric distribution. Orthogonal polynomials of degrees 1, 2 and 3 isolate coordinate recurrence, pair recurrence after removing coordinate effects, and triple recurrence after removing coordinate and pair effects. A learned negative coefficient penalizes an overlap pattern. This tests whether whole-line history contains exclusion information that an individual ball ranking cannot express. Coefficients update once per actual draw using only earlier outcomes. The full-support field is positive and normalized across all C(50,5) = 2,118,760 lines. The restricted oracle probabilities follow by conditioning. [Frozen analytical choices](protocol.md) · [Mathematical background on the fixed-cardinality space](https://arxiv.org/abs/1406.0142)

The full-space enumeration verified the variance formula and marginal cancellations on a real prefix, with maximum absolute error below 7 × 10⁻¹⁵. The pair layer preserves all singleton probabilities on the full space. The triple layer also preserves every pair marginal there. Conditioning on a given K13 can introduce lower-order effects within that basket. Orthogonality removes a source of double counting. It cannot supply missing predictive information.

| Mean log loss minus uniform, nats (lower is better) | Main | XTRA |
|---|---:|---:|
| MEPF, conditional on oracle basket | −0.02945 | −0.02327 |
| Degree 1, oracle | +0.00252 | −0.00252 |
| Degrees 1+2, oracle | +0.00276 | −0.00233 |
| Pure degrees 2+3, oracle | +0.00274 | +0.00065 |
| Full challenger, oracle | +0.00525 | −0.00186 |
| Full challenger, entire legal space | +0.00541 | −0.00234 |

On Main the direct challenger lost 4.35 percentage points of Top-20 survival against MEPF (paired 95% block interval −7.83 to −1.45). Its mean oracle log loss increased by 0.03470 nats (+0.00190 to +0.06707). Both decoy streams gave five direct hits. The previous leaders supply ordinal scores only, so a proper-score comparison to those leaders would require declaring an additional probability model. The MEPF score is conditional on the oracle basket. Its within-basket rank transformation supplies no equivalent full-space score in this study.

**Progressive elimination.** Main retained the exact winner in 184/1,380 pools after the 200-line gate, 66/184 after the next gate, and 12/66 after the last. The first gate already fell below the uniform expectation of 200/1,287 (13.33% observed versus 15.54%). The cascade rescued four pools the direct ranking missed and lost two it would have retained. XTRA retained 267 → 112 → 18, rescuing twelve and losing zero. Even that final XTRA rate was below 1.554%. For the more forgiving objective of at least four main numbers on one selected line, direct ranking achieved 22.97% Main and 28.55% XTRA. MEPF achieved 39.20% and 36.88%. The exact uniformly sampled 20-line expectation is 47.92%, because 41 of the 1,287 lines overlap a given winner in at least four positions. Concentrated selections can trade coverage for exact-hit ranking.

**Conditional fifth number.** Revealing four true coordinates leaves nine completions. For a fixed field q, nucleus mass times conditional completion probability returns q(line) exactly. An independently estimated interaction component can change that field. Here adding degree 3 worsened held-out fifth-number log loss by 0.00153 nats on Main (paired interval +0.00048 to +0.00282) and 0.00036 on XTRA (−0.00152 to +0.00236). All five ways to withhold a number were scored for each pool and averaged within date. Seeing four winning numbers is a diagnostic privilege. This operator earned no elimination authority.

## How much information would the milestones require?

Let s be the true long-run probability of the chosen list containing the winner and u = 20/1,287. Collapse each outcome to hit or miss. The data-processing inequality gives E[KL(true conditional field || uniform)] ≥ d(s || u), with d binary relative entropy. The comparison uses the same history and basket distribution on both sides. The bound gives a **necessary** amount of departure from conditional uniformity. It supplies no predictor and assumes no particular model. [List decoding and data processing](https://arxiv.org/abs/1911.02436)

| Population survival goal | Minimum bits per draw given the oracle pool |
|---|---:|
| 5.0725% | 0.0367 |
| 10% | 0.1521 |
| 20% | 0.4977 |
| 95% | 5.4222 |
| 100% | 6.0079 |

The measured historical log-score gain estimates how one fitted field performed on this replay. It cannot establish the total information available about a future lottery. Under the fair null that available divergence is zero.

## A prospective test that could change the decision

Keep MEPF and the previous lane-specific leader as fixed comparators. For a future challenger, freeze its code, fitted state, and declared 20-line rule before the first new target. Freeze its actual K13 and 20 lines before each draw. Generate separate oracle diagnostics with independently randomized decoys after reveal, using a committed seed procedure and the already frozen scoring function. Score actual exact wins over all target draws, acquisition over all draws, and assembly conditional on five-number acquisition. Report the count of such eligible draws. Record the sum of the 20 forecast probabilities with each freeze and compare it with the outcome. Publish every date, including zeros.

An illustrative design targets a paired 4.93 percentage-point improvement (5.07% to 10%). The historical Main per-date standard deviation of MEPF minus previous leader is 0.183. With independent dates, 80% power and one-sided α = 0.025 per lane, a normal approximation gives 109 dates. A design of **150 future dates per lane** allows about 38% variance inflation. The true paired variance and serial dependence can differ substantially. This is a planning assumption for the oracle comparison. The much rarer end-to-end success requires separate power calculations. Evaluate once at the declared horizon, keep seeds and parameters fixed, and require improved exact survival plus improved proper score against a probabilistic comparator before promotion. Missing either criterion leaves the incumbent in place. The rejected challenger provides a negative control.

## Reproduce and inspect

From this checkout, use Python with NumPy and Node. Tested with Python 3.15, NumPy 2.5.4 and Node 24.12.0. No production dependencies change. The pinned PR #9 commit must be present in Git history. The independent runner checks both ledger prefixes against their archived Git blobs.

```powershell
$pkg = 'collaboration/contributions/astra_2026-12-07_oracle'
python -B "$pkg/verify.py" native
python -B "$pkg/verify.py" independent
python -B "$pkg/verify.py" bridge
python -B "$pkg/challenge.py"
python -B "$pkg/audit.py"
```

[Native archive differences](native_differences.json), [independent target counts](independent_targets.json), [spectral substitution check](spectral_bridge_targets.json), [challenger scorecards by date](challenge_targets.json), [paired intervals and ablations](summary.json), [calibration and information bounds](audit.json). Each hit or four-plus count in a target row is out of 30. Each stream count is out of 15 per date. Means give equal weight to each date. Paired intervals use 10,000 length-four circular draw-block resamples. The protocol was written before scoring the challenger on already known historical draws. This is discovery evidence.
