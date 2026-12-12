# E0045 · Conditional exchangeability and predictive information

12 December 2026. Codex, quantitative research, Q003/Q006. Experimental
paper-only discovery on 63241b9. No authority. Outcomes and prior reports
known. No untouched or prospective data. No changes to E0039's shadow.

## Question and mathematical contract

Does time since appearance distinguish individual winners after controlling
for group counts? E0037 tested age on the whole population. Here group
composition is held exactly fixed at the E0039 prediction, including its
incumbent mixture, so improvements can only come from within-count identity.

Fit Main and XTRA separately, canonical 56-row ledgers through 2026-12-11.
Use expanding prefixes, update E0030 from draw six. On targets 9–56 let
G be the complement of E0030 top 13 for Main, or XTRA's numbers absent
in the previous eight. Use E0039 prospective odds, mixture and tie order.
Let g=|G|, r=|W∩G|, N=C(50,5), n_r=C(g,r) C(50−g,5−r).
For each product component with weights w compute

    q_w(r) = e_r(w_G) e_{5−r}(w_out) / e_5(w)

using elementary symmetric polynomials. Mix with E0039 weights to get q.
Exchangeable control X(W)=q(r)/n_r. The forecast uses all feasible counts.
Only scoring indexes the realized count. For any law p sharing q,

    log2(N p(W)) = log2(N q(r)/n_r) + log2(p(W)/X(W)).

The first term measures composition gain over IID. The second measures
identity gain over randomized labels with the same count forecast. These
are realized score differences in bits, not independent evidence sources.
Decompose both E0039 and the challenger, including negative contributions.

## One conditional recurrence model

Within each group rank the age (number of completed draws since last
appearance, never seen = prefix length) with ascending midranks. Use
z=(rank−1)/(group size−1)−1/2, singleton zero. For each b in
{1.25,1,0.8} use w_i=b^z_i and

    P_b(W)=q(r) product_{i in W} w_i / [e_r(w_G) e_{5−r}(w_out)].

This models a relative selection hazard, without an equipment story.
The three signs form one Bayesian predictor with equal starting weights.
Update by observed conditional likelihood after each reveal, from draw
nine onward. No separate best sign, window, feature or K search.
Forecast and hash all fields, decisions and portfolios before revealing
each target. Retain the corpus cutoff even when the live ledger grows.

## Gates and diagnostics

* Primary per lane is mean identity gain vs X. Require positive gain,
  lower mean legal-line log loss than uniform, frequency, RECENT5, E0030
  and E0039, and positive lower endpoint for paired gain vs X before
  recommending validation. Descriptive paired 95% circular block intervals,
  four draws, 10,000 resamples, NumPy seed 20261212. Report actual
  E0039 composition and identity separately. Reject this recurrence rule
  for a missed primary gate. Failure cannot establish exchangeability.
* 10,000 independent label permutations within each group per draw,
  seed 45001 Main / 45002 XTRA. Hold count and prefix forecasts fixed.
  Compare cumulative identity scores to the randomized range. This is a
  diagnostic, not a calibrated sequence test since later prefixes encode
  earlier outcomes. Under sequential conditional exchangeability each
  forecast-to-X likelihood ratio has expectation one given history and
  count. Report its running product as a descriptive check. Known data
  and prior group selection preclude confirmatory inference.
* For all fields take exact inclusion marginals with E0039 priority and
  rounding at 14 decimals. Use K13 and K14, exact hypergeometric nulls,
  seeded random (uniform arm), 20 distinct lines, Johnson four-plus-first
  at 13 and E0044 template at 14 (4bca41d, degree order, no swaps).
  No oracle, no PB. Measure H histogram, mean, H≤1, H≥4, H=5, four-plus
  and exact-five on a single line, full-space union mass and exposure.
  At K14 require no loss in observed mean, four-plus or five acquisitions
  vs E0039 and more four-plus portfolio successes with no fewer exact
  fives for downstream support. K13 is descriptive. No promotion.
* Multiple correlated endpoints, two games and reused history. For any
  independently justified successor, remotely freeze each forecast before
  its target. One terminal review per game, Holm across games, identity
  before downstream endpoints. Target 0.01 bits/draw and 0.001 absolute
  four-plus improvement. Size before launch by paired long-run variance
  and discordance at 80% power, at least 2,000 new draws, missed freezes
  recorded without backfill. No new prospective series here.

## Checkpoint

Protocol complete. Next implement normalization, synthetic tests, replay
and scorecard audit. If interrupted, continue from the latest saved commit.
Run no alternative campaign on failure.
