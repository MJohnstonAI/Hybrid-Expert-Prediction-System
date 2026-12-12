# E0043 · Pair recurrence cannot support reliable compression

**REJECT** this acquisition proposal. Architecture status **archived**.
No production, prediction or betting authority. One historical discovery
evaluation, no retuning. [Protocol](protocol.md) committed at bd56474,
[solver](model.py) and [replay](replay.py) at f6f83fa before scoring.
These commits document execution order, not prospective timestamps.

## Decision by game

The two ledgers each contain 56 draws from 2 June to 11 December 2026.
Each provided 48 scored targets after eight initial rows. All figures below
are for the new selector. [Matched tables](results.md) include controls,
paired uncertainty, exact nulls and remaining line counts. The [Main](Main.csv)
and [XTRA](XTRA.csv) files include every basket and loss, even on failures.

| Game | K | Mean H | H≤1 | H≥4 | H=5 | Draws with a 4+ line | Draws with a 5 line |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main | 13 | 1.542 | 22 | 1 | 0 | 0 | 0 |
| Main | 10 | 1.146 | 33 | 1 | 0 | 0 | 0 |
| Main | 7 | 0.792 | 39 | 1 | 0 | 1 | 0 |
| XTRA | 13 | 1.271 | 35 | 1 | 0 | 0 | 0 |
| XTRA | 10 | 1.021 | 40 | 1 | 0 | 1 | 0 |
| XTRA | 7 | 0.771 | 42 | 0 | 0 | 0 | 0 |

* **Main.** Full-field loss was 0.00673 nats/draw lower than uniform
  (paired descriptive interval −0.03834 to +0.02332), but 0.00378 higher
  than E0042 adaptive. At K10, RECENT5 captured all five once and E0030
  captured four once. Our one four was 24 November, also the only four at
  K13 and K7. Only the K7 portfolio covered it (three lines, one draw).
* **XTRA.** Loss was 0.00879 higher than uniform (−0.01879 to +0.03459)
  and 0.04265 higher than E0039. K10 tied RECENT5 on four-plus. The one
  acquisition on 22 September survived K13 and K10, with one K10 line
  covering it. K7 discarded a required number. No fitted state crossed games.

Neither game cleared the proper-score or K10 acquisition gate. Under IID,
K10 expects just 0.196 four-plus and 0.0057 five-number acquisitions per
48 targets. One four is weak evidence even for a single fixed-size method.
The three sizes share outcomes. There is no evidence of reliable survival
at any tested size, including K13. The model forces E[H]=k/10, so a
historical mean above that value cannot be its own forecast of a mean edge.

## Why the compression gate stayed closed

A practical result is an exact test of feasibility. On every prefix we
computed both the best nested basket and the best unrestricted basket.
At K10 the nested solution kept on average 34.32% of Main K13 four-plus
mass and 22.39% of five mass. XTRA retained 34.05% and 22.13%.
Even allowing K10 to pick afresh from all 50, the highest five retention
on any prefix was 23.64% or less on Main and 24.27% or less on XTRA.
The nested search lost only about 0.00000151 and 0.00000080 of absolute
five probability respectively. The field is too diffuse. Searching more
baskets cannot recover the missing mass.

In fact a **history-independent bound** follows from the protocol.
For any k the scenario energy is convex in overlap r. At k=7 or 10
its maximum is at r=5. Thus

    S(B) ≤ 10 − 5(k−1)/12 + C(k,2)20/(49·48).

The optimum K13 has at least uniform five mass by averaging over random
13-sets. Divide the upper bound for F5(k) by that lower bound for F5(13)
to obtain

    F5(k) / F5*(13) ≤ C(k,5)/1287 · [1 + 10·max S / C(k,2)].

