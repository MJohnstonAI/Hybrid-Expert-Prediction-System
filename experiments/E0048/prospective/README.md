# E0048 prospective e-process — operating rules (frozen 2026-12-17)

**Purpose:** a prospective, anytime-valid test of whether the static / 10-lag memory / union identity classes carry learnable information about Main and XTRA winning sets.

**Status:** experimental paper research with **zero slate authority**. It never alters K, candidate membership, lines, PowerBall choices or any frozen slate. It creates no `current_prediction.json` pointer.

## What is frozen

- **Algorithm.** Defined by `e0048_core.py` and `walkforward.py` (unchanged since `2dcd58f`) and `prospective.py`. Code hashes are recorded inside every freeze.
- **Parameters.** These are *not* frozen. Before each target, every component is refitted on all verified rows dated before the target (AGENTS §14 "fast" update). The 20-component grid, priors, BMA weights rule, 10-lag horizon and formulations F1/F2/F3 never change.
- **Primary statistic.** For each lane, the F3 product of `Q_F3(W_t) / U(W_t)` over prospective targets, starting at **e = 1 on 2026-12-18**. Discovery targets (2026-06-19 to 2026-12-15) are excluded. F1 and F2 are descriptive.
- **Gate.** `e ≥ 20` at any time (Ville's inequality: P(ever ≥ 20 | IID) ≤ 0.05). Main and XTRA are tested separately; each lane's α is 0.05.

## Per-draw procedure

1. **Before the draw.** Run `python -B experiments/E0048/prospective.py freeze YYYY-MM-DD`. This writes `cycles/YYYY-MM-DD/pre_draw/e0048_eprocess_freeze.json`. Commit and push it before the draw, because the GitHub push time is the timestamp evidence. A freeze is immutable; re-running produces the same hash or refuses.
2. **After the draw.** Append the verified Main and XTRA rows through the normal data procedure. Then run `python -B experiments/E0048/prospective.py score YYYY-MM-DD`. Scoring refuses in four cases:
   - the freeze hash fails;
   - the ledger prefix (dates and numbers) differs from the frozen prefix;
   - the target row is missing;
   - the target was already scored.

   Scoring appends to `prospective/eprocess_ledger.jsonl` and writes `cycles/YYYY-MM-DD/post_draw/e0048_eprocess_score.json`.
3. **Freeze the next target.** Do this only after step 2.

`python -B experiments/E0048/prospective.py status` prints the running e-values.

## Missed freezes

If a freeze is not pushed before its draw, that target is **skipped** and is never scored retrospectively. The next freeze uses all verified rows. Skipping is valid because the decision to skip does not depend on the outcome.

## Interpretation

| Outcome | Meaning |
|---|---|
| F3 crosses 20 in a lane | Eligible for `PROVISIONAL_SIGNAL` review in that lane. It still requires independent reproduction of the scoring and a successor decision. It grants no automatic authority. |
| e stays near or below 1 | The static/memory identity classes remain closed as acquisition sources. If a static bias of σ_π ≈ 0.03 existed, e would be expected to grow by about 0.09–0.12 nats per draw (learnability addendum). |
| Descriptive K13 baskets in each freeze | Record-keeping only. Their hits are not part of the test. |
