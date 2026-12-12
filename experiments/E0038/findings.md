# E0038 findings · association structure and chronological prediction

**XTRA translation is the clearest directional candidate for an independent replication.** It beat uniform in the first 28 and last 16 targets. Its advantage over undirected smoothing was compatible with reordered draws. On Main, no directional candidate showed that combination of persistence and incremental evidence. Both games retain the classification `INSUFFICIENT_EVIDENCE`.

## Probability fields

Numbers are mean exact-line log-loss differences in nats per draw. Negative favors the listed field. Uniform log loss is 14.566342 and marginal Brier is 0.090000. The three-draw activation and mass 100 apply unless indicated. Contraction here uses the externally compatible empty-source fallback. The equal-family dynamic arm retains the original E0038 boundary rule. All are retrospective, including the later validation window.

| Field | Main discovery | Main later | Main all | XTRA discovery | XTRA later | XTRA all |
|---|---:|---:|---:|---:|---:|---:|
| Static pair recurrence | −.01186 | +.05791 | +.01351 | +.03351 | +.04647 | +.03822 |
| Contraction | −.01133 | +.00970 | −.00368 | +.01361 | −.02138 | +.00088 |
| Expansion | +.03863 | +.01971 | +.03175 | −.01189 | −.00611 | −.00979 |
| Translation | +.01977 | +.00273 | +.01357 | −.00886 | −.05073 | −.02409 |
| Symmetric movement | +.01872 | −.01086 | +.00797 | +.02024 | +.00449 | +.01451 |
| Equal-family dynamic | +.01424 | −.00403 | +.00759 | +.00030 | −.01811 | −.00640 |
| Half static, half dynamic | −.00318 | +.01934 | +.00501 | +.01654 | +.00874 | +.01371 |
| Velocity | −.01186 | +.05791 | +.01351 | −.05218 | −.00352 | −.03448 |
| Acceleration | +.01670 | +.10789 | +.04986 | +.00495 | −.13090 | −.04445 |
| Gap-sign oscillation | +.00090 | +.03208 | +.01224 | +.00034 | +.00368 | +.00155 |
| Separation reversion | +.01313 | +.02817 | +.01860 | −.00526 | +.03839 | +.01062 |
| Age-scaled diffusion | +.00800 | −.02238 | −.00304 | −.00241 | −.03650 | −.01481 |
| Two-step diffusion | +.00548 | −.00775 | +.00067 | +.00939 | −.01491 | +.00055 |
| Lower endpoint only | +.00194 | +.05791 | +.02229 | +.00801 | −.00076 | +.00482 |
| Shared-coordinate graph walk | −.00776 | +.06392 | +.01831 | +.03351 | +.04647 | +.03822 |
| Static triplet | +.00318 | +.00991 | +.00563 | +.00213 | +.00745 | +.00407 |
| Rigid triplet translation | +.00318 | +.00991 | +.00563 | +.00213 | +.00745 | +.00407 |
| Triplet deformation | +.00318 | −.13881 | −.04845 | +.00213 | +.00745 | +.00407 |
| Positive frequency-adjusted pair excess | −.00983 | +.08601 | +.02502 | +.05444 | +.06776 | +.05929 |
| Unseen in last eight, unary | +.05924 | −.06742 | +.01318 | −.00934 | −.12021 | −.04966 |

The best Main field in the full search was triplet deformation. It departed from uniform on 15 draws. October 27 alone contributed −2.35974 nats. Removing that draw changes the other 43-target mean to **+.00530**. The corresponding XTRA field had no favorable target. XTRA velocity lost most of its discovery advantage later. Acceleration changed sign across windows and its full-window interval was [−.12651, +.02178]. These data give little leverage to identify a physical trajectory, acceleration or oscillation. The pairing rule links labelled coordinates by minimum L1 distance across observed five-sets. Several tracks can share a predecessor.

## What the controls explain

On XTRA, the translation advantage against uniform was −.02409 [−.06830, +.01279]. Against static recurrence it was −.06231 [−.12091, −.01361], but static itself lost to uniform. Undirected smoothing scored −.00961, the boundary-adjusted control −.00996 and translation on rewired frequency-matched graphs −.01259. Translation's incremental difference against those controls was respectively −.01448 [−.05342, +.01884], −.01413 [−.05683, +.02128] and −.01149 [−.03924, +.01215]. Brackets are descriptive paired 95% four-draw block bootstrap intervals.

The maximum-entropy unary field preserves every translated coordinate's inclusion probability. Its XTRA delta was +.00236, producing a joint-minus-unary difference of −.02644 [−.06348, +.00609]. Thus the point gain contains pair structure beyond these specific marginals. XTRA translation marginal Brier was about .09001. An unseen-last-eight unary control beat translation by .02557 nats on average. These comparisons leave chronology, sparse static association, ordinary smoothing and chance unresolved. Main translation lost to uniform (+.01357) while the matched-unary version did slightly better than uniform (−.00346).

Reordering entire draws retains the observed numbers, pair counts, triplets and within-draw dependencies. Training, latest occurrence and activation were recomputed for each of 999 shuffled paths. The original XTRA translation-minus-smoothing statistic had one-sided p=.132. All ten primary Holm-adjusted p-values were 1.000. The expanded twelve-test family includes the two reconciled contraction tests and reaches the same conclusion. No uniform-null likelihood test passed correction across the original 350 comparisons or the expanded 392. These likelihood bounds assume conditional uniform draws under the null and predetermined forecasting rules. They cannot account for unknown exploration before the assignment.

