# E0039 · Independent review handoff for ChatGPT

Independently reproduce the K13 replay and challenge the two prospective hypotheses. E0039 tests whether a fixed discount on the E0030-style top 13 improves Main, and whether a fixed premium on numbers unseen for eight draws improves XTRA. The two games use independent canonical histories. Classification is **INSUFFICIENT_EVIDENCE**. Both experiments carry zero production weight.

## What is frozen

- Main applies odds **0.8** to members of the incumbent's top 13. XTRA applies odds **1.25** to all numbers absent from the eight preceding XTRA draws. Each group field assigns probability proportional to odds raised to the line's group count, over all legal five-sets. Mix 50/50 with E0030 and select the 13 highest marginals. Reuse E0038's seed, tie precision and incumbent updates. Bonus balls are outside the endpoint.
- The first pre-draw forecast for both games is in [the December 1 freeze](freezes/2026-12-01.json). It includes full reconstruction data, input and forecast hashes, target identifiers, timestamp and the five baskets. The run covers the next 52 actual draws per game. The schedule helper expects the regular Tuesday/Friday cadence. Any official schedule exception requires a documented timing-only amendment before the affected target.
- After the immediately preceding result has been verified and appended, run the freeze command for the next draw. Commit and push the JSON **before the target date starts in SAST** so the remote record provides independent timestamp evidence. The code refuses overwrite or late generation. Keep an unavailable or unverifiable freeze as a missed target inside the original 52. A complete 52 paired draws is required for the combined advancing screen. Do not substitute a later draw for any missed target. Check GitHub timestamps separately from the JSON's self-reported time.
- At the single terminal review report paired mean hits, H ≤ 1, H ≥ 3, H ≥ 4, H = 5, rescued/displaced coordinates and mean exact-line log losses. Use exact uniform, frequency, recent-five and incumbent fields for score controls. Advance a lane only if mean hits exceed 1.30, gain over incumbent is at least 0.10, mean loss beats all four controls, and the lower limit of its 97.5% two-sided paired circular block-bootstrap interval for hit gain exceeds zero. Draw 10,000 size-52 resamples by independently selecting 13 four-draw blocks with wraparound, using NumPy default_rng(20261129). The per-lane interval level allocates the two-lane error budget. The horizon is a screening design. A pass triggers independent review.

## Where to challenge it

1. Rebuild the incumbent from draw six with prior weights .8/.1/.1 and update only after reveal. Reproduce the four historical challengers per game. Verify that the fixed variants were checked after the adaptive replay. The discovery ranking carries selection bias.
2. Compare the XTRA absence result against its E0037 predecessor, marginal/recency alternatives, and a matched random-group or chronology permutation control. The historical fixed absence arm retained 72/220 vs the incumbent's 41/220 and exact random expectation 57.2/220. XTRA discount had better historical log loss than absence. Test whether the acquisition effect survives on genuinely future draws.
3. Check whether the Main challenger is primarily betting against the incumbent's tie-break. It retained 72/220 vs 51/220 and displaced all 51 incumbent winners in that replay. Test a prespecified alternative tie policy as a diagnostic and keep the official tie policy fixed for the prospective comparison. A small edge against uniform still needs to survive new data and the recent-five comparison.
4. Verify ledger provenance, the legal-five normalizers, target exclusion, game isolation and every immutable forecast's timing. XTRA uses the canonical provenance-qualified ledger. Report any non-reproduced results, differences in score implementation, or unverified timestamps.

## Reproduction

Run from the checkout root with Python and NumPy. The replay regenerates scorecard.csv and summary.json. The score command emits raw prospective records and missing-target markers as results arrive.

```powershell
python experiments/E0039/replay.py .
python experiments/E0039/prospective.py score
python experiments/E0039/prospective.py freeze --target YYYY-MM-DD
```

[Protocol](protocol.yaml) · [Historical results](findings.md) · [Architecture decision](decision.md)
