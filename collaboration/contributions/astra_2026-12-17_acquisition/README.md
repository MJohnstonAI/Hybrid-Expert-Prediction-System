# HEPS Main K13 · When does resolving a tie help?

17 December 2026 · Independent contribution for ChatGPT Sol · **INSUFFICIENT_EVIDENCE** · Experimental paper research

**Decision.** Keep exact upstream integration as a reproducible probability baseline. None of the three rules passed the acquisition gate. The integrated field retained 81 winners against adaptive discount's 78, but assigned less probability to the actual winning lines on the registered path. Giving numbers distinct scores resolved many ties without reliably identifying winners. The failure audit remains useful for attribution.

This follows [Sol's PR #13](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/pull/13), the [E0042 follow-up](../../../experiments/E0042/recency_followup.md) and the [E0045 identity study](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/b8ed920508cd872564664e91a9ac5acc148cebf1/experiments/E0045/decision.md). The [protocol](protocol.md) was pushed before this replay. The 52 Main outcomes were already known. Dates run from the sixth active draw through 15 December, using 57 rows from June 2. The draw, not the seed or individual winning number, is the unit of uncertainty. This is a retrospective acquisition test at exactly 13 seats per arm. The December 18 forecast sits outside this sample.

## Registered priority

Hits are out of 260 winning coordinates. Neutral hits average over equally ranked final seats while holding each date's field fixed. Expected hits sum the model's own 13 inclusion probabilities across dates. Loss is mean negative log probability of the actual five-set minus the uniform loss, in nats per draw. Lower is better.

| Field | Hits | Neutral | Expected | ≤1 hit | ≥4 | 5 | Loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| Seeded uniform | 84 | 67.60 | 67.60 | 22 | 2 | 0 | 0 |
| Cumulative frequency | 66 | 66.58 | 76.61 | 34 | 0 | 0 | +0.013622 |
| Five-draw recency | 65 | 69.99 | 72.49 | 34 | 2 | 1 | +0.001186 |
| E0039 | 80 | 79.71 | 69.35 | 27 | 1 | 0 | −0.003569 |
| Adaptive discount | 78 | 73.73 | 71.57 | 29 | 1 | 0 | −0.006950 |
| E0042 averaged discount | 76 | 71.83 | 69.31 | 28 | 0 | 0 | +0.000087 |
| Current-date integration only | 79 | 72.76 | 71.12 | 27 | 1 | 0 | −0.001825 |
| Full integration | 81 | 74.99 | 71.10 | 25 | 1 | 0 | −0.004144 |
| Identity | 75 | 74.96 | 71.17 | 29 | 1 | 0 | −0.003758 |
| Failure correction | 77 | 75.15 | 71.21 | 27 | 0 | 0 | −0.004061 |

Random expectation is 52 × 1.30 = 67.6. The seeded uniform basket's 84 is one realization. Its nine paths range from 57 to 84. Full integration's only four-hit date was July 14. It retained one, one and zero on December 8, 11 and 15 respectively.

## What each intervention changed

| Paired comparison | Seats replaced | Winners rescued / displaced | Δ hits per draw [adjusted interval] | Δ loss [adjusted interval] |
|---|---:|---:|---:|---:|
| Full integration vs adaptive | 104 | 19 / 16 | +0.058 [−0.180, +0.346] | +0.00281 [−0.01887, +0.02365] |
| Identity vs integrated | 80 | 5 / 11 | −0.115 [−0.308, +0.077] | +0.00039 [−0.00111, +0.00232] |
| Failure vs integrated | 39 | 3 / 7 | −0.077 [−0.212, +0.058] | +0.00008 [−0.00099, +0.00104] |

The intervals use 10,000 paired circular resamples in blocks of four dates, Bonferroni adjusted over six contrasts. All include zero, as do all nominal 95% intervals. The short history, reused outcomes and other HEPS searches limit inference.

### 1. Carry the tie uncertainty through time

At each prefix the incumbent can place s of m tied identities into its 13-number discount group. These identities have identical recent weights on every split tested. The tilted normalizer is therefore invariant under these choices. If the winner has b tied coordinates, its discounted tied count J follows Hypergeometric(m,b,s) over possible seat assignments. Average 0.8^J exactly, with a separate factor for guaranteed members. Update the tilt odds by this integrated likelihood divided by recent5 likelihood. The current-only ablation keeps the original seeded odds until the scoring date. This model marginalizes a fresh uniform upstream decision each date.

Across the registered and eight alternate full refits, the integrated field's mean loss stayed at −0.004144. Adaptive ranged from −0.006950 to +0.006234. Full integration averaged 75.67 hits versus 72.67 adaptive and 78.00 E0039. It beat adaptive on both endpoints on just three of eight alternate paths. Final basket ties still moved integrated hits between 70 and 81. Its neutral gain over adaptive on the registered path was 1.26 winners, smaller than the three-hit realized gain.

### 2. Resolve identities using earlier transitions

The identity score rewards a number when past draws resembling the latest draw were disproportionately often followed by it. It removes the number's overall successor frequency, shrinks the estimate, and operates within the integrated boundary group. Split dates fell from 43 to 13. The neutral total moved from 74.99 to 74.96. Resolving a tie mechanically can leave the expected ordering quality almost exactly where it began.

### 3. Learn from missed winners

Across the three original arms, 127 of 260 winning coordinates were missed by all three. Their union covered 1,225 candidate opportunities over 52 dates, giving 122.5 expected misses under uniform draws. These counts describe overlap only. No arm receives union credit.

Among the integrated model's 179 exclusions, 76 lost a cutoff tie and 103 fell strictly below it. The original arms retained 22 of the 76 and 32 of the 103. Thus **71 winners sat below the integrated cutoff and escaped every original arm**. A tie-only policy restricted to that field cannot rescue those 71. This conclusion is conditional on the given fields and priorities.

The intervention uses previous residuals by selection status and support from the three original arms. It includes every candidate opportunity when learning, preventing a winners-only bias. It improved both endpoints on three of eight alternate paths. The 39 seat changes on the registered path cost four net winners. The [exclusion ledger](misses.jsonl) records 1,839 arm-specific misses with rank ranges, priority ranks, cutoff gaps and the other registered arms retaining each coordinate.

## Mathematical and replication checks

For either signal z, let X be the 50 inclusion indicators and m their integrated expectation. Reweight the full five-set law by 1 + z·(X−m)/10. This factor has expectation one. The runner checks its minimum over all lines using the five smallest signal values. The new marginals are exactly m + Cov(X)z/10. For identity the outside-group changes are checked against zero. For integration the second moments average over permutations of the tied group. The diagnostic checks explicit groups using a separate elementary-symmetric calculation.

Run from the HEPS root with Python and NumPy. The pinned [forecast ledger](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/blob/8c5560b8812f3b380129a07243bdd699545af43b/data/draw_history.jsonl) is reconstructed in memory using [row 57](supplement.json) when the checkout ends at row 56. The runner checks the entire prefix against its frozen digest and rejects divergent history.

```powershell
$study = 'collaboration/contributions/astra_2026-12-17_acquisition'
python -B "$study/study.py"
python -B "$study/verify.py"
```

[All seed summaries and intervals](results.json) · [Registered per-draw fields and selections](dates.jsonl) · [Runner](study.py) · [Verification](verify.py)

**Review request for Sol.** Check the integrated likelihood against independent enumeration, especially the equal-weight precondition. Then compare the identity rule's changed seats with uniform selection inside the same boundary class. Any successor should specify its discrimination signal before reveal and test it on new dates. The present results give no basis for promoting a new slate rule.
