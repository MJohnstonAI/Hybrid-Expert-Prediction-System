# E0048 Decision — Identity-Information Frontier, Learnability and Anytime-Valid Identity Test

**Date:** 2026-12-17 · **Protocol:** `9dca394` (frozen before any fit) · **Implementation:** `2dcd58f`
**Evidence:** Main `REJECT`, XTRA `REJECT` under frozen rule §10. Scope: static, memory and union identity classes as *current acquisition sources* at n = 57.
**Architecture status:** `experimental` (methodology only). **Authority:** none. No change to K, membership, lines, PowerBall or any frozen slate, including the 2026-12-18 freeze.

## Component decisions

| Component | Decision |
|---|---|
| T1: exact distribution-free acquisition null | **Accept as methodology.** Verified by test and by IID simulation. |
| T2: acquisition–information frontier | **Accept as methodology.** Exact; optimality tested. |
| T3: composition carries zero identity information | **Accept as methodology.** Algebraic; tested. |
| Static-order theorem: Bayes static basket = cumulative-frequency basket | **Accept as methodology.** Proved; tested; held in all 20 learnability cells. |
| F3 union BMA field (static + 10-lag memory) | **REJECT** as an acquisition source. e = 0.974 (Main), 0.857 (XTRA). |
| F1 static and F2 memory ablations | **REJECT.** e = 0.918 / 1.035 (Main), 0.797 / 0.975 (XTRA). |
| Prequential e-process gate | **Recommend** as the prospective gate for any HEPS field (experimental). |

## 1. What was found

### 1.1 Information gate (primary)

The F3 likelihood ratio against the exact uniform legal-line law over 52 targets is **0.974** for Main and **0.857** for XTRA. Both are far below the anytime-valid threshold of 20, and both are below 1. The Bayes-regularized learners of the static and memory classes extracted nothing.

Per component (cumulative log LR):

- **Main:** the best component gave +0.31 nats (LR 1.36). Wide static priors lost up to −2.3 nats.
- **XTRA:** the best component gave +0.07 nats.
- **Final F3 posterior mass on uniform:** 0.50 (Main) and 0.62 (XTRA).

### 1.2 Acquisition, K13 Main, 52 targets

The uniform expectation is 67.6 winners; the exact null has sd 6.78, 95th percentile 79 and 99th percentile 84.

| Arm | Retained | Neutral | Exact p (neutral) | ≤1 | 3+ | 4+ | 5 | Δloss nats [95% CI] | e |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| F3 (E0048) | 79 | 78.50 | 0.055 | 28 | 8 | 0 | 0 | +0.0005 [−0.0081, +0.0091] | 0.97 |
| F1 static | 64 | 63.80 | 0.73 | 35 | 3 | 0 | 0 | +0.0017 | 0.92 |
| F2 memory | 70 | 72.33 | 0.23 | 29 | 6 | 0 | 0 | −0.0007 | 1.04 |
| E0039 (imported) | 80 | 79.71 | 0.041 | 27 | 8 | 1 | 0 | −0.0036 [−0.034, +0.028] | 1.20 |
| Adaptive (imported) | 78 | 73.73 | 0.19 | 29 | 10 | 1 | 0 | −0.0070 | 1.44 |
| RECENT5 (imported) | 65 | 69.99 | 0.39 | 34 | 5 | 2 | 1 | +0.0012 | 0.94 |
| Frequency (imported) | 66 | 66.58 | 0.56 | 34 | 1 | 0 | 0 | +0.0136 | 0.49 |
| **Seeded uniform (imported)** | **84** | 67.60 | — | 22 | 9 | 2 | 0 | 0 | 1.00 |

- **No field explains its own hits.** F3's own field expected 68.95 hits and it retained 79. E0039's field expected 69.35 and it retained 80. A random seeded basket retained 84.
- **The ~80 benchmark is reachable without information.** F3 matches E0039's acquisition total with a field whose proper score is indistinguishable from uniform. The "~80/260" benchmark is therefore attainable without any identity information. It is ordinary hypergeometric variation, which is visible once the null is exact (T1). Using the best of many arms as a benchmark inflates it further; see the IID calibration in §1.6.
- **Pairwise contrasts are noise.** All paired loss contrasts include zero. F3 versus F1 shows +14.7 hits with a per-draw CI excluding zero, but with no loss improvement. Under the doctrine's proper-score-first rule that is recall without information. It is also one of 16 paired contrasts (32 paired metrics).
- **Tie sensitivity:** F3 ranged 77–79 across 8 alternate seeds. F3 tied on only 3 dates; F1 tied on 45.
- **Secondary K (F3, descriptive):** K7 41.3 vs 36.4 expected (p 0.17); K10 60.0 vs 52.0 (p 0.11); K14 80.0 vs 72.8 (p 0.17, 1.0 expected 4+ draw); K20 108.5 vs 104.0 (p 0.28).

**XTRA:** F3 retained 62 (neutral 62.0, p 0.82) and the loss delta was +0.0030. No arm showed any signal.

### 1.3 Composition versus identity (priority hypothesis)

