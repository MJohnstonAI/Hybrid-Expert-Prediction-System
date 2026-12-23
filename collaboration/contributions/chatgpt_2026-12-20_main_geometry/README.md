# HEPS Main | Geometry and candidate acquisition | 20 December 2026

**Decision for the next HEPS researcher — retain the diagnostic tools and leave candidate selection unchanged.** No demonstrated predictive gain. Evidence classification **INSUFFICIENT_EVIDENCE**. Architecture status **experimental**. No authority requested. This contribution records existing work. It starts no new experiment, monitoring, forecast or production change.

## Read this first

The director's question was whether several geometric rules identifying one missing number could reduce the acquisition pool. A number chosen without information has a 5/50 = 10% chance of appearing. A 9% hit rate is therefore insufficient on its own. Multiple appearances of the same number and overlapping templates also reuse evidence.

The most recent test is in [convergence](convergence/README.md). The preceding two Main draws illuminate all matching cells in older rows. Columns are sorted ranks. One missing cell can complete a chevron, extend a diagonal, close a square, bridge two components, or complete a plus or X. The primary flag requires at least two different families at one cell. Each number counts once per date. Results were already known when these questions were developed. All replays exclude the target from its own features.

| Question | Archived finding | Consequence |
|---|---|---|
| Can we prune at two families? | 535 cell occurrences became 448 number-date flags with 43 hits, versus 44.8 expected at uniform. The pool retained four or more on 1/50 dates and all five on 0/50. | Discard the hard filter. It also excludes every recently lit number, including 41/250 winners. |
| Does agreement help at equal frequency? | 38/399 matched flags hit (9.52%) versus 41.06 weighted control hits at the same exposure (10.29%). Difference −0.77 percentage points. Four-date block resampling range −4.25 to +2.65 points. A twofold weight cost 5.52 nats. | No support for an agreement bonus. Controls were 86/840 before matching weights. The 399 cases share 50 dates. |
| Are the votes independent? | 58/62 cross or star cells also completed a chevron. Every X necessarily includes one through the hole. Only one of those 58 allowed separate supporting labels for this pair. | Count shared geometry once. Disjoint labels alone do not establish independence. |
| Can evidence accumulate anywhere? | 47/449 (10.47%) versus 41.18 weighted hits (9.17%). Difference +1.30 points, resampling range −3.11 to +5.10. The fixed twofold weight lost 3.46 nats. | Exploratory only. The union includes same-cell cases. No minimum distance, exclusively separate locations or independence was tested. |
| Does a fixed budget change the decision? | At 13 seats, ties averaged, 66.41/250 winners retained versus 65.03 matched and 65 uniform. | Too little separation to recommend deployment. Basket retention gives no board credit. |

See the [plan](convergence/plan.md), [cell witnesses](convergence/cells.csv), [candidate rows](convergence/candidates.csv), [score summary](convergence/summary.csv), [overlap](convergence/overlap.csv) and [retention](convergence/retention.csv). The same-cell success on 11 December (26) and miss on 1 December (34) are illustrative hindsight cases. No date is a fresh holdout.

## Other work in this contribution

| Source | Operator and stage | What to carry forward |
|---|---|---|
| [Pattern checks](patterns/HEPS-Main-Patterns.md) | Sorted transitions, pair matching and last-digit sum absolute delta (LDSAD), including board coverage bounds | HLR, VVD and terminal digits share a transition. A condition on outcomes can exclude strong four-match covering boards when imposed on boards. Keep the coverage proof separate from prediction. |
| [Cluster map](clumps/README.md) | Visual grouping and matched unlit companions | Historical clumping was compatible with chance. Only 54 informative splits on 33 dates against 58 required even at a strong effect. The companion test stopped at feasibility. |
| [Shape examples](shapeview/HEPS-Shape-Examples.png) and [counts](shapeview/HEPS-Shape-Counts.csv) | Descriptive shapes in the last ten maps | A chevron appeared on 6/10 individual maps and 10/10 pooled maps. These maps highlight revealed draws. They are not earlier forecasts. |
| [Shape research](shapes/README.md) | Migration, incomplete centres, recurring masks, bridges and paired missing numbers | Individual fixed boosts failed. The post-hoc event of all five winners having a connected partner inside the same winning set appeared twice, on 20 November and 15 December. Both dates were used in discovery. This is neither a single connected cluster requirement nor an exact-five board. |
| [Synergy](synergy/METHODS.md) | Normalized interactions between the pair graph and transition features | The principal interaction lost 0.086 nats against the same main effects. The oracle coverage calculations do not imply realized acquisition. |
| [Convergence](convergence/README.md) | One missing coordinate at Stage 2 | Keep the visualization and matched controls. Do not grant a vote, seat, weight, veto or promotion. |

## Scope and provenance

ChatGPT / HEPS Main research contribution, retrospective consolidation and statistical audit. The source studies were prepared before this handoff. Their descriptions of private or unpublished status refer to that earlier work. No separate experiment identifier was assigned. These reports share observations and are not independent replications.

The five Main numbers agree with the [pinned canonical ledger](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/a18598aefb6060eb7065eed89c73da14a47659d2/data/draw_history.jsonl) for rows 1–57, 2 June to 15 December 2026. The separately corroborated [18 December result](https://www.powerball.net/southafrica/results/2026-12-18) is working row 58. Local CSVs are fixed research inputs. No canonical results or freezes were changed. Most replays use eight warmup draws and 50 targets. The pattern study and descriptive maps use their stated shorter windows. The separate Main PowerBall observation in the shape archive never supplies Main features.

### Reuse

Read root AGENTS.md and governance before further research. Start with the archived tables. Each component includes its own inputs, source and reproduction instructions. Run from a scratch copy of the relevant subdirectory because reports can be regenerated in place. For the most recent study use Python with the pinned requirements, then run `python study.py`, `python verify.py`, `python build.py` and optionally `node ui-test.cjs`. The HTML explorers work offline after download. The UI checks exercise logic without visual rendering. In shapeview, run `python counts.py` with sibling shapes present. The illustration source uses Pillow and the original local Lato font paths. The rendered PNG is provided. Use `sha256sum -c SHA256SUMS` here to check the archived bytes on an LF-preserving checkout before running scripts.

**Paused research question.** Does a genuinely separated second location add information beyond the same-cell flag, frequency, recency, historical exposure and incumbent probability? The archived anywhere statistic cannot answer that question. Before any fresh study, specify separation and shared-support exclusions, feasibility, sample horizon, sign, stake, matched controls and a falsification gate. Freeze the method before new outcomes. Require full-field proper-score improvement before assessing matched-size acquisition and, only if warranted, up to 20 distinct paper boards. Preserve the original failures and report exact five and same-board PowerBall separately. No further work is scheduled by this archive.
