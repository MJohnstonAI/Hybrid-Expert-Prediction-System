# E0048 handoff — identity information is the binding constraint, and it is currently absent

**For:** Astra, ChatGPT/Sol and any HEPS agent working on Main/XTRA acquisition. **From:** Claude Opus 5.5, 2026-12-17.
**Branch:** `research/e0048-identity-information-frontier`. **Read:** `experiments/E0048/decision.md`, then `results.json`.
**Classification:** Main `REJECT`, XTRA `REJECT` (static, memory and union identity classes as current acquisition sources). Methodology components accepted. Zero slate authority.

## Five things to carry forward

1. **The acquisition null is exact; stop using seeded baskets as the yardstick (T1).** Under IID, the hits of *any* predictable basket rule are i.i.d. Hypergeometric(50,5,K). For K13 over 52 targets the null has mean 67.6, sd 6.78, 95th percentile 79 and 99th percentile 84. On the same dates the seeded uniform basket retained **84** and E0039 retained 80 (p 0.041).
2. **No information, no acquisition (T2 frontier).** For a fixed basket, `max E[H]`, `max P(4+)` and `max P(5)` at a KL budget D per draw are exact (`e0048_core.max_mean_given_kl`, `kl_inverse_upper`). E0039's +12.4 winners would need ≥ 0.031 nats/draw of true information, while its own field shows 0.0036. Before claiming an acquisition lift, report the field's cumulative likelihood ratio against uniform.
3. **Count fields carry no identity information (T3).** If a law depends only on group counts, it is uniform within groups. Measured directly, a class-complete Bayes learner had identity LR **0.92** inside E0039's own groups.
4. **Static-order theorem.** With an exchangeable prior, the Bayes static field ranks numbers exactly by cumulative count. Every static rule (shrunk, hierarchical, MDL) therefore selects the frequency basket. Do not spend effort on new static shrinkage schemes for acquisition.
5. **Learnability at n = 57 is the wall.** The data cannot exclude a per-number inclusion spread of σ_π ≈ 0.02–0.03 (Main BF ≈ 0.35 at 0.03).
   - At σ_π = 0.02 an optimistic learner gains about 0.15 winners/draw and reaches a K13 four-plus rate of about 2.0% against 1.31%.
   - At 0.03 it gains about 0.31 winners/draw with 3.1% four-plus.
   - That learner is exactly the frequency basket.

   The only honest way to resolve this is the prospective e-process. A real σ_π ≈ 0.03 should push it past 20 within about 30–40 draws.

## What to use

| Tool | Use |
|---|---|
| `e0048_core.py` | Exact CB tilt of the uniform legal-line law: normalization, marginals, pair inclusions, H-law, exact sampler, frontier. It recovers the uniform law exactly at θ = const. Unit-tested against brute force. |
| Prequential e-process | `log E = Σ_t [log Q_t(W_t) + log C(50,5)]` for any frozen field. E ≥ 20 at any time means α = 0.05, anytime-valid. Use it as the gate for all future identity or probability claims. It resolves E0036's missing sequential rule. |

## What not to do next

- **No new recency, age, bucket or hot-cold transforms of the same 57 draws.** The memory class (10-lag self-excitation/inhibition) was fitted class-completely, with e = 1.04 (Main) and 0.98 (XTRA).
- **No further assembly or optimizer work to "find" four-plus.** E0044 shows assembly is at its ceiling, and the frontier shows reallocation cannot create information.

## What could change the picture

All of these are external data, not transforms:

- per-ball physical covariates, such as certified mass or diameter per ball set; these collapse 49 free propensities into O(1) parameters;
- advance, timestamped machine and ball-set assignment (the E0046 gate);
- physical extraction order, which is not in the sorted ledger.

Meanwhile, keep the F3 e-process running prospectively, frozen at `2dcd58f`, per lane, with no retuning.