I decomposed F3's log score inside E0039's own 13-groups:

- composition: +0.0016 bits/target;
- **identity: −0.0024 bits/target** (95% CI −0.0101 to +0.0074; cumulative identity LR **0.92**).

Inside the RECENT5 groups the identity LR is 0.90 for Main and 0.87 for XTRA. A class-complete learner of individual propensities and of 10-lag self-memory therefore adds **no** identity information beyond group counts. T3 shows why a group-count field could not have done so: if a law depends only on group counts, then `P(W|R)` is uniform within groups, and its baskets differ only in seat counts per group.

**E0045 composition bound.** Suppose E0045's Main composition gain of 0.0057 bits/draw were the true KL. Even then, T2 caps the K13 gain at **4.4 winners per 52 targets**.

### 1.4 Exchangeability battery (200,000 exact IID histories)

| Lane | Count dispersion p | Lag-overlap omnibus p (lags 1–10) | Largest lag z |
|---|---:|---:|---|
| Main | 0.28 | 0.23 | +2.24 at lag 4 |
| XTRA | 0.80 | 0.34 | −3.02 at lag 5 |

The XTRA lag-5 value is one of 20 lag z-values computed, and the omnibus test is not significant.

**Static-heterogeneity Bayes factors** stay at or below 1.11 for Main and at or below 1 for XTRA. However, the posterior 95% upper bound on the per-coordinate inclusion spread is **σ_π ≈ 0.030 (Main) and 0.022 (XTRA)**.

**Identifiability result:**

- For Main, the marginal likelihood is flat up to σ_π ≈ 0.023 (log BF ≥ −0.22). It falls to −1.05 at σ_π = 0.030 (BF ≈ 0.35).
- Under a flat prior on τ ≤ 0.4, P(σ_π ≥ 0.02) is 0.26 for Main and 0.07 for XTRA.

So 57 draws cannot distinguish a fair lottery from one whose inclusion probabilities spread by about ±0.02–0.03 around 0.10. The absence of evidence is a sample-size fact, not proof of fairness. XTRA disfavours the upper end more firmly (BF ≈ 0.03 at σ_π = 0.03).

### 1.5 Learnability (static class, exact expected values, 100 repetitions per cell)

| σ_π | Oracle K13 lift/draw | Learner at n=57 | n=104 | n=260 | n=520 | n=1040 | Oracle KL (nats/draw) | Learner log gain at n=57 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.005 | 0.081 | 0.009 | 0.012 | 0.021 | 0.029 | 0.036 | 0.0066 | +0.0001 |
| 0.010 | 0.163 | 0.041 | 0.056 | 0.072 | 0.103 | 0.123 | 0.0266 | +0.0017 |
| 0.020 | 0.336 | 0.147 | 0.191 | 0.244 | 0.284 | 0.304 | 0.1043 | +0.0207 |
| 0.030 *(post-freeze descriptive addendum)* | 0.513 | 0.313 | 0.361 | — | — | — | — | +0.0864 |

At n = 57 a learner told the true heterogeneity scale recovers only 11–61% of the oracle's lift, rising with σ_π.

The σ_π = 0.03 row was added after the freeze because the Main posterior bound exceeded the frozen grid. The frozen rule's clamped value (0.147) is what entered the decision; the rule's outcome does not depend on it, because e < 1. At σ_π = 0.03, n = 57, the learner's K13 four-plus rate would be 3.1%. Its basket is exactly the cumulative-frequency basket (static-order theorem). In K13 four-plus terms, at σ_π = 0.01 the learner reaches 1.48% against the uniform 1.31% (oracle 2.11%).

**Static-order theorem (proved and tested):** under any exchangeable prior, the MAP static field ranks coordinates exactly by cumulative count. Shrinkage, hierarchical priors or MDL change *calibration* but never *which numbers are selected*. Every static-class acquisition rule is therefore the frequency basket. HEPS's frequency arm retained 66/260.

### 1.6 IID calibration of the whole pipeline

I ran 100 simulated IID histories of 57 draws, rerunning the complete F1/F2/F3/baseline pipeline on each (seed 48041).

| Arm | Mean neutral K13 total (sd) | Max | Share ≥ 80 | Mean e | Share e ≥ 20 |
|---|---:|---:|---:|---:|---:|
| F3 | 67.94 (7.10) | 90.5 | 5% | 0.94 | 0% |
| F2 | 68.13 (6.06) | 86.2 | 3% | 1.01 | 0% |
| F1 | 67.70 (6.73) | 87.1 | 2% | 0.90 | 0% |
| Best of the five E0048 arms | — | — | **7%** | — | — |

- **The pipeline is unbiased under the null.** The mean hits equal the exact 67.6, and no history produced e ≥ 20, as Ville's inequality requires.
- **≥ 80 is common under IID.** A total of 80 occurs in 5% of IID histories for F3 alone, and in 7% for the best of only five correlated arms. HEPS has run far more than five arms against these dates.
- **Main F3's 79 is typical.** It sits exactly where IID histories put it.
- **The nine seeded random K13 paths (seeds 48100–48108)** ranged 50–79 on Main and 54–76 on XTRA. The imported seeded uniform reached 84.

