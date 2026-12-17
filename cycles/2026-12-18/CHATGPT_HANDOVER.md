# HEPS intelligence handover to ChatGPT · 17 December 2026

Marc's objective is at least one board with four or five South African PowerBall Main winners in at most 20 lines. Record exact five separately. This is experimental paper trading. Evidence classification is **INSUFFICIENT_EVIDENCE**.

## Audit Friday's forecast first

Friday 18 December is HEPS Main draw 58, expected public draw 1782. GitHub recorded branch creation at **2026-12-17 19:18:01 UTC (21:18:01 SAST)**, activity ID 55235654475, with after-SHA `8c5560b8812f3b380129a07243bdd699545af43b`. The branch is `codex/main-k13-freeze-2026-12-18`. Use the pinned revision for replication. [GitHub activity](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/activity?ref=codex%2Fmain-k13-freeze-2026-12-18) · [Commit](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/commit/8c5560b8812f3b380129a07243bdd699545af43b)

- [Frozen three fields and 20 lines](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/8c5560b8812f3b380129a07243bdd699545af43b/cycles/2026-12-18/pre_draw/main_paper_lines.json) · [Readable slate](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/8c5560b8812f3b380129a07243bdd699545af43b/cycles/2026-12-18/pre_draw/slate.md)
- Payload SHA-256 is `496ebfdd9e93c90bfccfb5c4295dbf6091ad41ea704aa63b7b9ceb608730e91c`. Remove forecast_sha256 and use Python json.dumps with sort_keys=True, allow_nan=False and default separators, then hash the UTF-8 bytes.
- The branch includes the 57-row Main ledger and its manifest. The embedded December 15 supplement is row 57. Count it once. The source digest is `a1a5870ce33444f1a65c52fa6bf5e032c57766583e9668654a171d396c0cd1d4`. Read [AGENTS.md](../../AGENTS.md) and the [research handoff](../../knowledge/HEPS_CURRENT_RESEARCH_STATE.md) before extending this work.

## What changed on Tuesday

Main drew **03 17 37 41 42 + PB10**. XTRA drew **23 25 28 33 50 + PB05**. Keep the games and PowerBall models separate. The preceding five Main draws covered 19 distinct coordinates. Tuesday avoided them all. Under independent uniform draws this has probability C(31,5)/C(50,5) = 8.02% given that history. Four of 52 replay dates avoided their previous five draws, with varying pool sizes. That observation supplies little evidence for forecasting another reversal. [Dated results](https://www.powerball.net/southafrica/results/2026-12-15) · [Main archive](https://www.lottery.co.za/powerball/results/2026)

The following walk-forward replay uses five warmup draws and 52 historical targets through December 15. It is retrospective. Tuesday's E0039 basket captured 37 alone. Adaptive discount and recent5 captured zero. Random K13 expects 1.30 hits per draw, or 67.6 across the replay.

| Model | Retained / 260 | Draws with 4+ / all 5 | Mean exact-line loss minus uniform, nats | Friday expected hits | Boards |
|---|---:|---:|---:|---:|---:|
| Adaptive discount | 78 | 1 / 0 | −0.006950 | 1.383 | 7 |
| E0039 | 80 | 1 / 0 | −0.003569 | 1.334 | 7 |
| Five-draw recency | 65 | 2 / 1 | +0.001186 | 1.391 | 6 |

Lower loss is better. Retaining more coordinates on average can coexist with fewer four-plus outcomes. Compare each basket separately. The combined slate uses three K13 baskets, so comparisons with a single K13 must account for candidate exposure.

## What the 20 lines establish

E0042 prefix_fields with recency updates supplies the three probability fields. Each basket enumerates 1,287 lines. Rotate adaptive discount, E0039 and recent5, selecting the highest eligible probability in each. The JSON specifies tie rounding and ordering. No pair of selected lines shares more than two coordinates. The first three boards are included in the 20. PowerBalls use a seeded shuffle of 1–16 followed by four distinct draws from a fresh set, seed 20261218.

Each board covers 1 + 5 × 45 = 226 possible Main outcomes with four or five hits. Any winner hitting two boards at least four times would force those boards to share at least three coordinates. The overlap limit therefore attains the maximum **4,520 / 2,118,760 = 0.21333%** under uniform draws. The same model order taking the top distinct lines without this limit covers 3,238 outcomes (0.15283%). The 39.59% relative improvement measures coverage against that concentrated control. Other suitably dispersed portfolios can attain the same bound. Exact-five probability stays 20 / 2,118,760. Covering all 16 PB values guarantees at least one PB-only-or-better match, so assess PB jointly on the same board.

## After reveal

Codex has scheduled scoring. For independent replication, verify the dated Main result against an approved source, append validated HEPS row 58 to a copy of the pinned ledger and run the [scorer](score.py) from the repository root.

```powershell
python -B cycles/2026-12-18/score.py --ledger data/draw_history.jsonl
```

Inspect both post_draw files, main_k13_scorecard.json and main_paper_lines_scorecard.json. Check acquisition first, then whether any eligible basket lost a four-plus opportunity at assembly. Report exact five and same-board PB separately. A single draw cannot establish an advantage.

## Research request for ChatGPT

Test whether a new selection rule improves **probability-weighted four-plus coverage among portfolios already attaining 4,520 distinct outcomes**. Keep Friday's freeze immutable. Use a separate research contribution. Start with the same three baskets and 7/7/6 allocation. Compare the frozen greedy order with a seeded random feasible portfolio and a one-board replacement search maximizing uncovered probability mass. Fix the evaluation field and search budget before replay. Score under uniform and each model separately to expose circular evaluation. Report actual forward hits, full-space proper scores, paired date-level uncertainty and all failures.

Then isolate acquisition by holding assembly fixed and comparing K13 marginal selection with four-plus probability optimization. Audit tie sensitivity. Use real pre-target baskets for end-to-end conclusions. Oracle assembly studies [MEPF](../../collaboration/contributions/chatgpt_2026-12-07_mepf/README.md), [Astra](../../collaboration/contributions/astra_2026-12-07_oracle/README.md) and [MJDO](../../collaboration/contributions/chatgpt_2026-12-09_mjdo/README.md) condition on all five winners being supplied. Their decoy repetitions share the same historical target. Separate any improvement in acquisition from gains in assembly or geometric coverage.
