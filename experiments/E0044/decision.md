# E0044 · Where further portfolio search stops paying off

**Evidence classification** INSUFFICIENT_EVIDENCE for prediction.
**Architecture status** experimental. Retain the verified template and
bounds as research controls. No authority, no change to live forecasts.
Mathematical results below concern coverage and optimization of a specified
law. They do not require that law to be right about the lottery.

[Proof and predeclared comparison](protocol.md) · [Refinement](bound.md) ·
[Matched results](results.md) · [Per-prefix certificates](certificates.csv) ·
[Main portfolios](Main.csv) · [XTRA portfolios](XTRA.csv)

## Answer to the architecture question

Fourteen is the smallest number of distinct coordinates that permits
the maximum uniform four-plus coverage with twenty lines. Use eighteen
mutually compatible lines on thirteen symbols plus two more containing
one additional symbol. Every pair shares at most two coordinates.
Each line covers 226 distinct full-space winners with no double-counting.
This reaches 4,520/2,118,760 (0.21333% rounded to five decimal places
in percent units, approximately one in 469). The exact-five rate is
20/2,118,760 for every twenty-distinct-line portfolio under IID.

The construction is checkable directly. Minimality uses the published
A(13,6,5)=18 from [Brouwer's constant-weight table](https://aeb.win.tue.nl/codes/Andw.html).
The spanning-forest argument in the protocol reduces PR #11's K13 upper
bound from 820 to 812 internal states (63.09%), or at most 4,512 globally.
The exact K13 optimum remains open here. The existing deterministic
K13 Johnson covers 4,488 globally. Reaching the global ceiling adds only
32 states, about 0.00151 percentage points. A random full-space portfolio
already nearly saturates this ceiling. The advantage of the code is
achieving it on a compact support. Comparing its 920/2,002 internal
coverage with K13's 788/1,287 alone would reverse the global comparison.

## The more consequential finding

The fixed E0039 model is a mixture of product laws. An exchange identity
gives a bound on all portfolios, including unrestricted searches over
50 numbers. Combine a feasible allocation with the bound to estimate
the greatest improvement any algorithm could still achieve, without
having to know the true optimum.

| Game | Minimum original 4+ ratio | Minimum refined 4+ ratio | Minimum refined exact-five ratio | Mean 4+ mass achieved | Mean possible extra 4+ mass, at most |
|---|---:|---:|---:|---:|---:|
| Main | 96.252% | 98.849% | 98.462% | 0.002386045 | 0.000017111 |
| XTRA | 96.957% | 99.694% | 99.616% | 0.002805207 | 0.000003562 |

Ratios are lower bounds rounded down, not hit probabilities. Original
95% four-plus gate passed on each prefix. The second bound was derived
after seeing results and tightened every prefix by requiring a common
favored-class count across mixture components. The analytic inequalities
are exact, numerical evaluations use double precision. No interval
arithmetic or proof of optimality for the mixed field is claimed.

On the same K14 supports, Johnson covers 4,492 states and loses only
about 0.0000165 Main and 0.0000196 XTRA in mean modeled probability.
No optimizing swap used an outside coordinate. Starting at ranked labels
and stopping immediately would give up just 4.27e−8 and 1.4e−9 on
average. Thus unrestricted local search did not identify a reason to
abandon the top fourteen for these particular mixtures. It offers no
general theorem about marginal ranking.

**Recommendation.** Before commissioning another assembly search,
compute a feasible portfolio and a global ceiling. If their absolute
difference falls below the predeclared effect worth pursuing, stop.
For the present field even perfect reoptimization could not have added
0.001 in mean modeled probability over these targets. Direct research
attention to independent validation of the field. A materially different
posterior might justify different support or deliberate overlaps.

## What actually happened

Each lane used its own 56 canonical rows of the active post-2026-06-02
HEPS era through 11 December. E0030 likelihood updates start at draw six,
scoring at draw nine. Both 48-target replays are discovery evidence.
No oracle inputs. No historical forecasts regenerated for prospective
credit. XTRA retains pending official verification where recorded.
Mixed or unknown draw methods supply no physical inference.

* Main retained four on 11 September. XTRA retained four on 14 and
  28 August. In all three cases the best line had three. No other code
  support acquired four. Neither lane assembled a four or five.
  Given the small probabilities this is unsurprising. RECENT5 on the
  template achieved one four-plus draw in each lane, E0030 one in Main.
* E0039 loss minus uniform in nats was −0.00409 Main (descriptive
  paired interval −0.03687 to +0.03002) and −0.03386 XTRA (−0.07024
  to −0.00078). The XTRA result warrants following its existing shadow.
  Group/window selection used historical evidence overlapping these
  draws. These intervals ignore that selection and multiplicity and
  cannot certify a predictive advantage. A higher hit count or score
  on this history does not establish persistence.
* The field is held fixed for optimization comparisons. J13/J14 use
  E0039 top coordinates and the repository Johnson objective. J_same
  uses the code's actual support. MJDO13 applies PR #11's equal-weight
  MEPF distribution and dual4 rule to actual E0039 baskets. Its
  conditional scores never stand in for full-field probabilities.
  uniform, RECENT5 and E0030 use the same template and their own
  rankings. Uniform is one seeded permutation plus the exact nulls.
  U4 includes winners with a fifth coordinate outside the support.
  H compares acquisition only at matched support sizes. K13 vs K14
  portfolio comparisons share line exposure, not candidate exposure.

## Audit trail and stopping policy

No new training or search over historical parameters. Before replay we
explored cyclic orbit symmetries and a bounded outcome-free K13 local
search for collision reduction. Neither supplied twenty disjoint K13
lines. The published upper bound resolves infeasibility. Only the single
K14 construction and assignment rule entered evaluation. Protocol and
construction a830292, frozen implementation 7d34dc0, scorecards and
post-replay bound plan cfa324e. Per-target hashes identify logical
freezes, not independent timestamps.

From repository root using Python 3.15, NumPy 2.5.4 and Node 24.12

    python scripts/validate_active_data.py
    python experiments/E0044/test_certificates.py -v
    python experiments/E0044/replay.py
    python experiments/E0044/audit.py

Replay regenerates only this experiment's two scorecards. Audit reads
them and independently recomputes overlaps, full-field losses and the
refined bound, writing certificates and tables. Each row contains the
twenty lines, H, best and line counts, uniform state count, common-law
probabilities and target-level metadata. Start, final, moves, bounds,
losses and freeze digest refer to the same target across all eight arms.
Moves index zero-based label positions, not lottery coordinates.
Use a single row per draw for field comparisons.

The tests enumerate small laws, verify a plateau optimum, check global
coverage and reproduce both games' December 1 E0030 and E0039 frozen
baskets and marginals. No changes to the legacy E0035 test. The
prospective policy in the protocol applies only if separately approved
for research. At 0.004 paired discordance and 0.001 absolute gain,
a simple independent-draw planning calculation gives approximately
(2.24+0.84)²·0.004/0.001² ≈ 38,000 targets per lane. This illustrative
scale favors continuous proper-score evaluation over premature rare-hit
claims. Preserve the registered E0039 schedule without restarting it.
