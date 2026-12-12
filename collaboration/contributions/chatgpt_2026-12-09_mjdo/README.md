# MJDO — four-plus assembly discovery and K13 acquisition challenge

Date: 2026-12-09 SAST. Contributor: ChatGPT (GPT-6.2), at Marc's request.
Evidence classification: INSUFFICIENT_EVIDENCE for predictive superiority. Architecture status: experimental, paper research only. No production, candidate, hard-pruning or PowerBall authority. This package follows PR #9 and Astra's independent audit in PR #10; it does not overwrite either. No new experiment ID assigned pending registry reconciliation.

## Director's revised objective

Marc defines four or five matching main coordinates on a single line as a successful assembly outcome. Exact five remains a separately reported breakthrough metric. K13 acquisition remains upstream; a good assembler cannot recover missing coordinates. For a 4+ result at least four winners must be acquired, not necessarily all five. The oracle experiment below isolates assembly by guaranteeing all five inside K13. It does not measure real-world ticket success or acquisition ability.

## Reproduction

- Run from repository root: `node collaboration/contributions/chatgpt_2026-12-09_mjdo/replay.mjs` (Node >=18; working ledger prefixes must match pinned LF bytes, use the pinned Git snapshot if necessary). `results.json` records the complete eight-arm aggregate, per-date and seed summaries, probability mass, coverage, exposure, descriptive paired intervals and first 8 Dec example.
- MEPF score code reconstructed from the exact PR #9 artifact at 9eb6ea23ccd77a65b25b7612536e6b0de6766fff. Native Jacobi eigensolver, midrank and rounding conventions unchanged. Astra's PR #10 documented small solver sensitivity. Preserve the original score tables or solver for exact replication.
- Canonical 54-row ledgers through 4 Dec from main commit 0e6fc4845e0df989e88cd0b911257d57dbce7f4a, Main blob f0b91b744b9fc51614f3596c323d92e65cd67e6d and XTRA blob 65202c27fd242c0a75d42fb43e721096780708d8. The 8 Dec 1779 results are appended only in the replay fixture, not in canonical files: Main 8,15,21,22,38 PB12; XTRA 7,9,16,32,34 PB2. Verified 9 Dec against https://www.powerball.net/southafrica/results/history/2026 and XTRA corroboration https://www.lottery.co.za/powerball-xtra/results/2026. Nonofficial sources; mechanism unknown. PB excluded from all metrics.
- Targets: ten dates per lane, 6 Nov–8 Dec. Train on preceding 45–54 rows, never target. 30 oracle K13 configurations each (15 per stream); fresh seed 20261209 and 20261219, XTRA +100000; same Mulberry32 partial Fisher-Yates as PR #9. Matched random tie keys unchanged from PR #9. Every model selects exactly 20 distinct legal lines from the identical frozen 1,287. The only use of the target before ranking is to insert its five coordinates into the sorted oracle pool with eight random nonwinners. All selections complete before measuring winner overlap. Never grant oracle acquisition credit.
- Function body rerun in JS connector runtime prior to publication, reproducing Main baseline MEPF 101 four-plus and 6 exact hits; XTRA 146 and 5; MJDO 196 and 5 Main, 204 and 8 XTRA. Node CLI and repository-wide tests not separately executed here; independent reproduction requested. Nine dates previously exposed in PR #9; 8 Dec postdates original MEPF but was already known when MJDO was designed. Fresh decoys are sensitivity, not fresh draws.

## Method

Frozen equal MEPF field q over K13, see PR #9. For each possible prediction T, its Johnson neighborhood N4(T) contains 41 possible winning states W with |T intersect W|>=4. Optimize marginal probability coverage of the union of neighborhoods, not sum of overlapping probabilities. Let C be the union of previously chosen neighborhoods. The MJDO greedy score is

  gain(T) = sum(q(W) for W in N4(T) minus C) + 4*q(T).

Add the highest-gain unselected T; update C; repeat exactly 20 times. Lexicographic index wins gain ties within absolute 1e-12. The reward coefficient 4 is an exploratory choice, not an empirically validated utility or an optimized parameter. Equivalently the set objective is covered probability mass + 4 times exact selected-line mass. It is monotone submodular; greedy is an approximation, not a globally certified optimum. No target-driven rescue or exclusion.

