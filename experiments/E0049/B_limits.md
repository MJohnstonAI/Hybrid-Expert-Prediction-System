# What 58 draws can support

**No positive fraction of a bit per draw has been independently established as recoverable from this history.** The useful answers are conditional. A known weak direction can cost very little to describe. Learning which direction matters can consume more information than 58 draws supply. Most of the information needed to *double* a rare event can fit well below our ability to *detect* that doubling.

## Five distinct quantities

1. A uniform legal set has N = 2,118,760 possibilities and log₂ N = 21.014789 bits of uncertainty. Under independent uniform draws the joint entropy of 58 rows is 1,218.857747 bits. This is the benchmark code length, not an empirical estimate of the generating entropy. All 58 observed five-sets are distinct. The empirical plug-in entropy log₂ 58 would be dominated by collisions we could never expect to see.
2. For history H and true conditional law P, mean KL to uniform is log₂ N − H(W|H) = D(P_W || U) + I(W;H). A fixed nonuniform IID process can have positive marginal divergence and zero temporal mutual information. Under fair IID both vanish. No deterministic transformation of H can add information about W beyond H. It can make a restricted learner more efficient.
3. Under a prior over mechanisms Θ, expected posterior KL from the prior equals I(Θ;history). For conditionally independent draws the extra expected information learned about Θ from the next observation is I(Θ;W|H). This is also the expected log-score gap between knowing Θ and using the posterior predictive. Both depend on the prior and joint model. Posterior concentration in a chosen family need not identify the true mechanism.
4. For a predictable full-support estimate Q, expected gain over uniform equals D(P||U) − D(P||Q) conditional on H. A learned forecast may lose even with positive oracle divergence. A realised log ratio is a noisy score. For a fixed expert mixture with prior weight w, its joint log score falls at most −log₂ w bits behind that component, pathwise. Equal weights on 50 descriptions cost up to 5.644 bits, or 0.0973 per draw over 58. This MDL comparison assumes the whole code was specified in advance. Retrospective search costs extra.
5. A board decision needs mass on a **specific event**. Most divergence could be irrelevant to that event. For example, changing relative probabilities only inside the event and its complement while keeping their masses fixed can improve log scores yet leave its success rate unchanged.

Without assumptions on future conditional laws, two mechanisms can agree on the entire distribution of the first 58 rows and have uniform versus deterministic row 59. Even under stationarity, rare long contexts are poorly constrained. No universal data-driven ceiling on next-draw information follows.

## A finite-sample impossibility calculation

For a prespecified simple alternative, one final decision with size ≤.05 and power ≥.80 requires the joint KL to uniform to be at least binary KL(.80 || .05) = **2.750414 bits** by data processing. The chain rule sums expected conditional KL over dates. At 58 dates this requires at least **0.047421 oracle bits per draw on average**, even if the direction is given for free. This is a necessary condition for the specified test, not a learnability guarantee, universal MDE or lower bound on the true bias. It does not rule out lucky hits.

For a known, regular weak direction with log LR approximately normal under either law, means ±nD and variance 2nD (D in nats), the likelihood-ratio test has 80% power at D ≈ (z₁₋α + z₀.₈)²/(2n). At 58 this is **0.05330 nats or 0.07689 bits**. Ten or fifty Bonferroni candidates raise the approximation to 0.14525 or 0.19227 bits per draw. For a generic paired log-score series with long-run SD s, use (z₁₋α + z₀.₈)s/√n instead. No unique MDE exists without the alternative's variance and dependence. The exact discrete tables take precedence for rare events.

Consider an unknown one of 50 equally likely biased labels, inclusion .15 instead of .10, otherwise uniform conditional on that indicator. The mutual information between its identity and 58 draws is at most 58 d(.15||.10) = 1.024 bits, by comparison with the common reference U. Fano gives P(correct label) ≤ (1.024+1)/log₂50 = **35.9%**. At least 200 draws are necessary even for the loose 80% identification bound. This limits identification of the *single true label*, not soft ranking or containment. Even at .15, testing a known label's elevation requires 270 fresh rows under the exact design below.

## Effective observations and structural dependence

Each row is one set. Its indicator vector X has E Xᵢ=.1, variance .09 and off-diagonal covariance −.09/49. Cov(X) = λ(I−11ᵀ/50), λ = .091836735. There are 49 contrasts and one constant direction. Sorting is a bijection on legal sets. Sorted slots have dependent order-statistic laws and supply no additional independent channels. For one specified label IID counts are Binomial(58,.1), with mean 5.8, SD 2.285 and inclusion SE .0394. Seeing the same label repeatedly across independent rows is legitimate evidence. Counting all 290 entries as separate validation trials is not.

