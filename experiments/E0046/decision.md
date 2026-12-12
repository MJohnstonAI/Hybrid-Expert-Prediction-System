# E0046-A · Pre-draw equipment availability

12 December 2026 · base 63241b9 · Q010 · INSUFFICIENT_EVIDENCE · archived.
Gate failed for both games. No physical fitting, simulations, slate changes
or later phases. This is an availability finding, not evidence of fairness
or of equipment bias.

Require a verifiable operator or regulator record available before forecast
freeze identifying the game, target draw, mechanical method, specific
machine and uniquely identifiable ball set together. A publication timestamp
must precede the cutoff. A later result page cannot establish prior knowledge.

| Canonical ledger | Rows | Mechanical | RNG | Unknown method | Named physical machine labels | Ball-set fields | Eligible pairs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main | 56 | 15 | 2 | 39 | 17 | 0 | 0 |
| XTRA | 56 | 0 | 0 | 56 | 10 | 0 | 0 |

Active post-2026-06-02 HEPS era through 11 December. Counts are separate.
Names exclude unknown and rng. Label counts do not verify method or timing.
Neither ledger has a ball-set identifier. The E0024 supplement lists
nonofficial historical metadata and supplies no pre-draw ball-set record.
Apply the [XTRA provenance protocol](../../knowledge/XTRA_MACHINE_PROVENANCE_PROTOCOL_2026-08-30.md)
and retain unknowns. Never infer assignments from dates or outcomes.

Targeted public searches for Sizekhaya PowerBall/XTRA machine and ball-set
allocations and official draw rules found no qualifying advance register.
The [operator archive rules](https://content.nationallottery.co.za/images/docs/PowerBall_Game_Rules%26Regulations_10Oct25.pdf)
concern the earlier PLUS product. The [XTRA overview](https://www.zalotto.co.za/powerball-xtra)
is secondary. Neither establishes a verified draw-specific advance pair.
This bounded search cannot exclude internal records or unindexed notices.
No operator contact or private records were used.

Reopen only upon obtaining timestamped advance assignments with durable
equipment identifiers and source provenance. Log substitutions separately.
A machine name alone cannot track the same physical ball across draws.
Availability would still require an independent identifiability assessment.

Reproduce the ledger check from the repository root with Python.

    import collections, json, pathlib
    for name in ("draw_history", "powerball_xtra_history"):
        path = pathlib.Path("data", name + ".jsonl")
        rows = [json.loads(s) for s in path.read_text(encoding="utf8").splitlines()]
        rows = [r for r in rows if "2026-06-02" <= r["draw_date"] <= "2026-12-11"]
        print(name, len(rows))
        for key in ("draw_method", "machine_name"):
            print(collections.Counter(r.get(key) for r in rows))
        print({k for r in rows for k in r if "set" in k.lower()})
