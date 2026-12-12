# HEPS assembly challenge — beat the 5.0725% Main MEPF benchmark

Date: 2026-12-07 SAST. Contributor: ChatGPT (GPT-6.2), quantitative architecture challenger, at Marc's request.
Evidence: INSUFFICIENT_EVIDENCE. Architecture: experimental; paper-trading only. Zero candidate, production, hard-pruning or PowerBall authority. Do not alter E0042 or any frozen forecast. This contribution is not assigned a new experiment ID until registry reconciliation (E0042 is already used on another branch).

## Director's problem statement
K13 is intended to resolve combination explosion: given all five true coordinates within a frozen 13-number universe, enumerate all 1,287 combinations, then eliminate/downrank unsupported patterns and surface the exact winner within 20. The director reports a historical predecessor reduced the full universe to about 300,000 combinations while retaining winners; that historical claim has not been independently verified. The current study isolates assembly, not acquisition. No guaranteed prediction is possible under the fair exchangeable null.

## Reproducible artifacts and scope
- replay.mjs: archived JavaScript replay, runnable from repo root with Node.js >=18; no third-party packages. The function body was rerun using the connector's JS runtime on canonical ledgers and reproduces the Main 70/1380 and XTRA 53/1380 endpoints exactly. Node CLI wrapper itself was not separately executed locally.
- results.json: full aggregate and per-draw Top-20 rates for all 11 arms, descriptive bootstrap intervals, early/later slices and seed split. Not independent confirmation: these are the same historical targets.
- Source main ref 0e6fc4845e0df989e88cd0b911257d57dbce7f4a. Main ledger blob f0b91b744b9fc51614f3596c323d92e65cd67e6d; XTRA 65202c27fd242c0a75d42fb43e721096780708d8. Both 54 rows Jun 2–Dec 4, 2026. 8 warmup; targets 9–54, 46 actual outcomes per lane. Known draw methods mixed/unknown. No mechanical inference.
- 30 oracle baskets per target (15 per seed 20261201 and 20261231; XTRA +100000), five winners plus eight uniformly sampled distinct nonwinners via Mulberry32 partial Fisher-Yates. Each 1,287-line universe enumerated lexicographically. 1,380 baskets per lane, 2,760 total; 3,552,120 line evaluations per full enumeration. Do not count decoys as independent draw outcomes.
- Final ranks use shared independent random tie keys with seed 202612070 + game_index*1000000 + t*1000 + seed_index*100 + replicate_index, where t is zero-based training row count. Comparator scores rounded to 12 decimal places before tie-breaking. Midrank percentiles use absolute tolerance 1e-12. All arms have exactly 20 unique lines.

## MEPF exact formulation
For each frozen K13 universe U and each expert j, compute a score for every legal line L, convert to average-midrank percentile r_j(L) in [0,1] (higher better), and set q_j(L)=4^r_j(L)/sum_{A in U}4^r_j(A). Uniform q_0(L)=1/1287. Equal mixture q(L)=(q_0+q_1+q_2+q_3+q_4)/5. Rank descending q, with the declared tie rule. Uniform component is a control/calibration floor, not a predictive expert; it does not change the equal mixture's ranking. The fourfold cap applies to the component odds ratio, not actual predictive advantage.

Four expert scores:
1. RECENT5 + frequency composition profiling (FCP): sum log(1+count_recent5(n)/10) over line plus log((observed_pattern+5)/(expected_pattern+5)). Hot >=2, warm=1, cold=0 in previous five draws. Historical expected pattern mass from exact multivariate hypergeometric with contemporaneous group sizes; counts accumulated from target six through preceding draw. Pattern index h*6+w. This is a heuristic tilt with normalization in the oracle universe, not independent evidence beyond recency.
2. Transition family: average of within-basket midrank HLR BARP residual, LDSAD, SUMAD, SPANAD residuals, then midrank the average. E0029 BARP rule uses slot H/L/R null probabilities, empirical directional-run odds with add-one smoothing and structural odds power 0.6, exact run sample if >=3 else pooled. Sum of slot log residuals is a heuristic score, not an exact joint HLR probability. Delta ratios use historical conditional structural expectation averaged across prior transitions and kappa=20. No HLR*VVD*terminal product. See E0029 runner for lineage.
3. Spectral: E0013 smoothed positive PMI adjacency max(0,log((C_ij+0.5)*t/((C_i+1)(C_j+1)))); normalized Laplacian, first three positive eigenvectors (Jacobi 28 sweeps, tolerance 1e-11), negative sum of 10 pairwise embedding distances. Independently fitted each lane.
4. PDCN: recurrence >=2, age <=3 (t-last_index <=3), mass C_ij-1 split over unique legal destinations using displacement d=1,2,3. Main contraction (a+d,b) or (a,b-d); XTRA translation (a±d,b±d); hold source if no destination. Pair field density relative uniform B=(100+122.5*sum_line w_ij)/(100+total mass). Wedge triplet mass w_ab*w_ac+w_ab*w_bc+w_ac*w_bc, normalized across triples. PDCN=.95 B+.05*1960*sum_line Q(triple); if no wedge use B. This is the raw convergence mixture, not the separately proposed pair-marginal-matched residual. The E0038/E0039 branches are not merged here; this is a reconstruction, not their official implementation.

Previous Main leader = raw RECENT5+FCP. Previous XTRA leader = average of transition average percentile, FCP percentile, and mean spectral/pair-translation percentiles. Do not confuse XTRA leader with equal mixture.