| Order | Possible | Total occurrences | Distinct | Seen twice or more | IID expected repeated |
|---|---:|---:|---:|---:|---:|
| Labels | 50 | 290 | 50 | 48 | 49.17 |
| Pairs | 1,225 | 580 | 456 | 104 | 99.99 |
| Triples | 19,600 | 580 | 568 | 12 | 8.27 |
| Four-sets | 230,300 | 290 | 290 | 0 | 0.18 |
| Five-sets | 2,118,760 | 58 | 58 | 0 | 0.00078 |

For an r-set, q = C(5,r)/C(50,r). Expected repeat count equals C(50,r) times Pr(Binomial(58,q)≥2). The totals across sets are dependent. These comparisons are descriptive. In particular 12 repeated triples are not twelve independent discoveries.

For any contrast series with autocorrelation ρ, mean-equivalent sample size is n divided by [1 + 2 Σ(1−j/n)ρⱼ]. This requires a specified statistic and a stationary variance model. Adjacent five-row moving means of IID scalars share 4/5 of their inputs. Fifty-four such means have effective size about 11.1. Yet a predictable fixed-K hit count under conditional uniformity has exactly its hypergeometric law independently at each date. Overlap of training histories does not automatically divide target count by five. For predictable likelihood ratios use conditional normalization. For uncertain dependence, report paired dates and sensitivity rather than fitting long-run autocorrelations to 58 points. Method metadata mixes known and unknown mechanisms. No physical regime or common stationary bias is inferred.

## Model identifiability matrix

Structural rank describes the distribution map. Estimation error describes finite data. Detection concerns a decision rule. Utility requires improved predictions and the intended action. Numbers below are local or conditional unless marked exact. Typical risks are for the available history.

| Family | Nominal and effective dimension | Available information and error | Detection and sample examples | Action |
|---|---|---|---|---|
| Uniform | 0 | Exactly normalized | No fitted effect | Retain as null and fallback |
| One specified residual | 1 if statistic varies on legal sets | Information n Var₀(T). For unit variance SE ≥.131 at 58 for regular unbiased local estimation | Standardized local MDE .326. Roughly 619 rows for .1 SD | Strongest simple prospect when direction is external |
| One specified label | 1 | Logit information 5.22, SE ≥.438 | Exact p80=.2278. For .12 need 1,510 rows | Shrink. Weak effects are hard even when prespecified |
| Static label vector | 50 logits, 49 contrasts | Each unit contrast has information 5.327, SE ≥.433. At IID spread ≈.039 per empirical inclusion | Search over 50 raises positive p80 to .3010 for a label. A global dispersion test is a different problem | High variance. Avoid unconstrained estimates |
| Hierarchical static | 49 latent contrasts plus scale if learned | Gaussian SD .10 yields local EDF 2.48, .40 yields 22.55. Scale posterior is fragile near zero | Local shrink factor nλτ²/(1+nλτ²) reaches half at ≈1,089 rows for τ=.10, 273 for .20. These are shrinkage milestones, not power | Calibrate with fixed priors. Exchangeable static posterior ranking already follows counts |
| One shared memory coefficient | 1 | 57 transitions. Previous-line overlap Fisher 23.56, SE ≥.206 on log tilt | Exact .50 tilt gives .802 power over 57, mean .742 vs .5 | Learnable only at sizable signal. No new age tuning |
| Ten lags plus static | 10 or 59 identifiable contrasts given design | Ten-lag eigenvalues 18.01–25.01. Combined 4.12–25.03. Common SD .10 gives 1.78 or 4.26 EDF | A single prechosen lag needs roughly .5 log tilt, more after lag search. E0048 joint mixture lacks a single MDE | Existing research monitor only |
| Predictable composition | 5 unrestricted count contrasts or 1 tilt | K13 Var₀(H)≈.883, 58-row log-tilt SE ≥.140. Only .035 expected complete containments | At 58 a tilt .339 achieves mean 1.619. Doubling K13 four-plus needs 648 dates | Use one contrast. Within-cell labels remain symmetric |
| Pair interactions | 1,225 raw, 1,175 pure beyond lower orders | One pair indicator information .470, isolated logit SE ≥1.46. 769 pairs unseen | Specified pair p80=.0723 vs .00816. Search 1,225 gives .1329. Doubling a given pair needs 1,109 rows | Suspend edge-specific fitting. Share one fixed motif only |
| Triple interactions | 19,600 raw, 18,375 pure | One triple information .0296, logit SE ≥5.81 | Specified p80=.02737 vs .000510. Searching all gives .0930. Doubling requires 17,761 rows | Abandon free triple tables |
| Low-rank symmetric interactions | Before removing diagonal and lower-order aliases, ≤50r−r(r−1)/2 continuous parameters | Rotation, sign and row effects require constraints. Near zero the factor map is singular | No generic Wald MDE. With a fixed external mode, reduce to the one-statistic row | Do not infer factors and test on the same rows |
| Nonlinear equivariant learner | Parameter count depends on network. Local EDF bounded by rank of regularized prediction Jacobian | Symmetry removes label parameters but does not identify feature maps. 58 set losses, no independent augmented rows | No defensible architecture-free MDE. For 50 fixed directions use multiplicity table | Freeze feature extractor externally or suspend |
| Conditional orientation | One shared parameter, zero fit for fixed .60 | 201 actual split signs, 162 fixed for screening. Null logit information 40.5 in first 162 | 92/162 required. p80=.5972. A one-sided .55 effect requires 620 signs | Conditional information available, selected direction failed |

