# HEPS current research state — 12 December 2026

**Purpose:** Short, model-independent research handoff. Read `AGENTS.md` and mandatory governance first; this snapshot is an index, not a replacement for binding doctrine. Update this document by dated successor edits as evidence changes. All new research discussed here is paper-only; archival merge is not algorithm promotion.

## 1. Canonical state and research objective

- Active post-2026-06-02 HEPS era, not a homogeneous mechanical regime. Main and XTRA fitted state must remain separate. Game format 5/50 + PB 1/16; no pre-June history in active state. Unknown mechanism/machine metadata are not evidence of physical effects.
- Both canonical JSONL ledgers have 56 rows through 2026-12-11; Main internal ID 56, XTRA ID 1780. [Main manifest](../data/draw_manifest.json), [XTRA manifest](../data/powerball_xtra_manifest.json). XTRA provenance-qualified rows retain pending official-source verification. Original ledger prefixes preserved.
- Director's research success metric: at least one line with 4 or 5 matching main coordinates in a portfolio of at most 20 distinct lines. Report exact 5 separately; PB is a separate research field. Acquisition is the principal bottleneck.
- K13 is the incumbent comparison size, not a universal research constraint. Investigate K7/K10/K13 or a small justified set of fixed/adaptive K, with matched-size controls, pre-draw selection, proper-score gates, and identical downstream exposure. No hidden reserve pools or retrospective expansion.

## 2. Research map — read only what is relevant

| Study | Location | Finding / authority |
|---|---|---|
| E0037 cold residual | [Decision](../experiments/E0037/decision.md) | Main rejected; XTRA unseen-last-eight merits shadow only. |
| E0038 pair displacement | [Decision](../experiments/E0038/decision.md), [handoff](../experiments/E0038/HANDOFF.md) | Ten external means reproduced with hold-empty boundary convention; XTRA translation not established beyond smoothing/marginals/chance. Experimental, zero authority. |
| E0039 group recalibration | [Decision](../experiments/E0039/decision.md), [protocol](../experiments/E0039/protocol.yaml) | Main incumbent-group odds .8; XTRA unseen8 odds 1.25; each mixed 50/50 with incumbent. Historical 72/220 hits per lane; incumbent Main 51, XTRA 41, uniform expected 57.2. Paper-only 52-draw shadow; no production weight. First freeze Dec 1; missing future forecasts remain missing, not regenerated. |
| E0040 PB-aware coverage | [Decision](../experiments/E0040/decision.md) | Historical coverage challenger; no validated predictive advantage. |
| E0041 rotation-invariant pair distances | [Decision](../experiments/E0041/decision.md) | Negative Main replay; uniform inclusion probabilities. Zero slate authority. |
| E0042 tie-averaged / adaptive recency | [Decision](../experiments/E0042/decision.md), [recency follow-up](../experiments/E0042/recency_followup.md) | Negative primary challenger; keep paper comparators. |
| MEPF PR #9 | [Report and replay](../collaboration/contributions/chatgpt_2026-12-07_mepf/README.md) | Main exact-five 70/1380 (5.07%), XTRA 30/1380 (2.17%), conditional oracle K13. Discovery, not prospective edge. |
| Astra PR #10 | [Independent audit](../collaboration/contributions/astra_2026-12-07_oracle/README.md) | Reproduced MEPF; rejected higher-order elimination challenger. Main gains concentrated in three dates; model confidence cap and calibration mismatch unresolved. |
| MJDO PR #11 | [Report, replay and acquisition challenge](../collaboration/contributions/chatgpt_2026-12-09_mjdo/README.md) | Main 196/300 (65.33%) and XTRA 204/300 (68%) 4+ on ten historical oracle dates; not established superior to Johnson. |

Canonical registry: [experiments/registry.csv](../experiments/registry.csv). E0038–E0042 retain distinct IDs. MEPF/MJDO contribution packages retain experimental status and no new experiment IDs until separately registered.

## 3. Assembly benchmark: 20 lines from an oracle K13

Oracle baskets contain the five known target winners plus eight uniformly sampled nonwinners. The target is excluded from model training, but oracle basket construction uses the answer. This tests assembly only. Thirty baskets per date measure decoy sensitivity, not thirty independent lottery outcomes.

| Ten-date replay, Nov 6–Dec 8 | Main 4+ / exact 5 | XTRA 4+ / exact 5 |
|---|---:|---:|
| MEPF | 101 / 6 | 146 / 5 |
| Previous game-specific leader | 129 / 30 | 170 / 7 |
| Pure Johnson | 177 / 4 | 177 / 2 |
| Weighted Johnson | 192 / 6 | 193 / 8 |
| MJDO | 196 / 5 | 204 / 8 |

Denominator 300 per lane; exact five is included in 4+. Pure Johnson's deterministic geometric coverage is 788/1287 (61.23%), distinct from realized hit frequency. Random twenty distinct lines give 4+ expectation 47.92%, exact five 1.554%, conditional on oracle K13. Union bound on geometric 4+ coverage is 820/1287 = 63.714%; observed samples can exceed this without establishing predictive advantage. MJDO greedy objective = uncovered MEPF probability mass of radius-one Johnson neighborhood + 4 times exact-line mass. Bonus 4 was exploratory. Incremental advantage versus pure Johnson has intervals spanning zero.

