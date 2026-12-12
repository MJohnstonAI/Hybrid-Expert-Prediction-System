# HEPS Per-Draw Cycles

Every target draw should have a self-contained cycle directory:

```text
cycles/YYYY-MM-DD/
  cycle_manifest.json
  pre_draw/
    architecture_snapshot.json
    dataset_snapshot.json
    expert_outputs/
    slot_funnel.json
    combination_ranking.json
    prediction_slate.json
  post_draw/
    actual_result.json
    scorecard.json
    expert_attribution.json
    counterfactual_ranks.json
    physics_of_failure.md
    improvement_proposals.md
```

Not every experiment needs every large artifact committed; very large generated universes may be represented by hashes, summaries, compressed artifacts, or reproducible generation parameters. The exact frozen final slate and the information needed to reproduce its generation must be retained.

## Pre-draw freeze

Before the draw result is known, freeze:

- target date;
- dataset cutoff and manifest/hash;
- architecture ID/version;
- expert registry/weights version;
- experiment/challenger IDs used;
- slot forecasts and candidate baskets where applicable;
- ranking parameters;
- final paper-trading slate;
- generation timestamp.

Once frozen, do not regenerate these artifacts using the known outcome.

For each model-backed K13, call `freeze_k13(basket, marginal_inclusion)` from
`scripts/k13_scoring.py` before writing the forecast. Supply the 13 coordinates
actually selected and the model's 50 pre-draw anywhere-inclusion probabilities
in number order (1 through 50). Their sum over the selected 13 gives the expected
number of winners retained. Freeze the same game's `recent5` comparator alongside
it using its own basket, marginals and the same data cutoff. HEPS's recency model
weights a number by one plus its count in the previous five draws divided by ten,
then normalizes the product of weights over legal five-number lines.

For a paper-trading prediction slate, store these records under `k13_fields`,
keyed by model name, including `recent5`. The usual `scripts/score_prediction.py`
command reports `k13_metrics` after reveal. Each row compares actual hits with the
model expectation, the exact random expectation of 1.30, and actual hits in the
frozen recency basket. Expected-hit differences are also reported. E0039 uses
the same fields in its own hashed forecast and reports them via its score command.

## Post-draw analysis

After the actual result is appended and validated:

1. score the exact frozen slate;
2. trace actual winning coordinates through each stage;
3. record exact winning-line rank where the line existed;
4. identify the first stage at which any winning coordinate/line was lost;
5. compute expert attribution/counterfactuals where feasible;
6. write Physics of Failure;
7. open new questions or experiments rather than directly retuning architecture from one miss.

## Learning speeds

- Fast deterministic state updates may occur after every draw.
- Medium parameter updates require a frozen learning rule.
- Slow architecture changes require promotion review.

## Legacy outputs

Existing `outputs/predictions/` and `outputs/post_game/` files remain valid historical artifacts. New cycles should reference them if they are the authoritative frozen artifacts for a target.