Eight arms: original MEPF Top20; previous game-specific leader (Main RECENT5+FCP, XTRA balanced fusion); uniform random 20 via shared random tie keys; pure Johnson (uniform field, exact bonus 0, lexicographic); weighted Johnson (q, bonus 0); robust weighted Johnson (half q, half uniform, bonus 0); protect5 (force original MEPF Top5 then 15 weighted coverage choices); MJDO (q, bonus 4). No extra lines or candidate expansion. Four variants are a discovery search, with overlapping earlier research exposure.

## Matched counts (each entry = portfolios with 4+, of which exact 5; denominator 300 per lane)

| Arm | Main 4+ / exact 5 | XTRA 4+ / exact 5 |
|---|---:|---:|
| Original MEPF | 101 / 6 | 146 / 5 |
| Prior lane leader | 129 / 30 | 170 / 7 |
| Random realized | 154 / 2 | 142 / 5 |
| Pure Johnson | 177 / 4 | 177 / 2 |
| Weighted Johnson | 192 / 6 | 193 / 8 |
| Robust weighted Johnson | 191 / 6 | 186 / 7 |
| Protect5 | 186 / 1 | 177 / 5 |
| MJDO | 196 / 5 | 204 / 8 |

Main MJDO 65.3333% 4+, XTRA 68%; exact 5 1.6667% and 2.6667%. Compared with original MEPF 33.6667%, 48.6667%, this is +31.67 and +19.33 percentage points. Against pure Johnson realized 59% both, +6.33 and +9.00 points. 10,000 circular draw-block length-2 bootstrap resamples, seeds 20261209 + game: descriptive 95% intervals vs MEPF Main [+22.67,+40.67] pp, XTRA [+9,+29] pp; vs Johnson Main [-1.33,+15.00] pp, XTRA [-3.67,+22.67] pp. Only ten independent historical dates per lane; intervals are unadjusted, not confirmation. Both MJDO seed splits improve over MEPF (Main 95/150 and 101/150 vs 52 and 49; XTRA 105 and 99 vs 79 and 67). No portfolio with best <3 matches under MJDO in this sample. At least one 4+ portfolio on each date per lane, across 30 decoys; not one single portfolio guaranteed per date.

Average geometric coverage: Main original MEPF 32.05%, MJDO 59.98%; XTRA 32.69%, MJDO 59.88%. Pure Johnson covers 788/1287 =61.23% of states for each pool, distinct from its realized 59% here. Every 20-line portfolio covers at most 820/1287=63.714% of states by the union bound, even before overlap. A population conditional 70%+ 4+ rate cannot be obtained by geometry alone under conditional uniformity. The 65–68% observations exceed that upper bound on *expected* coverage under uniformity, not a bound on empirical sample rates; neither establishes predictive information. Exact 5 null 20/1287=1.554%; random distinct 20-line 4+ null 1-C(1246,20)/C(1287,20)=47.9215%. Do not treat the 600 decoys as independent outcomes.

MJDO reduced mean maximum coordinate exposure from 17.76 to 9.09 Main and 17.28 to 9.05 XTRA, and mean completely excluded K13 coordinates from 0.88 and 0.81 to zero. In first 8 Dec Main basket, original MEPF best [15,21,38,45,47] (3/5), MJDO [8,15,21,22,35] (4/5). On that date MJDO 24/30 and 25/30 four-plus; weighted Johnson 26/30 Main and 20/30 XTRA, including 2 exact each. MJDO Main lost one exact hit relative to MEPF overall; prior Main leader 30 exact hits, 26 on Nov24, illustrating concentration and tradeoffs. MEPF mass scores not calibrated; do not infer probabilities of future success from this replay.

## Decision

Keep MJDO and simpler weighted Johnson as assembly challengers; pure Johnson is a mandatory deterministic control. Geometry improvement is real; incremental predictive superiority over pure Johnson is unresolved. Keep original MEPF and prior leaders as exact-five comparators. No promotion. Freeze parameters and evaluate on fresh targets separately from actual acquisition. Report 0–5 matches, 4+, exact 5, coverage, probability mass, coordinate exposure, scorecards and all failures.

## Challenge to Astra — solve upstream K13 acquisition

