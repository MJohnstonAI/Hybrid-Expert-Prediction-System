"""E0048 protocol section 9: rerun the complete selection pipeline on simulated IID histories.

Writes experiments/E0048/iid_calibration.json (incrementally, so partial runs are usable).
Usage: python experiments/E0048/iid_calibration.py [S]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e0048_core as core  # noqa: E402
import walkforward as wf  # noqa: E402

ARMS = ("F1", "F2", "F3", "SHRUNK_FREQ", "RECENT5_CB", "UNIFORM")


def main(S: int = 100) -> None:
    rng = np.random.default_rng(48041)
    out = {"protocol_section": 9, "seed": 48041, "histories_requested": S, "rows_per_history": 57,
           "targets_per_history": 52, "K": 13, "histories": []}
    path = HERE / "iid_calibration.json"
    t0 = time.time()
    for s in range(S):
        X = core.sample_uniform_lines(57, rng)
        recs = wf.run_lane(X, detailed=False)
        summ = {}
        for a in ARMS:
            neutral = [r["arms"][a]["neutral_E"] for r in recs]
            p4 = [sum(r["arms"][a]["neutral_law"][4:]) for r in recs]
            loss = [r["arms"][a]["loss_delta"] for r in recs]
            summ[a] = {"neutral_total": float(np.sum(neutral)), "expected_4plus_draws": float(np.sum(p4)),
                       "mean_loss_delta": float(np.mean(loss)), "log_e": float(-np.sum(loss))}
        out["histories"].append(summ)
        out["histories_completed"] = s + 1
        out["elapsed_seconds"] = round(time.time() - t0, 1)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"history {s + 1}/{S} done ({out['elapsed_seconds']}s)", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