For pure interactions, the span of indicators for r-subsets on a fixed 5-slice contains lower orders since summing over extensions multiplies an indicator by a known constant. The real inclusion matrix has full row rank for r≤min(5,45) by the inclusion-matrix rank theorem. Subtract C(50,r−1) for the new dimension. Even without the theorem, these subtractions are the relevant dimensions after projecting out lower orders. Sparse information for one indicator is an optimistic isolated calculation, not its partial information after nuisance projection.

For design Zₜ the predictable null information is Σ Zₜᵀ Cov(X) Zₜ. The local ridge EDF is Σ λⱼ/(λⱼ+τ⁻²) for its eigenvalues. fisher.csv computes this on the observed design, with zero-padded lags. It does not purport to be the exact EDF of the nonlinear E0048 mixture. Bias from shrinkage can overwhelm lower variance. Under regular well-specified fixed dimension d, asymptotic excess predictive KL is d/(2n) nats. At n=58 even d=1 costs approximately .0124 bits per future row. Extrapolating this formula to 49 or 1,175 dimensions would be unreliable. There is no justified universal maximum model size.

## Power over fresh dates

One-sided α=.05, single predeclared direction, 80% power. Columns below give **alternative rates** in percent, not gains or chances forecast by HEPS. Log-score column is the local approximation in bits per draw. K columns use exact hypergeometric exponential tilts for mean hits.

| n | Label % | Bits | K13 mean | K14 mean | K13 ≥4 % | K13 all % | K14 ≥4 % | K14 all % | 20 ≥4 % | 20 exact % |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Null | 10 | 0 | 1.300 | 1.400 | 1.309 | .0607 | 1.795 | .0945 | .2133 | .000944 |
| 58 | 22.78 | .07689 | 1.619 | 1.724 | 7.234 | 2.737 | 9.304 | 5.075 | 5.075 | 2.737 |
| 100 | 18.82 | .04460 | 1.548 | 1.650 | 5.046 | 2.965 | 6.630 | 2.965 | 2.965 | 1.597 |
| 250 | 15.33 | .01784 | 1.454 | 1.557 | 3.608 | 1.193 | 4.521 | 1.193 | 1.704 | .642 |
| 500 | 13.60 | .00892 | 1.409 | 1.510 | 2.944 | .598 | 3.610 | .854 | 1.100 | .321 |
| 1,000 | 12.53 | .00446 | 1.375 | 1.476 | 2.358 | .427 | 3.009 | .551 | .789 | .161 |
| 2,500 | 11.56 | .00178 | 1.346 | 1.448 | 1.933 | .269 | 2.526 | .516 | .500 | .064 |

For a constant predictable null event rate q, take the smallest integer c with P₀(total≥c)≤α and solve Pₚ(total≥c)=.80 under constant conditional p. Rare-event discreteness can raise the threshold as n increases. For retention, convolve the six-point law n times and find the tilt reaching power at the integer critical value. For required horizons, invert the negative-binomial law for each possible rejection count and retain the first feasible n. These calculations assume fixed review times and matched exposure, not repeated unadjusted looks. A changing portfolio coverage requires its own predictable null, not a universal binomial rate. The historical 58 rows are already exposed and offer fewer score dates after warmup.