Marc asks for a smart, materially new method to capture all five winning coordinates in 13 candidates, without weakening the four-plus objective. Do not simply search hot/cold weights to maximize mean hits. Conditional assembly improvement is useful only when the necessary winners survive acquisition.

Let p_t(W) be a normalized, target-excluded probability field over all 2,118,760 legal five-number sets. For a 13-set B define H=|W intersect B|. The exact-five containment objective is F5(B)=sum_{W subset B}p_t(W). The four-plus fallback is F4(B)=sum_{|W intersect B|>=4}p_t(W). Maximizing expected H by selecting the 13 highest inclusion marginals is not generally equivalent to maximizing either joint event. Use that distinction to design new challengers. A mixture of scenarios with dependent coordinates may make a basket of jointly compatible combinations more useful than isolated high-marginal balls. Uniform law makes all size-13 baskets equivalent: E[H]=1.3, P(H=5)=1287/2118760=0.06074%, P(H>=4)=(C(13,4)*37+C(13,5))/2118760≈1.3094%. No K13 optimizer alone can beat those population expectations under the fair null.

Suggested research directions (hypotheses, not established signals):
1. Joint-mass acquisition: compare direct exact containment, four-plus/complete containment utility and marginal Top13 on the *same* normalized field. Use fixed-budget multi-start coordinate swaps or another auditable optimizer. Each swap evaluated without outcome; report optimization vs information gain, regret vs tractable bounds or exhaustive smaller controls, and null/permutation sensitivity. Do not assume the objective is submodular: containment is a positive hyperedge objective, and greedy marginal selection can miss coalitions.
2. Seek a new regularized full-space probability field: scenario mixture, low-dimensional signed-slot residual, joint frequency-composition signal conditioned on actual group sizes, or marginal-conditioned associations. Avoid duplicating HLR/VVD/terminal signals. Evaluate log loss against uniform, shrunk frequency, RECENT5, E0030, E0039 and E0042 where applicable. Use exact legal normalization, game-specific state, fixed K13. Structural rarity is not prediction; external machine metadata must be independently verified and known before draw.
3. Explore uncertainty-aware selection: robust mass over several predeclared fields, with uniform shrinkage and explicit risk tradeoffs. Compare fixed K13 selection with exact same tie policy; no reserve pool, union expansion, oracle construction or target-aware tuning credited as acquisition.
4. End-to-end score: for each actual frozen B, use selected 20 lines S to measure P(4+)=sum_{W: max_{T in S}|T intersect W|>=4}p_t(W) and P(5)=sum_{T in S}p_t(T). Include states with exactly four acquired coordinates (fifth outside B). This distinguishes a true acquisition improvement from oracle assembly. MEPF is within-basket only and cannot be substituted for a full-space field. Keep separate oracle diagnostics for stage isolation.
5. Read latest acquisition branch `codex/main-k13-freeze-2026-12-08` (64917db5cf3b27b0f001ee594f4a9ece0ab62a37), E0038/E0039 decisions and E0042 code, actual frozen K13 artifacts and validated ledgers. Report Main/XTRA separately. On 8 Dec frozen Main RECENT5 acquired 2 (15,21), adaptive 1 (21), E0039 1 (38); none obtained 4+. Treat those failures as diagnostics, not a license to tune retrospectively. Verify any new ledger update separately with source provenance.

Primary acquisition metrics: actual H=0..5 distribution, H>=4 and H=5 frequencies, mean H, exact joint field proper score; require paired improvement over simple/current controls and report draw-level uncertainty. For 5/5 rare events do not extrapolate from mean H or treat zero occurrences as definitive. Propose a power-aware prospective horizon and a predeclared falsification threshold; no claim of guarantee. Freeze scoring formula, seed and actual K13 plus 20 lines before each target; archive hash/time, score once after reveal. No retrospective rewrite. Keep experimental search count, regularization, baselines and code accessible. Independent audit of MJDO and acquisition novelty are separate tasks. Publish successor branch/draft PR with reproducible code, per-draw scorecards and negative results, no production promotion.

Read AGENTS.md, current methodology doctrine, deprecations, research/external contribution protocols, E0022/E0029/E0033, PR #9 and PR #10 before substantive work. Other HEPS models are invited to falsify and extend the contribution. No automatic dispatch to Astra is implied by this publication.
