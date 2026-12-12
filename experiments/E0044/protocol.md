# E0044 · Minimum support and certified portfolio regret

12 December 2026, Codex, mathematical architecture challenge to Q003 and
Q013, base 63241b9. Experimental paper study, zero authority. One new
decision rule, no new predictive model. [Construction](packing.py).

## Priority and prior evidence

E0043 (separate branch, 6712d2b) solved its two basket objectives exactly
but its field could not support compression. E0038's compression-free
approach lacked a global optimality guarantee. E0030 tested greedy coverage
over 128 sampled centers. E0040 and E0041 established small-budget
disjoint coverage. PR #11 uses a conditional K13 posterior and quotes
820 internal states as a ceiling. Whether 820 is *attainable* matters.
Another fitted interaction is hard to identify from 56 draws. Resolving
the budget geometry and bounding the headroom of any optimizer under a
given law is falsifiable now and directly targets a four-plus line.

## A sharp change between 13 and 14

Let B(L) contain all winning sets sharing at least four numbers with line L.
Its size on n numbers is 1+5(n−5), so 226 globally. Two balls intersect
iff the centers share at least three numbers, by the triangle inequality
and a midpoint construction. Thus equality in the union bound requires a
binary constant-weight code with weight five and Hamming distance ≥6.

[Brouwer's code table](https://aeb.win.tue.nl/codes/Andw.html) gives
A(13,6,5)=18 and A(14,6,5)=28 (d=6 table, column w=5). The published
upper bound at 13 is an external mathematical input. We do not claim
to reprove it. The construction here independently verifies the lower
bound at 13 and sufficiency of 14 for twenty. Its first eighteen blocks
are four orbits of length four and one of length two, found by searching
compatible orbits. The last two add a single new label. They consume
the minimum possible number of seats outside thirteen, since nineteen
lines confined to thirteen must already collide. No outcomes used.

**Stronger K13 ceiling.** Join the twenty centers whose balls intersect.
Each connected component has a representative independent of those from
the other components, so there are at most eighteen components. Insert
parents before children along a spanning forest. Every non-root loses at
least four states already present. Centers sharing three points have four
midpoints (the common three plus one from each difference), and those
sharing four have at least n−4 common states. This counts newly lost
volume without assuming pairwise losses add. Consequently K13 covers
at most 20·41−8=812 of 1,287 internally and 20·226−8=4,512 globally.
These are upper bounds, not assertions of attainability. Exact-five
coverage is twenty globally regardless of collisions. For any positive
field p the overlap penalty is at least 8 min_W p(W) for K13.

The template reaches 4,520 globally on fourteen labels. Even the best
wider support cannot increase uniform coverage. This solves the minimum
support problem for full four-plus volume, not the problem of forecasting
which fourteen labels to use. Larger support changes the conditional
denominator. Never compare conditional percentages as absolute lift.

## Probability certificate

For a fixed-size product law p(W)=product(w_i for i in W)/Z write m(L)
for the full probability of B(L). By counting the unique replacements,

    m(L) = p(L) [1 + sum_{i in L}(1/w_i) · sum_{j outside L} w_j].

For centers T+i and T+j sharing four coordinates T, pair outcomes by
exchanging i and j. Only sets containing exactly one of i,j and three
members of T change coverage. Thus

    m(T+i)−m(T+j) = (w_i−w_j) e3(w_T) sum_{a outside T+i+j} w_a / Z.

The highest five weights maximize both individual ball mass and line
probability. For any mixture of such laws, an upper bound on any twenty
lines is twenty times the mixture-weighted component maxima, capped at
one. Sharpen this by summing the best twenty distinct centers in each
component. Monotonicity permits a best-first traversal of increasing
rank tuples starting at ranks 0..4. Every legal tuple is reachable via
unit increments with nonincreasing score. Ties do not change the bound.
Component maxima need not occur together. A feasible union divided by
this upper bound certifies a lower bound on its fraction of global optimum
over **all** twenty-line portfolios, even overlapping portfolios on fifty
labels. This is an internal decision guarantee conditional on the law.

If fourteen or more labels tie for maximum weight in one product law,
putting the template on them simultaneously attains both upper bounds.
This solves the pure E0039 group component whenever the favored class
has at least fourteen members. For the mixed law measure the actual gap.

## Predeclared historical challenge

* Independently score canonical Main and XTRA draws 9–56, through
  11 December. E0030 updates from draw six. Use E0039 fixed fields
  (Main discount, XTRA unseen-eight) exactly as in its prospective code.
  No physical or bonus-ball features. XTRA provenance remains qualified.
  Existing outcomes and E0043 results known. Discovery only.
* Initialize labels in descending template degree (ties by label) with
  E0039 marginal order (14 decimals and E0039 priority). Improve the sum
  of twenty m values by the best single label transposition, including
  unused coordinates, up to twenty moves. First lexicographic move on
  ties, stop at gain ≤1e−14. One starting point, no restarts. No candidate
  prefilter. All moves retain disjointness. Record initial and final mass,
  support, actual lines and upper bounds before accessing the outcome.
* Compare E0039 top-13 and top-14 pure Johnson four-plus-first, MJDO
  dual4 on the same actual E0039 top-13, the same template on random,
  RECENT5 and E0030 top-14 supports, plus Johnson on the optimized
  support. Use twenty distinct lines throughout. All union masses use
  the common E0039 field and the uniform law. Also report exact random
  twenty-line expectation. The bonus in MJDO is its archived constant.
* Gate predictive interpretation on prequential full-field log loss vs
  uniform, cumulative frequency, RECENT5 and E0030, and corroborating
  actual outcomes. No historical promotion. Report H, 0/1, four-plus,
  five, actual line successes and paired uncertainty per game. Circular
  four-draw blocks, 10,000 replicates, seed 20261212, descriptive 95%.
  Draws are units. No oracle, alternative seeds or look-back searches.
* Primary mathematical test is global volume and the bound above.
  Treat the allocator as near-optimal under E0039 only if the certified
  fraction reaches 95% on every scored prefix in that game. Otherwise
  report the shortfall without parameter changes. This threshold is a
  decision tolerance. No forecast skill inferred from passing it.
* For any prospective successor precommit each field, assignment, code,
  hash, exposure and timestamp before each target. Score missed freezes
  as missing. One terminal review per game with Holm across games.
  Plan ≥2,000 draws, enlarged before starting for 80% power at 0.005
  nats paired gain and 0.001 absolute four-plus gain accounting for
  discordance and dependence. Require independent review. This study
  opens no active forecast series.
