# HEPS Physics of Failure — 2026-11-27 Main and XTRA

**Audit date:** 2026-11-29. **Intent:** post-draw failure localization and research strategy; paper trading only. **Evidence:** INSUFFICIENT_EVIDENCE. No predictive promotion. Both active post-2026-06-02 canonical ledgers now contain 52 draws. Data reconciliation commit 00d51098e51dbc0f647cb197dc079a5aa76b4013.

## Provenance
Main: [4,7,14,21,30] | PB7, canonical ID 52. XTRA: [6,20,24,37,40] | PB3, canonical ID 1776. Cross-checked https://www.lottery.co.za/powerball/results/2026, https://www.lottery.co.za/powerball-xtra/results/2026, https://www.powerball.net/southafrica/results/2026-11-27, eNCA and The Citizen. Official XTRA endpoint https://www.nationallottery.co.za/results/powerball-plus HTTP 403; XTRA official verification pending (31 flagged dates), machine and method unknown in both lanes. Appended only new rows and synced both manifests; read-back preserved all 51 historical JSONL lines and verified dates, IDs, number validity, sums and cadence. Full Python test suite not executed.

## Original chat-issued predictions and scoring
The five lines below and both core K13s were issued in the HEPS conversation before the draw. The pre-draw replay audit is in knowledge/HEPS_2026-11-27_SEVEN_DRAW_ACQUISITION_REPLAY_AUDIT.md; that audit did not preserve these five actual slates in a repository artifact. No 2026-11-27 cycle existed before this post-draw audit. Do not misrepresent this new transcription as a timestamped repository pre-draw freeze. Actual ticket purchase is unknown.

Main K13: [7,9,16,17,24,31,36,37,39,40,43,45,46]. Captured {7}, H=1.
XTRA K13: [5,11,19,21,23,28,33,39,40,44,45,47,49]. Captured {40}, H=1.

| Game | Line | PB | Actual main matches | PB hit |
|---|---|---:|---|---|
| Main | 9,17,24,36,46 | 4 | none | no |
| Main | 7,16,31,40,45 | 11 | 7 | no |
| Main | 9,24,37,39,43 | 15 | none | no |
| XTRA | 11,19,23,33,47 | 2 | none | no |
| XTRA | 21,28,39,40,45 | 15 | 40 | no |

Both best same-line scores 1/5; no prize-tier match. Three Main lines cover all 13 candidates; two disjoint XTRA lines cover ten. Every surviving coordinate appeared in a submitted line. First binding failure = acquisition, not loss of a retained winner during assembly. No exact-five or four-plus rank credit/blame possible.

## Pre-result calculated comparison arms (chat computation, not repository frozen or designated)
The prior conversation's seeded-policy replay produced these candidate sets before target; these are shadow diagnostics, not played lines:
| Lane | Arm | Candidate set | H |
|---|---|---|---:|
| Main | 12+1 | 2,7,9,17,24,31,36,37,39,40,43,45,46 | 1 |
| Main | 11+2 | 2,7,9,16,17,24,31,36,37,40,43,45,46 | 1 |
| Main | specialist13 | 2,6,16,23,25,26,28,31,37,39,42,43,49 | 0 |
| XTRA | 12+1 | 3,5,11,19,21,23,28,33,39,40,44,45,47 | 1 |
| XTRA | 11+2 | 3,5,11,19,21,23,28,33,38,39,40,45,47 | 1 |
| XTRA | specialist13 | 3,11,23,25,28,32,34,36,38,40,43,45,50 | 1 |

Neither hybrid improves retention over core; Main specialist loses the only winner. No architecture switch justified. These proxy specialists are not exact reproductions of August 21. No inference of independence from overlapping models.