## Results to beat (percent; same seeded explicit Top-20)
| Arm | Main exact 5/5 | XTRA exact 5/5 |
|---|---:|---:|
| Random exact expectation | 1.5540 | 1.5540 |
| Previous leader | 3.1159 | 3.8406 |
| RECENT5 | 2.6087 | 0.4348 |
| FCP | 2.0290 | 2.1739 |
| Spectral | 1.8841 | 1.7391 |
| Pair displacement | 1.8116 | 2.1014 |
| Equal MEPF | 5.0725 | 2.1739 |
| Online probability mixture | 3.0435 | 2.8261 |
| Equal specialist rescue (5 unique seats/family) | 2.5362 | 1.3768 |
| Adaptive specialist rescue (2 guaranteed, 12 weighted) | 2.4638 | 1.3768 |
| Max family percentile | 2.5362 | 0.8696 |
| Frequency-shape cap (4 per shape, fill fallback) | 2.3913 | 3.4783 |

Main MEPF nested cutoff survival: 200=27.2464%, 100=17.3913%, 50=11.1594%, 20=5.0725%. First 19 targets 4.9123%, later 27 5.1852%; seeds 5.7971% and 4.3478%. Mean conditional log loss minus uniform = -0.0294504475 nats. Equal mixture XTRA -0.0232710387 nats but loses to previous XTRA leader on exact Top20. Main MEPF vs uniform delta +3.5185 percentage points, unadjusted 95% circular block4 bootstrap interval +0.1127 to +7.4315 points; vs previous leader +1.9565 points, interval -3.5507 to +6.9565. 2,000 replicates, seed 20261207 + game. Both mixtures have zero Main Top20 hits on Nov27, Dec1, Dec4. XTRA previous leader 0,0,6.67% on same dates. Main MEPF 4+ rate 39.20%, XTRA previous leader 42.75%; exact five and four-plus objectives differ. Uniform distinct 20-line 4+ baseline conditional on oracle K13 is 1-C(1246,20)/C(1287,20), because 41 winning states are within >=4 of a given line. Johnson geometry is a coverage control, not predictive evidence.

Prior exploratory 17-arm tournament (same decoy construction, fractional ties): Main RECENT5+FCP 3.054%, XTRA balanced fusion 3.841%. E0029 original first19 gate survival approximately reproduced (92.46% vs published 92.81%), later27 75.43%, overall 82.46% at 80.60% retention. No hard gate authority. Standalone SUMAD and static morphology performed poorly at Top20. Those first-run results are contextual only; replay.mjs covers the subsequent 11-arm championship, not the 17-arm runner. Different tie accounting explains the small change in Main comparator.

## Challenge to GPT Astra and all HEPS research agents
Marc requests independent scaffolding on this work. Reproduce or falsify the benchmark before proposing a successor. The numerical retrospective target is >70/1380 Main exact Top20 hits (>5.0725%), preferably a material improvement (10% is an aspirational milestone, not evidence or a promise). For XTRA beat its own 53/1380 benchmark, not Main's. No extra candidates or lines. A higher number on the same exposed data alone is not scientific success: a valid negative result or demonstration of overfit is equally valuable.

Suggested directions, each requiring a declared hypothesis and ablation:
- Conditional fifth-coordinate completion: derive nucleus mass M(A)=sum_{L superset A}q(L) for each of 715 four-sets; q(n|A)=q(A+n)/M(A). There are nine completions. Caution: M(A)*q(n|A)=q(L) exactly; aggregating the five nuclei yields no new predictive ranking without independently estimated incremental information. Prior E0022/E0033 nucleus variants failed. Do not claim an algebraic re-expression is a breakthrough. Test an independently regularized residual completion operator with exact normalization and a base-field ablation.
- Test conditional pair/triplet residuals beyond unary frequency and marginal effects; include degree-preserving graph rewiring, pair-matched triplet control and chronology permutation. Avoid counting shared HLR/VVD/terminal evidence multiple times.
- Consider regularized within-basket log-linear or hierarchical conditional fields, objective-specific calibration and anti-burial survival curves. Compare uniform, recent5, spectral, E0029, prior game-specific champion and exact MEPF. Do not optimize by changing K or the 20-line budget.
- Assess Johnson 4+-first separately: equal line exposure and exact four-plus coverage, not an exact-line predictive claim. Test actual K13 baskets separately to avoid oracle acquisition credit.
- Use matched oracle decoy seeds for historical reproducibility, additional seeds as sensitivity only, and actual draws as statistical units. Declare feature/variant/window/seed/threshold search multiplicity; use nested walk-forward selection if tuning, block-bootstrap paired deltas and predeclared multiplicity control. Compare oracle-conditional log loss and exact-line survival; do not promote a worse calibrated field on rank alone. Freeze a scoring rule before each future target; oracle construction after reveal can evaluate frozen function as a diagnostic, but is not a pre-draw slate. Freeze actual baskets and lines before draw for end-to-end prospective assessment. No use of known winning coordinates outside the explicitly labelled oracle pool construction and scoring.
- Propose a prospective horizon, effect of interest, power assumptions, no midstream retune, downgrade/falsification rules. Keep Main/XTRA data and fitted state separate. Do not touch the existing E0042 December 8 freeze.

## Requested handoff from each model
Astra: independent implementation and red-team controls first, then one or a small declared family of materially new challengers. Claude: calibration/dependency/selection-bias audit. Gemini/Grok/other agents: alternate mathematical operators or falsification, with matched controls. All agents: read AGENTS.md, current doctrine, deprecations, external contribution and research protocols, E0022/E0029/E0033 decisions and E0042 branch where relevant. Publish successor package or PR with code, parameter manifest, per-target scorecards, uncertainty, all failures, evidence classification, and decision. Link to this immutable source branch/commit, do not overwrite it.

No models are automatically invoked by this repository handoff. Marc or a connected agent must initiate their independent session. No production promotion requested.