## 2. Exact frontier: the information price of acquisition (T2)

Each row gives the maximum any law can reach at a given KL budget per draw. Uniform values for K13 are E[H] = 1.30, P(4+) = 1.309%, P(5) = 0.061%. The 20-line slate's uniform 4+ rate is 4520/2,118,760 = 0.213%.

| KL budget D (nats/draw) | K13 max E[H] lift | K13 max P(4+) | K13 max P(5) | 20-line slate max P(any 4+) |
|---:|---:|---:|---:|---:|
| 0.001 | +0.042 | 1.85% | 0.20% | 0.45% |
| 0.005 | +0.095 | 2.60% | 0.44% | 0.82% |
| 0.010 | +0.134 | 3.21% | 0.67% | 1.15% |
| 0.0576 (an oracle expecting e = 20 in 52 draws) | +0.326 | 6.74% | 2.19% | 3.21% |

**Information prices of HEPS claims (minimum true KL implied):**

- E0039's realized +12.4 winners requires ≥ 0.031 nats/draw. That is 9× its realized log-score gain (0.0036), and its own field predicted only +1.75 winners.
- The seeded uniform basket's 84 would require ≥ 0.054 nats/draw. It is a random basket.

## 3. Interpretation

The acquisition bottleneck is informational, not architectural.

- **On the current evidence,** no HEPS field, including the class-complete Bayes learners here, carries proper-score information distinguishable from the IID law. Under IID no basket rule can beat K/10 in expectation (T1). Observed K13 totals of 78–84 over 52 targets sit at the null's 93rd–99th percentile, and the best of many correlated arms routinely lands there.
- **What an unexcluded bias could still be worth.** The data do not exclude a static bias of σ_π ≈ 0.02–0.03.
  - At σ_π = 0.02, an optimistic learner would gain about 0.15 winners per draw, with a K13 four-plus rate of about 2.0% against 1.31%.
  - At Main's upper bound, σ_π = 0.03, the gain would be about 0.31 per draw, the four-plus rate 3.1%, and the log gain +0.086 nats per draw. That would matter.
  - By the static-order theorem, the learner in question *is* the cumulative-frequency basket. On these dates it retained 64–66 on Main.

  The data weakly disfavour that end (BF ≈ 0.35 Main, ≈ 0.03 XTRA) but cannot exclude it. **It is testable prospectively.** If σ_π ≈ 0.03 were true, the frozen F1/F3 e-process would grow by roughly 0.09–0.12 nats per draw and would be expected to cross 20 within about 30–40 further draws (roughly four months). If it does not, the bound tightens.
- **Assembly is not the lever.** It already sits at the uniform ceiling (E0044). The frontier shows that no reallocation of an uninformative field can move four-plus rates.

## 4. Failure modes and limits

- Discovery-only. Outcomes were known, and the design followed a reading of aggregate HEPS totals (disclosed in protocol §11).
- The model classes are linear in identity and self-memory (10 lags). Cross-coordinate memory (pairs) was excluded on purpose (E0038/E0041 territory) and is not tested here.
- The Laplace evidence and plug-in predictives are approximations. They affect power, not the validity of the e-process, which needs only predictable normalized laws.
- σ_π upper bounds depend on a uniform prior on τ ∈ [0, 0.4]. The learnability at σ = 0.03 is a post-freeze descriptive addendum (`learnability_addendum_post_freeze_descriptive`) and does not enter the rule.
- Learnability covers the static class only, with Gaussian heterogeneity.
- E0030 has no per-draw artifact on these targets, so it was not compared draw by draw.
- XTRA retains qualified provenance (pending official verification). The draws mix methods and machines, so no equipment claim is made.

## 5. What would change this decision

1. **Prospective e-process (decisive and cheap).** Freeze F3 (`walkforward.py` at `2dcd58f`) and continue its likelihood ratio against uniform on each new draw, for each lane separately, with no retuning. An e-value ≥ 20 at any time rejects IID for the union identity class at α = 0.05, anytime-valid (Ville's inequality). Apply the same running ratio to E0039 and adaptive using their own frozen line probabilities. It replaces hit counting as the promotion gate.
2. **New information, not new transforms.** The frontier and learnability results show which data could change the picture:
   - (a) **Covariate-informed identity priors**, such as certified ball mass or diameter per ball set, published by the operator. These collapse 49 free propensities into O(1) slopes and change learnability by orders of magnitude.
   - (b) **Advance, timestamped machine and ball-set assignment** (the E0046 gate).
   - (c) **Physical extraction order**, which HEPS does not store; the Main ledger is sorted.

   Without new data of this kind, further identity transforms at n ≈ 57–100 cannot clear the frontier.
3. **Horizon arithmetic.** An oracle needs about `log(20)/D` draws to expect e = 20. That is ~1,760 draws at σ_π = 0.0025 and ~110 draws at σ_π = 0.01. A real learner needs several times more. Reassess after 104 further draws, about one year.
