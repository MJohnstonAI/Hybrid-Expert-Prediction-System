# Verification record

Run date 19 December 2026 SAST. Main a18598a and E0048 1b228a9 were unchanged on final pre-publication refresh. Main data was kept separate from the 58-row working projection. No new boards, official scores or predictions were written.

- E0048 source tests in TestExactCB, TestExactNullsAndFrontier, TestFittingAndIntegrity and TestProspective passed, 15/15. The source data test spanning multiple games was excluded.
- Complete canonical envelope, three code hashes and Main 57-row prefix matched. The reimplementation compared all 1,040 discovery component scores and 156 formulation scores, then checked the row 58 fit without replacing the original stored artefact.
- A clean copy reproduced 16 derived CSVs and the Main JSON extract, and retained the original Main input with byte-identical checksums before and after the run on the tested platform. Numerical tolerances apply across library versions. The original E0048 simulation files were audited, not regenerated.
- Nine E0049 tests passed on the original and clean copies. Checks include coefficient normalization by enumeration, hypergeometric support counts, size and power inversion, exact sign reassembly, direct path multiplication, swap normalization under unequal orbit masses and E0047 power arithmetic.
- Historical path log scores against the adaptive base matched the independent history table to 1e-10. The first attempted historical invocation stopped on a missing CSV import before input parsing. Adding the import left the rules and synthetic results unchanged. The evidence is retrospective. No variant was selected for a higher score.

## Scope of the numerical evidence

A verified retrospective computation can still be biased by scientific choices after prior data exposure. No handover, plan, simulation or metadata timestamp converts these rows into untouched observations. The independently timestamped E0048 forecast is a distinct one-target prospective record. Never append the audit table as though it were the official combined scoring output.
