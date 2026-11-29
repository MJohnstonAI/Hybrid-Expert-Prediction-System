# E0034 — Main ten-line slate for 11 September 2026

Evidence classification: `INSUFFICIENT_EVIDENCE`. Architecture status: `experimental`.

The requested ten-line paper-research slate is frozen in `cycles/2026-09-11/pre_draw/gpt6_e0034_main_top10_v1.json`, using 29 Main draws from 2 June through 8 September 2026. It is an attempt at four or five Main matches and the PowerBall on the same line. It does not demonstrate superiority to GPT-5.6 Sol or to uniform selection.

## Final boards

| Board | Main numbers | PowerBall |
|---|---|---|
| 1 | 4, 27, 34, 37, 40 | 11 |
| 2 | 4, 8, 16, 40, 47 | 11 |
| 3 | 16, 22, 34, 39, 40 | 11 |
| 4 | 13, 16, 37, 40, 45 | 11 |
| 5 | 4, 16, 19, 34, 45 | 11 |
| 6 | 4, 13, 19, 22, 40 | 11 |
| 7 | 8, 19, 37, 39, 40 | 11 |
| 8 | 4, 8, 13, 34, 39 | 11 |
| 9 | 19, 27, 40, 45, 47 | 11 |
| 10 | 13, 16, 27, 34, 47 | 11 |

Order is greedy incremental coverage contribution, not a validated ranking of true winning probabilities.

## Method and relationship to earlier research

E0030's exactly normalized, conservative uniform/frequency/recency probability mixture was retained without retuning. Current effective Main weights are 93.344% uniform, 1.770% cumulative frequency and 4.886% recent-five frequency. This agrees with E0032's later-discovered probability-field championship: uniform remains the calibration champion; the mixture is a near-uniform shadow. The reviewed signed-transition, BARP multiplication and spectral/morphology proposals do not supply demonstrated stronger acquisition probabilities.

The separately fitted PB model mixes uniform with the fixed E0025 alpha=2 unconditional Dirichlet model, with a uniform floor and likelihood updates after each draw. Current PB11 estimate is 0.06970456797, versus the uniform 0.0625; PB4 and PB15 tie at 0.06744431135. These small differences are unvalidated. The optimizer uses PB11 on all ten boards. Consequently a PB11 miss means the slate cannot achieve its joint Main-plus-PB objective.

The candidate pool contains all 1,287 lines in a diagnostic marginal K13 and 256 seeded samples from the full 50-number field. Each candidate board's complete 226-state four-plus Main neighborhood is enumerated, including outcomes outside K13. Greedy selection maximizes newly covered Main-and-PB probability under the explicit working independence assumption. No pattern gate is used. All comparisons have ten boards.

The selected full-field slate happens to equal the K13-only comparator. The actual coordinate union is therefore 13: `4,8,13,16,19,22,27,34,37,39,40,45,47`. There is no expanded-K acquisition result or improvement over that comparator. The K13 is a marginal diagnostic baseline, not an implementation or promotion of E0026 slot routing. Full sorted-slot probability vectors and the exact joint HLR distribution remain in the freeze for provenance. The largest HLR scenario is HHHLL, principally structural order-statistic geometry rather than learned directional evidence.

The E0033 review, which became visible with the repository update during this task, reinforces the importance of fixed-budget four-plus coverage. Its searched PPMI ordering has no prospective authority and is not inserted retrospectively into this freeze.

## Exact geometry and its limits

Each board covers 226 of the 2,118,760 legal Main outcomes at four or five matches. The ten selected neighborhoods are disjoint, so their Main union contains exactly 2,260 states. With PB11 attached, the joint event covers 2,260 of the 33,900,160 equally likely Main/PB outcomes.

- Uniform probability of at least one four-plus Main match: 0.001066661632, about 1 in 937.50.
- Uniform probability of at least one four-plus Main **and same-line PB** match: 0.00006666635202, about 1 in 15,000.07.
- Uniform probability of five Main and PB: 10/33,900,160, about 1 in 3,390,016.

The 2,260 joint-state count attains the union-bound upper limit for any ten boards under the uniform game. It is not a predictive breakthrough: the matched controls also attain it, and ordinary well-separated random boards often do too. No globally optimal nonuniform portfolio claim is made. The slightly higher model event probability is not treated as reliable odds.

## Replay: no demonstrated advantage

The protocol was declared before executing this session's replay. All existing historical outcomes were available, so this is discovery replay, not untouched validation. There are 24 target-prefix forecasts (19 June–8 September), 240 boards per arm, and four arms. Every arm recorded zero draws with three-plus Main matches, zero with four-plus Main matches and zero three-plus/four-plus with PB.

| Mean proper score, lower is better | Uniform | Conservative mixture | Mixture minus uniform |
|---|---:|---:|---:|
| Main legal-line log loss | 14.5663415699 | 14.5679738446 | +0.0016322747 |
| Mean 50-coordinate Brier | 0.0900000000 | 0.0900048471 | +0.0000048471 |
| PB log loss | 2.7725887222 | 2.7696023700 | -0.0029863523 |
| PB Brier | 0.9375000000 | 0.9371457056 | -0.0003542944 |

Main fails the proper-score superiority gate. The PB improvement is tiny, retrospective and insufficient for promotion. The diagnostic K13 retained 28/120 winner coordinates, had zero four-plus draws and 17/24 outcomes with at most one retained winner. The uniform expected retained-coordinate total is 31.2/120.

No seed, model, parameter or slate was changed to seek a more attractive replay hit count. One model specification per lane and four portfolio arms were evaluated. The final arm was designated in advance. Sol's reported three-plus-PB remains a user-reported benchmark; no Main-specific author-and-full-exposure attribution was independently established here.

## Verification and next scoring

Four independent tests passed: subset normalization/marginal enumeration; greedy joint event selection against a naive union calculation; exact HLR dynamic programming against all 2,118,760 Main states; and full-support/target-exclusion checks. Active-data validation and structural null checks passed. Existing draw-method and machine provenance limitations remain explicit; this model makes no physical machine claims.

After 11 September results are verified, score the ten primary boards and each comparator separately. Report Main/PB proper scores, same-line hits and actual exposure. Do not pool comparator outcomes into primary slate success. No one-target result can promote the model.

## Experiment-ID correction

During the task, the shared repository advanced and revealed that E0032 was already used for Astra's K13 research. The same-session initial E0032-labelled protocol, runner, replay and cycle freeze are preserved as provenance; they are not an amendment to Astra's existing hypothesis/protocol.yaml. This package is independently indexed as E0034. `correct_freeze_id.py` created a new metadata-corrected freeze with identical numbers, probability fields and replay results, plus a status sidecar on the original. The source E0032 protocol was committed by another workspace actor during execution; this task performed no Git commit or history rewrite.