This caps K10 at 48.45% and K7 at 7.60% even before seeing a history.
Consequently the 90% rule **must** select K13. Its matched comparison
duplicates K13 on all 48 targets in each game. This post-design deduction
makes the adaptive result structural, with no evidence of timing skill.
It applies to this field and comparator only. It does not establish an
impossibility for more informative laws. More generally, given any normalized
field, the mass of its largest C(k,5) atoms bounds F5 for every k-basket.
The analogous F4 bound uses C(k,5)+(50−k)C(k,4) atoms. Either bound can
rule out compression without choosing a basket.

## Assembly and information

For any frozen portfolio let D be its number of distinct four-subsets and
J the number of internal five-sets within one replacement of a line. Its
exact full-space four-plus state count is J+(50−k)D. Each outside winner
has exactly one internal quartet. This explains how easier conditional
assembly can accompany lower overall coverage.

| K | Legal lines | Played per target | Internal J | Distinct quartets D | Full-space states |
|---|---:|---:|---:|---:|---:|
| 7 | 21 | 20 | 21 | 35 | 1,526 |
| 10 | 252 | 20 | 251 | 87 | 3,731 |
| 13 | 1,287 | 20 | 788 | 100 | 4,488 |

All portfolios had 20 distinct lines, 960 lines per arm per size per game.
The code enumerates all when fewer exist. Uniform exact-five probability
is always 20/2,118,760 here. K7 covers every four-plus acquisition, but
its acquisition probability is small. Assembly used the common deterministic
Johnson control. No MJDO or oracle lift is claimed. Selection optimizes
basket events, not the particular union of those 20 lines. The latter
masses are evaluated directly on the deduplicated full-space neighborhood.

The seeded random control also implements marginal ranking of the new
field, since all 50 marginals tie. Relative to that same-field control,
optimization increased mean modeled K10 four-plus mass by 0.00144 Main
and 0.00138 XTRA. This demonstrates a decision difference even with
identical marginals. The realized comparison did not establish prediction.
The mathematical contribution is the simultaneous optimizer and certificate
for this specific low-rank interaction family. No priority claim is made.

## Reproduction and limits

From the repository root with Python and NumPy (run used 3.15.0 and 2.5.4)

    python scripts/validate_active_data.py
    python experiments/E0043/test_replay.py -v
    python experiments/E0043/replay.py
    python experiments/E0043/summarize.py

The last two commands regenerate only E0043 artifacts. The row number is
one-based within its ledger. Each hash covers the game, prefix digest,
priority and all decisions including actual portfolios before scoring.
To recover a row's lines call replay.portfolio on its sorted integer basket.
Adaptive=1 flags the realized size for every arm. Overlaps are oldest first.
max4/max5 are unrestricted optimal probabilities, retained columns use
the nested K13 denominator. The first eight rows are training only.

Controls follow E0030 and the [E0039 fixed shadows](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/tree/0174eab0efe0a314e577ca3fbcedaf3d46ce68c1/experiments/E0039)
and [Main E0042](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/tree/64917db5cf3b27b0f001ee594f4a9ece0ab62a37/experiments/E0042).
Use the acquisition E0039 from PR #8, distinct from the decade study on
another branch. Seven archived K13 control baskets matched. Common Python
rounding may differ from NumPy at decimal boundaries. Seeded ties can
matter. No repeated seeds or outcome-selected tie rules. [PR #11](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/pull/11)
motivated the joint comparison. Historical controls include post-hoc
designs. The active post-2026-06-02 HEPS era mixes draw methods, and
XTRA retains qualified provenance. No equipment interpretation is made.

**Prospective recommendation.** Archive this formulation. If review
independently justifies a successor, apply the [frozen design](protocol.md)
with a new independent pre-draw record. Check feasibility analytically
first. For scale, with 0.014 paired four-plus discordance, a 0.005 effect,
two-sided 0.025 per game and 80% power, a normal approximation needs
about (2.24+0.84)²·0.014/0.005² ≈ 5,313 independent draws per game.
This illustrative planning assumption requires revision for dependence
and additional comparisons. Use the larger horizon required by the
paired loss and acquisition gates. A 48-draw replay cannot certify this.
