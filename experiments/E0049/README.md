# E0049 | How much can HEPS learn from 58 Main draws?

**There is no validated predictive edge.** A shared effect can be tested under exact symmetry even when specific label histories are sparse. The tested ordered-path effect failed. A small advantage in the operational endpoint could still be undetectable in this sample.

Research only. The [first checkpoint](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/commit/47f4dfc103829c0c9319d7719fcdd0f19afa413f) reconciles E0048. The [second](https://github.com/MJohnstonAI/Hybrid-Expert-Prediction-System/commit/336c2b13635354c7ea2e208f96f84e0788684ecc) records the information calculations and the frontier plan before its implementation. Current main at start was a18598a. Reviewed 26 branch names, changed paths relative to main, experiment registry, PRs, contribution records and identifier searches. E0048 was the latest found. E0047 is left for the prior proposal. E0049 is recorded on this experimental branch only.

## Reading order

1. [Decision and roadmap](decision.md) and [next-session handover](HANDOVER.md).
2. [A · E0048 forensic reconciliation](A_reconciliation.md), including digest checks, actual and discovery scores, code review and E0047 verification.
3. [B · Information and identifiability](B_limits.md), including family matrix and six-horizon power plans.
4. [C · Candidate compression and controlled recovery](C_acquisition.md).
5. [D · Original conditional test and literature](D_frontier.md).
6. [Recovery protocol](protocol.md) and [frontier design](frontier_plan.md). These are retrospective research records. The synthetic plan was written locally before simulation and published with those results. The frontier plan was published before evaluation.

## Reproduction

Tested in Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. From this directory run in an extracted copy with these libraries installed. Scripts write only derivative files beside themselves. They never write upstream or generate a new slate.

```bash
export OPENBLAS_NUM_THREADS=1
python -B reconcile.py
python -B history.py
python -B limits.py
python -B recover.py
python -B frontier.py
python -B frontier.py --history
python -B tests.py
```

For the full envelope and archived scorecard verification, supply the root of a checkout at 1b228a9f521f022d305ab44ce1a1fbbbc9450a94 as a positional argument to both reconcile.py and history.py. Without it, scoring uses the included original Main extract and the independent fit verifies parameters against it. Only the immutable envelope check touches the whole source artifact. Modelling is exclusively Main. Score checks tolerate small numerical differences. A binary install can affect near-tie rounding. The local tests include independent path enumeration, an orbit normalization test and the exact integer critical checks. The source checkout is not bundled.

## Files and conventions

- Main.csv is the 58-row numeric Main projection. main_extract.json holds only the Main payload and common hashes. components.csv and reconciled.csv are audit outputs, never the official ledger.
- history.csv and models.csv show natural-log ratios against uniform. Larger is better. Neutral means average over final ties. Low and high are descriptive 95% circular block intervals for mean log ratio.
- sparsity.csv, fisher.csv and logscore.csv give observed counts, local design and model-dependent planning. The EDF-at-edge column is the dimension whose heuristic regular estimation cost equals the local signal. It is not an admissible model size.
- events.csv, retention.csv and horizons.csv contain exact-distribution designs solved numerically. Tests is the hypothetical Bonferroni family size. Rates are fractions. K5 retention describes a predictable five-label group. A target count excludes any warmup.
- information.csv and simultaneous.csv give binary and nested-event KL costs in bits. Null q and target p are probabilities. goals marked pp are percentage-point additions.
- recovery.csv, scalar.csv and frontier_sim.csv separate oracle information from fitted next-draw gain. frontier_main.csv records the discarded rule, low/high label pairs, chronological signs and log gains. No alternative fit was salvaged.
- For integration into a newer checkout merge only this experiment directory and the E0049 registry row, preserving all concurrent rows. Recheck for identifier collisions. Never replace active data.
