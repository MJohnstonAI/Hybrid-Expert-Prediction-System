# Reconstruction of the external DPDM figures

The only supplied source was the assignment's methodology and rounded table. No original implementation, draw-level forecasts, unrestricted benchmarks or timestamped preregistration accompanied it. The ten numbers are preserved verbatim as numeric literals in reproduce.py (BENCH). All scores below are independent local reconstructions.

| Recurrent-pair operator | Main, three draws | XTRA, three draws | Main, unrestricted | XTRA, unrestricted |
|---|---:|---:|---:|---:|
| Static | +0.01351 | +0.03822 | +0.04267 | +0.12583 |
| Contraction | −0.00368 | +0.00088 | −0.00122 | +0.01930 |
| Expansion | +0.03175 | −0.00979 | +0.02114 | +0.02135 |
| Translation | +0.01357 | −0.02409 | +0.07433 | −0.00671 |
| Symmetric movement | +0.00797 | +0.01451 | +0.01224 | −0.01421 |

Values are mean exact-line log-loss differences in nats per target against uniform. All ten three-draw entries match at five decimal places. All fields use source count minus one, a source-normalized legal neighbourhood and 100 units of uniform mass. A source at age one last appeared on the immediately preceding draw. The four directional operators are defined in hypothesis.md.

**Boundary reconciliation.** The initial reading discarded a source if all its transformations were illegal. That gave Main contraction −0.00426 and XTRA +0.01405. Keeping the mass on the original edge in this case reproduces both supplied figures. Allowing crossing endpoints and sorting them also matches Main, but produces −0.02087 on XTRA. Returning empty-source mass to uniform produces −0.00432 and +0.01382. Recovering ten rounded means identifies a compatible convention, not the original source code.

The frozen expanded championship retained its original discard-empty rule throughout. All supplementary boundary interpretations inspected are recorded in boundary_audit.csv, including crossing, multiplicity, reordering and requiring strict gap reduction after sorting. The supplementary audit also gives realization-by-realization log loss, Brier and exact tie-averaged K13 hits for both activation schedules. Source reconciliation has no evidentiary credit for predictive skill.
