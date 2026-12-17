# E0048 Protocol — frozen before walk-forward scoring

**Frozen:** 2026-12-17, committed before any E0048 model was fitted to or scored on outcomes.

**Data:** `data/draw_history.jsonl` (Main) and `data/powerball_xtra_history.jsonl` (XTRA): 57 rows each, 2026-06-02 to 2026-12-15, active post-2026-06-02 era only. No pre-June rows. No cross-lane parameters.

**Discovery status:** all 52 targets per lane already exist. Every result is retrospective discovery evidence. The author had read aggregate benchmark totals (E0039/adaptive/RECENT5/E0045) before designing E0048, but had not seen any E0048 output.

## 1. Notation

- `X_t ∈ {0,1}^50` with `|X_t| = 5` is the Main indicator vector of draw `t`.
- `U` is the uniform law over the `C(50,5) = 2,118,760` legal lines, with `log C(50,5) = 14.566342` nats.
- **Targets:** rows 6–57, i.e. 2026-06-19 to 2026-12-15, 52 per lane. These are the same dates as the 17 Dec benchmark table.
- **Fits for BMA weights:** E0048 fits every component at `t = 2..57`. Targets 2–5 serve only as warm-up for the mixture weights and are never scored.

## 2. Exact theory

- **T1 (distribution-free acquisition null).** Under IID uniform draws, let `B_t` be any basket that is measurable with respect to draws `< t` (including randomized tie-breaks). Then `H_t = |W_t ∩ B_t|` are i.i.d. Hypergeometric(50,5,K). Totals over `n` targets therefore have the exact `n`-fold convolution law, and E0048 reports exact tail probabilities.
- **T2 (frontier).** For any law `P` on lines and any basket `B`:
  - `max{E_P H : KL(P||U) ≤ D} = E_{p_λ}H`, where `p_λ(h) ∝ h0(h) e^{λh}` and `KL(p_λ||h0) = D`;
  - `max{P(A) : KL ≤ D} = kl^{-1}(p0, D)` for any event `A` with `U(A) = p0`.
- **T3 (composition has no identity information).** Suppose `P(W)` depends on `W` only through group counts `R_g = |W ∩ G_g|`. Then `P(W | R) = Π_g 1/C(|G_g|, R_g)`. Two consequences:
  - every basket with the same seat count per group has the same law of `H`;
  - the identity component of the log score is identically zero.

E0048 verifies T1 and T2 by exhaustive enumeration where feasible, and by simulation otherwise. T3 is algebraic and tested numerically.

## 3. Model family (exact, normalized, null-recovering)

`P_θ(W) = exp(Σ_{i∈W} θ_i) / e_5(e^{θ})`.

Normalization over all legal lines is exact through elementary-symmetric dynamic programming. Inclusion probabilities are `π_i = w_i e_4(w_{-i}) / e_5(w)`. The law equals `U` exactly when `θ` is constant.

**Features at time `u`:**

- static class: `θ_i(u) = s_i`;
- memory class: `θ_i(u) = Σ_{l=1}^{10} β_l X_i(u−l)`, with lags before row 1 set to 0. Missing lags are equal across coordinates and so cancel exactly;
- union class: `θ_i(u) = s_i + Σ_l β_l X_i(u−l)`.

**Priors:** `s ~ N(0, τ_s² I)` and `β ~ N(0, τ_β² I)`.

**Fit at target t:** the MAP estimate from draws `1..t−1`, using a preconditioned gradient method with backtracking line search. Convergence requires `max |grad/h| < 1e-7`, with at most 500 iterations. The predictive at `t` is the plug-in law `P_{θ̂(t)}`.

**Frozen hyperparameter grids. No selection; averaging only.**

- `τ_s ∈ {0.05, 0.10, 0.20, 0.40}`
- `τ_β ∈ {0.05, 0.10, 0.20}`

### Formulations (exactly three)

| ID | Formulation | Components | Prior weights |
|---|---|---|---|
| **F1** | static-class BMA (ablation: no memory) | U plus 4 static components | U 0.5; each static 0.125 |
| **F2** | memory-class BMA (ablation: no static) | U plus 3 memory components | U 0.5; each memory 1/6 |
| **F3 (primary)** | union BMA | U, 4 static, 3 memory, 12 union | U 0.5; static, memory and union families 1/6 each, split equally within each family |

**BMA posterior weight of component `c` at `t`:** `∝ prior_c × Π_{u=2}^{t−1} Q_{c,u}(W_u)`.

The mixture predictive is `Σ_c w_c Q_c`. It gives the mixture line probability, marginals and H-law exactly.

## 4. Baselines

- **Exact uniform:** the analytic hypergeometric law (expected K13 hits 67.6 over 52 targets), plus 9 seeded random-basket paths for illustration (seeds 48100–48108).
- **SHRUNK_FREQ:** `q_i = (c_i + 0.1·m)/(n + m)` with `m = 50` pseudo-draws. Field `θ_i = log(q_i/0.1)` as a CB tilt.
- **RECENT5_CB:** the same construction on the last 5 draws, with `m = 5`.
- **Imported (Main only):** per-draw basket, hits and actual-line probability for `e0039`, `adaptive`, `recent5`, `frequency`, `uniform` (seeded) and `e0042`. Source: `collaboration/contributions/astra_2026-12-17_acquisition/dates.jsonl` at commit `2dd22c8` (branch `codex/k13-tie-identity-failure-audit`). These are labelled *imported, not re-implemented*.
- **E0030:** no per-draw artifact exists on these 52 targets. It is cited only through its archived replay. This is a disclosed limitation.

## 5. Basket and tie rule

