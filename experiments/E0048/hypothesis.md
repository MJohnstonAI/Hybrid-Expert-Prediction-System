# E0048 — Identity-Information Frontier, Learnability Bound and Anytime-Valid Identity Test

**Opened:** 2026-12-17 · **Author:** Claude Opus 5.5 (independent research contribution, director's acquisition assignment)
**Stage:** methodology | candidate_funnel · **Paper trading only** · **Architecture status sought:** `experimental`
**Lanes:** Main primary, XTRA secondary; fitted independently, with no parameter transfer.

## 1. Question

Is there identity information about the next winning coordinates that a learner can extract from 57 active-era draws? If there is, how much acquisition could it buy at most?

HEPS has treated weak acquisition as a modelling deficiency to be fixed by better fields or better compression. E0048 tests the alternative explanation instead of assuming it: the deficiency may be informational, so that no estimator could do materially better at the current sample size.

## 2. Three claims to be established or falsified

**C1. Exact acquisition–information frontier (mathematics, no data).**
For any law `P` on the 2,118,760 legal lines, and any frozen basket `B` of size `K`, the acquisition statistics depend on `P` only through the law of `H = |W ∩ B|`. By the data-processing inequality and the Gibbs variational principle:

- `max E_P[H]` subject to `KL(P||U) ≤ D` is attained by the exponential tilt `p_λ(h) ∝ h0(h) e^{λh}` of the hypergeometric law `h0`. `KL(p_λ||h0) = D` fixes λ.
- `max P(H ≥ 4)` and `max P(H = 5)`, and the max of any portfolio event such as "some line in the slate has 4+", equal the binary inverse `kl^{-1}(p0, D)`.

So acquisition lift cannot exist without proper-score information. Every claimed lift has a minimum information price, which the frontier computes exactly.

**C2. Learnability bound (mathematics plus simulation).**
Information in the true law is not the same as information a learner can extract from `n` draws. For static identity heterogeneity of scale `σ` per coordinate, E0048 measures the K13 lift and four-plus rate achievable by an optimistic learner that knows the true heterogeneity scale. The grid is `n ∈ {57, 104, 260, 520, 1040}`, and the learner is compared with the oracle.

**C3. Empirical capacity probe (walk-forward discovery on Main and XTRA).**
Every existing HEPS identity feature falls into one of two classes: frequency, hot/cold, bucket depletion, recency windows, time since last appearance and recurrence. The classes are:

- **static identity**: a persistent per-coordinate propensity;
- **temporal identity memory**: a coordinate's propensity depends on its own recent appearance pattern.

E0048 fits the Bayes-regularized learner for each class, and for their union, as exact conditional-Bernoulli (CB) tilts of the uniform legal-line law:

`P_θ(W) = exp(Σ_{i∈W} θ_i) / e_5(e^θ)`

Here `e_5` is the elementary symmetric polynomial. This law is the uniform legal-line null exactly when `θ` is constant. The prequential product of the Bayesian-model-averaged predictive against uniform is a test martingale under the IID null. It is therefore an **anytime-valid e-process** for "this class contains learnable identity information".

## 3. What is new relative to existing HEPS work

| Existing work | E0048 difference |
|---|---|
| E0036 Phase A (MDE for log loss of given fields; preregistered, not executed) | C1 is an exact functional frontier linking *acquisition* metrics to information. C2 is a *learnability* bound, not a detectability bound. The e-process supplies the valid sequential rule that E0036 §6 lists as missing. |
| E0037/E0039/E0042/E0045 (specific recency/age/group rules) | Each is a single member of the static or memory class. E0048 fits the whole linear class with hierarchical shrinkage and averages over hyperparameters. No age window or rule is searched. |
| E0045 composition/identity split | E0048 proves that a group-exchangeable law has zero identity information (Theorem T3 in the protocol). It then measures the identity component of class-level learners inside E0039's own groups. |
| Seeded random baskets | Under IID, the hits of *any* predictable basket strategy are exactly i.i.d. Hypergeometric(50,5,K), so the acquisition null is exact and distribution-free (Theorem T1). |

**No new physical information source is claimed.** The contribution is a ceiling and a valid gate. A new source would have to be data HEPS does not yet hold; the decision file lists the candidates.

## 4. Deprecation check

- No HLR/VVD/terminal multiplication. The CB field is defined on anywhere-coordinate identities and tilts the uniform legal-line null with exact normalization, as required by doctrine §3.
- No product of slot marginals.
- No age-window or recency-window search. The memory class is a fixed 10-lag linear kernel shared across coordinates, under a Gaussian shrinkage prior averaged over a frozen grid.
- No pair-distance or pair-displacement variants (E0038 and E0041 territory).
- No candidate rescue quotas, morphology, or K expansion credit.
- No tie-breaking engineered to produce winners. Ties are integrated exactly (neutral), and a single registered seed is reported alongside.

## 5. Expected outcome (stated before execution)

The prior expectation is a negative result: an e-value below 20, hits within the exact hypergeometric band, and a learnability bound showing that any plausible static heterogeneity is unlearnable at n ≈ 57. Such a result is still decision-relevant. It would close the static and memory identity classes as acquisition sources at the current horizon. It would leave a running e-process as the prospective gate. And it would name the external data needed for any further progress.