## Structural and probability-field diagnostics
Main previous [7,17,24,36,45] PB4; HLR LLLLL; signed [-3,-10,-10,-15,-15], VVD [3,10,10,15,15], SUM 129->76, SUMAD53, terminal sum29->16 LDSAD13, span38->26 SPANAD12, PB+3.
XTRA previous [12,19,28,47,49] PB12; HLR LHLLL; signed [-6,+1,-4,-10,-9], VVD [6,1,4,10,9], SUM155->127 SUMAD28, terminal sum35->17 LDSAD18, span37->34 SPANAD3, PB-9.
No primary directional forecast was frozen for the five-line slate. These are retrospective realized transitions, not forecast successes/failures. Exact enumeration over C(50,5)=2,118,760 legal sets: Main P(LLLLL)=0.1542062338; P(sum<=76)=0.0501316808; conditional P(sum<=76|LLLLL)=0.2958809522. XTRA P(LHLLL)=0.0368507995; P(sum<=127)=0.5; conditional P(sum<=127|LHLLL)=0.5329029944. Sorted-slot movements do not imply physical drawing order or hidden causal dynamics.

Reconstructed E0030-style pre-target mixture with 51 prior rows, same formulas as prior replay (strict prefix): Main effective uniform/frequency/recent5 weights [0.9247833003,0.0120223084,0.0631943914], target logloss delta vs uniform +0.001873246 nats; XTRA [0.9876626061,0.0038179271,0.0085194668], delta +0.000711464 nats. Positive=worse. The probability fields are very close to flat, not strong evidence of meaningful ranking. True winner pre-draw rank intervals (ties): Main 4 rank22, 7 rank4, 14 ranks30-34, 21 ranks23-29, 30 ranks38-46; XTRA 6 ranks47-49, 20 ranks17-20, 24 ranks30-36, 37 ranks23-29, 40 ranks5-7. Main and XTRA both score worse than uniform on this target; prior 46-target mean deltas +0.0006001 and +0.0021319 respectively.
PB Main actual7 appeared 4/51 previous draws, Dirichlet-alpha2 probability 6/83; XTRA actual3 had 0/51 previous draws, smoothed probability 2/83. The frequency heuristic used for five lines did not select either actual bonus. No separate PB BMA forecast was actually issued for this target; do not attribute this miss to BMA.

## Recommended future research (not an implemented change)
1. **Probability-field first:** preregister one strongly regularized signed-transition residual law over legal lines, exact uniform recovery and independent Main/XTRA fitting; test against uniform, frequency, recent5, and incumbent proper scores. HLR/VVD/terminal features are dependent descriptions of one transition, not independent votes. No forced low-regime bet based on this result.
2. **Matched specialist tournament:** retain Core13, 12+1, 11+2, specialist13 as research arms; freeze deterministic residual scoring and tie policy. Test a slot-aware conditional branch and adjacent-slot preservation with ablation, not retrospective selection of winning low numbers; compare paired hit differences, catastrophe frequency, 3+/4+/5 retention, exact-line proper scores. No credit for expanding K. 21-Aug discovery and 24-Nov reconstructed five-of-five event remain nonconfirmatory.
3. **Actual low-budget portfolio objective:** previous 20-line research budget does not match requested 3 Main + 2 XTRA. Test fixed 3/2 paper-only line budgets with exact union coverage, same-line 3+/4+ endpoints and a uniform/random or geometry-only control; compare fixed K13 to full-support line sampling/optimization without increasing line exposure. Johnson is downstream geometry only, no acquisition authority.
4. **PB:** uniform baseline vs strongly shrunk frequency and conditional PB model on separate 1..16 distributions; keep nonzero support and measure exact hit rate/proper score; do not boost PB3 or PB7 simply because they just occurred.
5. **Prospective evaluation:** save immutable pre-draw JSON with ledger cutoff and SHA, exact ranked field, tie policy, candidate baskets, line budget, PB distributions, code/parameters, timestamp, target and fixed evaluation horizon. Use all arms only as research, no increased expenditure. Re-evaluate at a predeclared horizon and independent review; no promotion from one outcome.
6. **Metadata:** prioritize official verification, draw mechanism and machine identity; mixed or unknown metadata cannot establish a physical mechanical effect.

The random K13 expectation is 1.30 and P(H<=1)≈61.1%; this target is disappointing but not statistically anomalous. Model failure is lack of demonstrated predictive signal, not a broken lottery mechanism. Research conclusions are provisional design recommendations only; do not change core architecture or regenerate old predictions.