Dec 11 post-hoc continuation (same decoy streams and frozen formulas): MEPF Main 10/30, XTRA 23/30 4+; MJDO 21/30, 18/30; no MJDO exact five. Eleven-date running totals MJDO Main 217/330 (65.76%), XTRA 222/330 (67.27%), exact five 5 and 8. This is a conversation-reported diagnostic, not part of the original pinned ten-date replay archive. No Dec 11 prospective slate was delivered; do not reconstruct and count it as a forecast.

## 4. Acquisition evidence and original assignment

[Dec 8 E0042 freeze and scorecards](../cycles/2026-12-08/): Main actual K13 hits RECENT5 2, adaptive discount 1, E0039 1; paper lines best 1/5, no PB matches. In the 49-target E0042 historical comparison, RECENT5 retained 61/245 with mean exact-line loss delta -0.004064 nats vs uniform; original discount 77/245 (-0.002215); tie averaging 71/245 (+0.002234). Neither historical selection nor one draw proves lift. Compare probability fields first, then compression.

**Adaptive minimum viable acquisition (addressed in E0043).** Design one original, regularized acquisition hypothesis with at most three formulations including ablations. Separate probability-field information gain from optimization gain. For normalized full-space field p(W), estimate F5(B)=sum_{W subset B} p(W), and F4(B)=sum_{|W intersect B|>=4} p(W). Marginal Top-K optimizes expected hits, not generally joint containment; for a single positive product-weight field, check whether a top-weight basket is already optimal before coding. For mixtures or dependent fields test whether joint-mass optimization changes the basket usefully. Use elementary symmetric polynomials and incremental swaps where valid.

For uniform 5/50, E[H]=K/10, P(H=5)=C(K,5)/C(50,5), P(H>=4)=[C(K,4)(50-K)+C(K,5)]/C(50,5). All fixed-size baskets are equivalent under this null. K7 has 21 combinations, K10 252, K13 1287. Smaller K is useful only if containment and downstream success justify the compression. Twenty distinct legal lines have uniform exact-five mass 20/C(50,5) regardless of basket size when all twenty are selected.

Use strict walk-forward target exclusion, no oracle in acquisition, proper full-space score versus uniform and simple models, H=0..5 distribution, size-matched controls, matched line budget min(20,C(K,5)), end-to-end 4+/5, draw-level uncertainty, chronology/dependency controls and a predeclared prospective horizon. If adaptive K is used, report realized K and match control exposure date by date. Use existing MJDO and pure Johnson for stage-isolated assembly comparison, not as validated production methods. No unbounded parameter search; stop after first decisive evaluation and archive both failures and successes.

## 5. Consolidation and validation

On 2026-12-12, director approved archival integration of PRs #9–#11 and #7–#8, retaining all original research decisions. MEPF and MJDO JS function replays against canonical prefixes exactly matched archived JSON. E0038: 616 portfolio scorecard rows checked for target, line hit counts, budget, overlap and candidate membership; ten archived boundary reproduction flags checked. E0039: 440 acquisition rows checked for legal K13, hits and summary totals. These are archive/structural checks, not a rerun of the original E0038/E0039 Python fits. Full Python regression suite was not executable directly in the integration session. Subsequent GitHub Actions logs for the E0038 and E0039 reconciliation heads each report 70/71 unit tests passing; the sole failure is the pre-existing E0035 test_full_protocol_replay_and_emit_result (tests/test_e0035_uncertainty_k13.py:39), which asserts the historical cutoff 2026-09-11 against the rolling canonical cutoff 2026-12-11. XTRA v35.3 checks passed on both heads. CI is not all green; fix the historical test fixture/cutoff separately without modifying historical results or weakening assertions. [E0038 CI](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/actions/runs/48996739226) and [E0039 CI](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/actions/runs/48996826778). Reconciled registry without changing prior entries. Before this handoff, all 594 pre-existing files other than the registry were unchanged by blob SHA. No production code, ledgers, frozen cycles or binding governance changed. Older PRs #1–#4 remain untouched pending doctrine review.

To conserve model allowance: read this after mandatory governance, open only directly relevant artifacts, run compact executable checks instead of recursively loading the repository, and summarize results in <=750 words. Follow the governance hierarchy whenever this dated summary differs from source decisions.

## 6. Research update · 12 December 2026 after consolidation

* [E0043 decision on its separate branch](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/6712d2be228517f844975b8add5760c256973472/experiments/E0043/decision.md) · REJECT. Pair recurrence with flat marginals permits exact joint compression but cannot preserve even half the optimal K13 five mass at K10. This limit is field-specific.
* [E0044 portfolio certificates](../experiments/E0044/decision.md) · INSUFFICIENT_EVIDENCE for prediction. A verified 20-line template on fourteen numbers attains the global four-plus uniform ceiling of 4,520 states. Fourteen is minimal using [A(13,6,5)=18](https://aeb.win.tue.nl/codes/Andw.html). The stronger K13 conditional upper bound of 812/1,287 supersedes the loose 820 bound in section 3. Exact K13 optimum unresolved.
* [E0044 scorecards and bounds](../experiments/E0044/results.md) · 48 historical targets per game. The portfolio achieved at least 98.84% Main and 99.69% XTRA of optimal **modeled** four-plus probability on every prefix under E0039, using a post-replay refinement. Neither game assembled a four or five with this rule. Use the gap to a global upper bound to decide if further optimization matters. Prioritize prospective field validation, especially the existing XTRA shadow. No new slate authority or changes to the E0039 horizon.