- **Primary basket:** top-13 by predictive marginal `π_i(t)`, which maximizes E[H].
- **Ties:** values within `1e-12` relative tolerance count as tied.
- **Neutral (primary) scoring:** the exact average over all tie resolutions. The tied-block winner count follows `J ~ Hypergeom(m, b, s)`.
- **Realized path:** random tie-break with `numpy.random.default_rng(48000 + t)`.
- **Tie sensitivity:** 8 alternate seeds (`48000 + 1000·k + t`, `k = 1..8`).
- **Secondary K ∈ {7, 10, 14, 20}:** reported for F3 only. Descriptive; no K-search credit.
- **F4/F5-optimal baskets:** searched **only if** the F3 e-value gate passes.

## 6. Metrics, per target and aggregated

- Exact-line log-loss delta `−log Q(W_t) − 14.566342` nats; lower is better. Mean, with a circular block bootstrap (block 4, 10,000 resamples, seed 48017).
- Marginal Brier `Σ_i (π_i − X_i)²` minus the uniform value of 4.5.
- Neutral and realized H; the H = 0..5 distribution; catastrophic H ≤ 1; 3+, 4+ and 5.
- Model-implied `E[H]`, `P(H≥3)`, `P(H≥4)`, `P(H=5)` for the selected basket, as a calibration check.
- **Composition/identity decomposition** of the log score against a reference 13-group `G_t`:
  - `comp = log Q(R) − log h0(R)`;
  - `ident = log Q(W|R) − log[C(13,R)·C(37,5−R)]^{-1}`.

  `G_t` is the imported E0039 basket (Main) and the RECENT5_CB basket (both lanes).
- Paired block-bootstrap differences against each baseline.
- Early (targets 1–26) versus late (27–52) halves.
- Ablation F3 versus F1 and versus F2.
- **e-process:** `log E_T = Σ_{targets} [log Q_F3(W_t) + 14.566342]`, also reported for F1, F2 and each component (descriptive).

## 7. Exchangeability battery (descriptive, all 57 rows, exact IID simulation null with 200,000 histories, seed 48029)

- **Static:** count-dispersion `Σ_i (c_i − 0.1 n)²`.
- **Memory:** lag overlaps `O_l = Σ_t |W_t ∩ W_{t−l}|` for `l = 1..10`, combined into an omnibus `Σ z_l²` statistic standardized by the simulated null.
- **Static heterogeneity posterior:** the Laplace marginal likelihood over `τ_s ∈ {0, 0.025, 0.05, 0.10, 0.20, 0.40}`, reported with the implied `σ_π ≈ 0.0918·τ_s`.

## 8. Learnability simulation (static class)

- **Grid:** `σ_π ∈ {0.0025, 0.005, 0.01, 0.02}` and `n ∈ {57, 104, 260, 520, 1040}`, with 100 repetitions per cell (seed 48031).
- **True law:** `θ ~ N(0, (σ_π/0.0918)²)`. Draws are sampled exactly from the CB law by conditional-Poisson rejection.
- **Learner:** the MAP estimate with the true τ, which is optimistic.
- **Reported:**
  - oracle and learner K13 lift `Σ_{i∈B} π_i* − 1.3`;
  - `P(H≥4)` for both;
  - exact expected log gain per draw: oracle KL and learner `KL(P*||U) − KL(P*||Q̂)`.

## 9. IID calibration of the full pipeline

**Setup:** simulate `S = 100` IID uniform histories of 57 draws (seed 48041) and rerun F1, F2, F3, SHRUNK_FREQ and RECENT5_CB.

**Reported:**

- the distributions of neutral K13 totals, log E, and mean loss delta;
- the frequency with which the best arm's total reaches the observed best HEPS arm, 80.

If runtime requires it, S may be lowered to no fewer than 40. The change must be disclosed.

## 10. Decision rules (frozen)

### Information gate (primary)

- **Gate passes:** `E_T(F3) ≥ 20` (anytime-valid α = 0.05). Discovery-level evidence of learnable identity information; this alone does not establish promotion.
- **Evidence leans null:** `E_T(F3) < 1`.

### Acquisition

An acquisition lift is claimed only if all three hold:

1. F3's neutral K13 total reaches at least the exact 95th percentile of the T1 null;
2. F3's mean loss delta is below 0, with a 95% block-bootstrap upper limit below 0;
3. F3 does not underperform F1/F2 on loss. If it does, the ablation counts against it.

### Classification

- **`REJECT`** (as a current acquisition source for the static, memory and union identity classes): the gate fails, **and**
  - either `E_T(F3) < 1`, or the static heterogeneity 95% upper bound maps to a learnable K13 lift below 0.05 winners per draw at n = 57.
- **`INSUFFICIENT_EVIDENCE`:** the gate fails but neither REJECT condition holds.
- **`PROVISIONAL_SIGNAL`:** the gate passes and the acquisition conditions hold. It then needs prospective confirmation with the e-process continued unchanged.

E0048 does not use `BREAKTHROUGH` retrospectively.

**Authority:** none. E0048 cannot alter K, membership, lines, PowerBall or any frozen slate. The F3 e-process may be continued prospectively as a monitor.

## 11. Multiplicity and search exposure

| Item | Exposure |
|---|---|
| Formulations | 3, with F3 primary; no new formulation added after freeze |
| Grid components | 20, averaged and never selected |
| Lags | 1 lag horizon (10), not tuned |
| Primary K | 13; four other K values descriptive |
| Seeds | 1 registered, 8 sensitivity |
| Baselines | fixed above |
| Lanes | 2, judged separately |

Before the freeze the author viewed only aggregate totals of other HEPS arms. The e-process is valid for any predictable sequence and is unaffected by the 20-component averaging. It is affected by design choices made after viewing HEPS history, so it is discovery-level only.

## 12. PowerBall

Out of scope. The 1..16 field is untouched.
