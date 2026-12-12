# E0043 · Does pair recurrence survive removal of all individual signal?

Codex, quantitative challenger for Q003, 12 December 2026. Candidate funnel,
experimental, paper only, zero authority. Base 82a2025. Design before this
replay, **post_hoc_replay** by construction. Prior reports and outcomes are
known. No untouched validation or prospective observations.

## One hypothesis

A pair drawn together in one of the last five draws may recur as a unit,
even after removing every singleton effect. Use five equally weighted
scenarios A (previous five winning sets, one at a time). For any legal W let

    g_A(i,j) = 1{i,j in A} - (1{i in A} + 1{j in A})/12 + 20/(49·48)
    S(B) = average_A sum_{i<j in B} g_A(i,j)
    p(W) = (1 + S(W)) / C(50,5).

Each row of g sums to zero, including only off-diagonal pairs. Conditioning
a uniform W on any one coordinate therefore still gives E[S(W)] = 0.
Every marginal is 0.1. The kernel on r = |W ∩ A| is
C(r,2) − r/3 + 100/1176, minimum at r=1 and strictly above −1.
Hence this is a normalized full-support field. Unit scale preserves the
unit coefficient of a shared pair with no estimated strength. A scenario
mixture does not count overlapping draws as independent likelihoods.
The window matches RECENT5. No tuning, signed-slot features or physical claims.

For H = |W ∩ B| the sums of internal, crossing and outside pair weights
are S, −2S and S respectively. Uniform averaging conditional on H gives

    P(H=j) = Hypergeom(50,k,5)[j] · (1 + c_j S(B))
    c_j = C(j,2)/C(k,2) − 2j(5−j)/(k(50−k)) + C(5−j,2)/C(50−k,2).

Both c4 and c5 are positive at all three declared sizes. Thus the same
basket globally maximizes both tails despite the absence of marginal signal.
For each scenario its contribution to S(B) is
C(r,2) − (k−1)r/12 + C(k,2)20/(49·48), now r = |B ∩ A|.
On integers 0..5, C(r,2) = max over d=0..4 of [dr − d(d+1)/2].
Exchange the two finite maxima. For each of 5^5 slope vectors choose the k
largest summed linear coefficients, then keep the best objective. Resolve
all ties by earliest membership in seeded priority. This is exact optimization
within one model, not 3,125 predictive models. Log scenario overlaps and
unrestricted optima to quantify the cost of nesting.

## Frozen comparison

* Each active post-2026-06-02 HEPS era ledger separately through 2026-12-11.
  Warm up eight rows for E0039, update incumbent likelihoods from draw six.
  Score draws 9–56, 48 targets per game. XTRA retains pending official
  verification flags. Prefix only, hash decisions before revealing each target,
  update afterwards. No oracle or bonus ball.
* One new field and selector. Optimize K13, then the best K10 inside it,
  then K7 inside K10. Primary compression test K10. K7 probes near-enumeration,
  K13 anchors comparison. Adaptive readout stops before either tail falls
  below 90% of its K13 level (one tenth relative loss budget, not a fitted
  threshold). Report actual loss and unrestricted bound even when it stops.
  Flat marginal selection on this field is exactly the seeded random basket.
  No other challengers or searches.
* Matched controls at each K and each realized adaptive K. Uniform shuffled
  priority, frequency, RECENT5 and E0030 via its prototype. Include E0039
  fixed Main discount and XTRA absence premium (0174eab), Main E0042 tie
  average and adaptive recency discount (64917db). Keep their internal
  K13 definition, truncate only final ranking. Use E0042 Python rounding
  at 14 decimals and common Random(20260905 + zero-based index + 100000
  for XTRA only) permutation. Check against branch freezes. These are
  reconstructions, not historical submissions.
* After acquisition freeze, enumerate all legal combinations and use E0022
  four_plus_first Johnson in ascending coordinate order for every basket.
  Budget min(20,C(k,5)) distinct lines. Score actual best overlap, 4+ and
  exact five on one line, line counts and exact unconditional union masses
  (including four inside and one outside). No assembly model search.
* Report exact legal-line log loss in nats, paired loss minus uniform and
  controls (negative better), H histogram, mean H, H≤1, H≥3, H≥4 and H=5,
  modeled tails, combinations and exposure. Use size-specific exact nulls.
  Descriptive paired circular block intervals, length four, 10,000 samples,
  seed 20261212, 95%, no significance claims. Draw is the unit.

## Stop rule

Per game, require lower mean log loss than uniform and each applicable
control first. Require more 4+ acquisitions at K10 than random expectation
and every realized control with no reduction in five, mean H or increase in
catastrophes versus incumbent. Require a smaller adaptive basket with no
loss of observed 4+/5 versus own K13 for a compression claim. Any missed
gate ends the corresponding claim. Archive after one run regardless.
No historical result licenses promotion. Two games, three sizes, one
derived stopping rule and multiple controls/endpoints are exploratory.

If independently justified later, freeze code, ledger hashes, fields, K,
baskets and portfolios remotely before each new target. Count missed
freezes, never backfill. Plan a single terminal comparison per game with
Holm across games, hierarchical endpoints, no interim promotion. Target
at least 0.005 nats/draw gain and 0.005 absolute K10 four-plus gain.
Plan at least 2,000 paired targets per game and increase before starting
using draw-level variance, discordance and dependence for 80% power.
Treat five as descriptive until separately powered. Require independent
implementation and governance review.
