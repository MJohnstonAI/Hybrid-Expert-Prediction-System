# E0039 results

44 scored targets per game, 220 winning coordinates. Exact random K13 expects 57.2 retained coordinates, 26.88 catastrophes and 4.53 draws with three or more. E0030-style baskets match the archived E0038 baskets on every target.

| Game and arm | Retained | H ≤ 1 | H ≥ 3 | H ≥ 4 | H = 5 | Rescued / displaced | Loss vs uniform |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main E0030 | 51 | 32 | 4 | 1 | 1 | 0 / 0 | +.000685 |
| Main adaptive incumbent group | 71 | 21 | 8 | 1 | 0 | 55 / 35 | −.000155 |
| Main fixed incumbent group | 72 | 20 | 7 | 1 | 0 | 72 / 51 | −.011607 |
| Main adaptive absence | 57 | 28 | 5 | 1 | 0 | 32 / 26 | +.002928 |
| Main fixed absence | 61 | 24 | 6 | 1 | 0 | 61 / 51 | −.008523 |
| XTRA E0030 | 41 | 35 | 0 | 0 | 0 | 0 / 0 | +.001687 |
| XTRA adaptive incumbent group | 60 | 24 | 2 | 0 | 0 | 56 / 37 | −.016302 |
| XTRA fixed incumbent group | 64 | 22 | 3 | 0 | 0 | 64 / 41 | −.033153 |
| XTRA adaptive absence | 65 | 24 | 7 | 1 | 0 | 57 / 33 | −.010252 |
| XTRA fixed absence | 72 | 21 | 8 | 1 | 0 | 71 / 40 | −.028567 |

The fixed challengers improved over the recent-five baseline by .009775 and .068727 nats for Main discount and XTRA absence respectively. On the last 16 targets the fixed challengers captured 23 Main and 31 XTRA coordinates versus 19 and 12 for the incumbent. Paired 95% block intervals for the full-window gain in mean hits were approximately [−.11, +1.07] for Main discount and [+.32, +1.11] for XTRA absence. These intervals are unadjusted. Read the exact values and all comparisons in summary.json. XTRA fixed incumbent-group discount had the best replay log loss, while the absence arm retained more winners and had the pre-existing E0037 rationale. The Main fixed discount displaced 51 of 51 incumbent winners. It is a high-turnover challenger and warrants a direct check for anti-incumbent overfit.