XTRA translation improved against uniform in 27 of 36 sensitivity cells, including 24 of 36 on later targets. Values across the full window ranged from −.05095 to +.13589. Main translation improved in 2 of 36. Counting nearby grid cells as replications would exaggerate the evidence. Main contraction improved in 18 of 36 with the frozen E0038 convention and reversed on the later window at the reference setting. Dropping its best draw leaves XTRA translation at −.01579 across 43 targets.

## Conditional evidence

For a particular legal destination pair, the IID inclusion probability is 10/1225 = .00816. Each recurrent source contributes the fraction of its distinct legal destinations realized in the target. Source observations overlap within draws. They are weighted equally in this descriptive diagnostic, while forecasts use recurrence mass.

| XTRA translation stratum | Source exposures | Mean fraction |
|---|---:|---:|
| Two earlier occurrences / three or more | 223 / 18 | .0134 / .0111 |
| Ages 1 / 2 / 3 | 81 / 81 / 79 | .0107 / .0113 / .0177 |
| Original gap ≤17 / >17 | 122 / 119 | .0163 / .0101 |
| Previous gap contracted / flat / expanded | 90 / 27 / 124 | .0152 / .0340 / .0073 |

All four specified XTRA translation contrasts have unadjusted draw-block intervals spanning zero. Main translation favored shorter source gaps (.0106 vs .0023), with an unadjusted long-minus-short interval [−.0163, −.0005]. This was one of 32 direction-by-factor contrasts across both lanes. It offers no independent basis for a new gate. Dependence on recurrence, age, separation or prior movement remains unresolved. All strata, including opposite-sign results, denominators and valid bootstrap counts, are in the lane files and robustness.json.

## Fixed-K acquisition and fixed-budget assembly

Each game contributes 44 target draws and 220 winning coordinates. Expected uniform K13 capture is 57.2 coordinates or 1.30 per target. Catastrophe means zero or one captured winner. The three containment columns count *exactly* three, four or five. Add the respective columns for threshold counts. Rescue/displacement counts unique added/lost winning coordinates within each target relative to the 13 incumbent seats. Repeated appearances on different dates are distinct opportunities.

| Game and basket | Retained / 220 | Mean | Catastrophes / 44 | Exactly 3 / 4 / 5 | Rescued / displaced |
|---|---:|---:|---:|---:|---:|
| Main incumbent | 51 | 1.16 | 32 | 3 / 0 / 1 | 0 / 0 |
| Main static | 59 | 1.34 | 27 | 6 / 0 / 0 | 33 / 25 |
| Main dynamic | 55 | 1.25 | 26 | 3 / 0 / 0 | 34 / 30 |
| Main Core12 + 1 | 55 | 1.25 | 32 | 4 / 1 / 1 | 8 / 4 |
| Main Core11 + 2 | 55 | 1.25 | 31 | 4 / 1 / 1 | 12 / 8 |
| XTRA incumbent | 41 | .93 | 35 | 0 / 0 / 0 | 0 / 0 |
| XTRA static | 62 | 1.41 | 25 | 3 / 0 / 0 | 36 / 15 |
| XTRA dynamic | 58 | 1.32 | 28 | 3 / 0 / 0 | 37 / 20 |
| XTRA Core12 + 1 | 42 | .95 | 35 | 0 / 0 / 0 | 3 / 2 |
| XTRA Core11 + 2 | 43 | .98 | 34 | 0 / 0 / 0 | 6 / 4 |

Each row below uses 132 Main or 88 XTRA lines. Percentiles are exact full-universe tie midranks averaged over targets, higher is better. Same-line 3+ is the count of draws with at least one such line. Every arm had zero same-line 4+ and 5/5. The equal-family dynamic law is identical before and after removing K13 compression. The control uses the same greedy overlap limit and a seeded pseudo-random tie priority on a flat field.

| Arm | Main loss | Main Brier | Main rank | Main 3+ | XTRA loss | XTRA Brier | XTRA rank | XTRA 3+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E0030-style | 14.56703 | .090002 | .500 | 1 | 14.56803 | .090006 | .422 | 0 |
| Static pair | 14.57985 | .090094 | .509 | 0 | 14.60457 | .089999 | .490 | 0 |
| Dynamic pair | 14.57394 | .089995 | .465 | 0 | 14.55995 | .089996 | .557 | 0 |
| Core12 + 1 | 14.56928 | .089997 | .454 | 1 | 14.56367 | .090000 | .551 | 0 |
| Core11 + 2 | 14.56928 | .089997 | .454 | 3 | 14.56367 | .090000 | .551 | 0 |
| Dynamic full field | 14.57394 | .089995 | .465 | 0 | 14.55995 | .089996 | .557 | 0 |
| Flat full field | 14.56634 | .090000 | .500 | 0 | 14.56634 | .090000 | .500 | 1 |

The incumbent and both Main hybrids contained the entire November 24 result. Within their **1,287** lines the winner's conditional midrank percentiles were .441, .074 and .104 respectively. None converted containment into a same-line four or five. The XTRA dynamic basket gained 17 coordinates over a weak incumbent but finished less than one coordinate above random-K13 expectation over 44 draws. Static XTRA captured 62 while its exact-line forecast worsened by .03822 nats. Neither rescue accounting nor rank substitutes for proper-score improvement.

At the stated overlap limit two lines cannot both hit four of the same five winners. Each line covers exactly 226 possible four-plus outcomes, so the per-draw uniform probability is 678/2,118,760 for Main and 452/2,118,760 for XTRA. Across 44 draws that is only .0141 and .0094 expected four-plus draws per arm. Zero observed at these budgets has very little power to distinguish the methods.
