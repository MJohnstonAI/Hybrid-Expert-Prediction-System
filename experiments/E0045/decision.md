# E0045 · What did E0039 actually predict?

**REJECT** the tested conditional recurrence rule under the predeclared
gates. Architecture status archived. Retain the decomposition as a
diagnostic. No authority or change to any prospective series.

[Protocol](protocol.md) · [Tables and likelihood paths](results.md) ·
[Main](Main.jsonl) · [XTRA](XTRA.jsonl) · [Permutation bands](permutations.json)

## Discovery result

Each entry is a realized mean log probability gain in bits per target.
Composition is common to E0039 and E0045 by construction. Add the
composition column to either identity column to get the corresponding
total gain against IID.

| Game | Composition | E0039 identity | E0045 identity | E0045 identity 95% block interval |
|---|---:|---:|---:|---:|
| Main | +0.005709 | +0.000196 | −0.008777 | −0.024327 to +0.008134 |
| XTRA | +0.049195 | −0.000347 | +0.010811 | −0.016353 to +0.037281 |

**Main.** E0039 has little measured gain in either component. Age
redistribution worsened full-field loss relative to uniform and E0039.
K14 mean H fell from 1.646 to 1.271. Draws with zero or one retained
winner rose from 21 to 30. Both acquired four once.

**XTRA.** Giving all identities equal probability within a count class
retained the entire E0039 historical gain and slightly improved mean
loss (14.532242 vs 14.532482 nats). The extra recurrence feature reached
14.524748, a favorable point estimate. Its cumulative identity gain of
0.519 bits corresponds to a likelihood ratio of only 1.433 against
exchangeability. Randomized totals ranged from −1.380 to +1.136 bits
in the central 95%. K14 retained 86 winners vs 85 for E0039 and acquired
four on three draws vs two. Catastrophes increased from 19 to 20.
K13 acquired four once under each method. Neither game cleared the
identity interval gate. These results do not prove conditional
exchangeability or rule out other identity features.

Across 48 draws per game neither E0045 nor E0039 acquired five or
assembled a four-plus line at either size. RECENT5 assembled one
four-plus draw per lane at K14. Counts at different K share outcomes.
A modeled union mass increase under a changed law does not independently
validate acquisition or assembly. Even small differences between almost
tied marginal probabilities can change many selected identities.

## Interpretation and next decision

The actionable distinction is between a group-count forecast and a
ranking **inside** the groups. An apparent XTRA gain in the former
does not justify high-confidence individual seats. Continue evaluating
the original E0039 shadow under its own schedule. For future research
report both score components before interpreting the top numbers.
Require a predeclared, independently supported source of identity
information before another conditional model is tested. No age-window
search, parameter rescue or additional shadow is recommended.

All 56 rows per lane belong to the active post-2026-06-02 HEPS era.
Results are prefix-only discovery evidence, with overlap in the prior
selection of the eight-draw feature. XTRA retains qualified provenance,
and mixed draw methods support no causal equipment claims. The
permutations preserve observed counts and hold past forecasts fixed.
They cannot reconstruct an independent chronology. The [protocol](protocol.md)
records inference limits, search exposure and prospective requirements.

## Reproduction

From repo root with Python and NumPy, run

    python scripts/validate_active_data.py
    python experiments/E0045/test_model.py -v
    python experiments/E0045/replay.py
    python experiments/E0045/report.py

Protocol commit 8d54aaa and executable checkpoint d9724a1 preceded
scoring. Replay writes only the two scorecards and permutation bands.
Report verifies prefix and decision hashes, revealed winners, posterior
continuity and realized overlaps before writing tables. Each JSON line
contains the pre-reveal group, six count probabilities, age ranks,
posterior entering the draw (longer, neutral, shorter absence), incumbent
log weights and all 14 decisions. Plans contain pools, actual lines and
own-law full-space union masses. Outcomes, losses and the updated
posterior follow the logical freeze. Hashes do not establish prospective
timestamps. The E0044 template is copied locally from revision 4bca41d
because it is absent on base main. The E0045 comparison uses the fixed
initial assignment for all K14 methods, without E0044 swaps.
