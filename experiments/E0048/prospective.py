"""E0048 prospective e-process: freeze before a draw, score after the verified reveal.

    python -B experiments/E0048/prospective.py freeze 2026-12-18   # before the draw; commit + push
    python -B experiments/E0048/prospective.py score  2026-12-18   # after the verified row is appended
    python -B experiments/E0048/prospective.py status

Rules (experiments/E0048/prospective/README.md):
- The algorithm is frozen; parameters update only by refitting on verified rows before the target.
- The e-process starts at e = 1 on the first prospective target. Discovery targets are never included.
- Main and XTRA are separate e-processes. F3 is primary; F1/F2 are descriptive ablations.
- Gate: e >= 20 at any time (anytime-valid alpha = 0.05). No slate, K, line or PowerBall authority.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import date
from math import log
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import e0048_core as core  # noqa: E402
import walkforward as wf  # noqa: E402

LANES = {"main": "draw_history.jsonl", "xtra": "powerball_xtra_history.jsonl"}
FORMULATIONS = ("F1", "F2", "F3")
PRIMARY = "F3"
THRESHOLD = 20.0
LEDGER = HERE / "prospective" / "eprocess_ledger.jsonl"
FREEZE_NAME = "e0048_eprocess_freeze.json"
SCORE_NAME = "e0048_eprocess_score.json"
CODE_FILES = ("e0048_core.py", "walkforward.py", "prospective.py")


# ---------------------------------------------------------------------------- hashing helpers
def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def code_hashes() -> dict:
    return {f: sha((HERE / f).read_bytes().decode("utf-8").replace("\r\n", "\n")) for f in CODE_FILES}


def prefix_digest(rows) -> str:
    """Digest of (date, sorted numbers) only, so provenance-flag updates cannot invalidate a freeze."""
    return sha(canonical([[r["draw_date"], sorted(r["main_numbers"])] for r in rows]))


def load_rows(lane: str, data_dir: Path = ROOT / "data"):
    path = data_dir / LANES[lane]
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def indicator(rows) -> np.ndarray:
    X = np.zeros((len(rows), core.N))
    for t, r in enumerate(rows):
        X[t, np.array(r["main_numbers"]) - 1] = 1.0
    return X


# ---------------------------------------------------------------------------- predictive
def predictive_for_next(X: np.ndarray):
    """Frozen-algorithm predictive for the row after X: component thetas (C,50) and BMA weights.

    Identical to the walk-forward predictive at target t = len(X) (tested in test_e0048.py).
    """
    T = X.shape[0]
    _, logq = wf.component_predictives(X)  # prequential log-probs of rows 2..T for the BMA weights
    F = core.lag_features(np.vstack([X, np.zeros((1, core.N))]), wf.LAGS)  # F[T] uses rows < T only
    theta = np.zeros((len(wf.COMPONENTS), core.N))
    for c, (kind, ts, tb) in enumerate(wf.COMPONENTS):
        if kind == "U":
            continue
        use_s, use_b = ts is not None, tb is not None
        p = core.fit_map(X, F[:T] if use_b else None, ts, tb)
        theta[c] = core.predict_theta(p, F[T] if use_b else None, use_s, use_b)
    weights = {f: wf.mixture_weights(logq, wf.PRIORS[f], T) for f in FORMULATIONS}
    return theta, weights


def mixture_logprob(theta, w, x) -> float:
    keep = w > 0
    lp = core.line_logprob(theta[keep], x[None, :])
    m = lp.max()
    return float(m + np.log(np.sum(w[keep] * np.exp(lp - m))))


# ---------------------------------------------------------------------------- freeze
def build_freeze(target_date: str, rows_by_lane: dict) -> dict:
    date.fromisoformat(target_date)
    lanes = {}
    for lane, rows in rows_by_lane.items():
        dates = [r["draw_date"] for r in rows]
        if any(d >= target_date for d in dates):
            raise ValueError(f"{lane}: ledger already contains rows on/after {target_date}; cannot freeze")
        if any(d < "2026-06-02" for d in dates):
            raise ValueError(f"{lane}: pre-June 2026 row present")
        X = indicator(rows)
        theta, weights = predictive_for_next(X)
        row = len(rows) + 1
        lane_out = {"rows_used": len(rows), "last_row_date": dates[-1], "prefix_digest": prefix_digest(rows),
                    "components": [list(c) for c in wf.COMPONENTS], "theta": theta.tolist(),
                    "weights": {f: w.tolist() for f, w in weights.items()}, "descriptive_K13": {}}
        for f in FORMULATIONS:
            arm = wf.Arm(weights[f], theta)
            sure, block, seats = core.select_with_ties(arm.pi, wf.K_PRIMARY)
            basket = core.realized_basket(sure, block, seats, np.random.default_rng(48000 + row))
            law = arm.law_of(wf._mask(basket))
            lane_out["descriptive_K13"][f] = {
                "basket": [int(i) + 1 for i in basket], "tie_block_size": int(len(block)), "tie_seats": int(seats),
                "marginals": [round(float(v), 8) for v in arm.pi],
                "implied_E_H": float(np.dot(np.arange(6), law)), "implied_P4plus": float(law[4:].sum()),
                "family_weights": {k: float(sum(weights[f][c] for c, comp in enumerate(wf.COMPONENTS) if comp[0] == k))
                                   for k in ("U", "S", "M", "SM")}}
        lanes[lane] = lane_out
    content = {"experiment": "E0048", "artifact": "prospective e-process freeze", "target_date": target_date,
               "primary_formulation": PRIMARY, "threshold_e": THRESHOLD, "code_sha256": code_hashes(),
               "authority": "none: no K, membership, line, PowerBall or slate authority; paper research only",
               "note": "Score by exact mixture line probability of the verified winning set; see prospective.py.",
               "lanes": lanes}
    content["content_sha256"] = sha(canonical(content))
    return content


def freeze(target_date: str) -> Path:
    out_dir = ROOT / "cycles" / target_date / "pre_draw"
    path = out_dir / FREEZE_NAME
    content = build_freeze(target_date, {lane: load_rows(lane) for lane in LANES})
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        if old["content_sha256"] != content["content_sha256"]:
            raise SystemExit(f"{path} exists with different content; pre-draw artifacts are immutable")
        print(f"{path} already frozen with identical content")
        return path
    out_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=1) + "\n", encoding="utf-8")
    print(f"frozen {path}\ncontent_sha256 {content['content_sha256']}")
    for lane, L in content["lanes"].items():
        d = L["descriptive_K13"][PRIMARY]
        print(f"  {lane}: rows {L['rows_used']} to {L['last_row_date']}; F3 family weights "
              f"{ {k: round(v, 3) for k, v in d['family_weights'].items()} }; descriptive K13 {d['basket']}")
    return path


# ---------------------------------------------------------------------------- score
def verify_freeze(content: dict) -> None:
    body = {k: v for k, v in content.items() if k != "content_sha256"}
    if sha(canonical(body)) != content["content_sha256"]:
        raise ValueError("freeze content hash mismatch: artifact was altered after freezing")


def score_entries(content: dict, rows_by_lane: dict, ledger_entries: list) -> list:
    verify_freeze(content)
    target = content["target_date"]
    new = []
    for lane, L in content["lanes"].items():
        rows = rows_by_lane[lane]
        idx = [i for i, r in enumerate(rows) if r["draw_date"] == target]
        if len(idx) != 1:
            raise ValueError(f"{lane}: verified row for {target} not found exactly once in ledger")
        i = idx[0]
        if i != L["rows_used"] or prefix_digest(rows[:i]) != L["prefix_digest"]:
            raise ValueError(f"{lane}: ledger prefix differs from the frozen prefix; refusing to score")
        if any(e["lane"] == lane and e["target_date"] == target for e in ledger_entries):
            raise ValueError(f"{lane}: {target} already scored")
        x = indicator([rows[i]])[0]
        theta = np.array(L["theta"])
        for f in FORMULATIONS:
            lr = mixture_logprob(theta, np.array(L["weights"][f]), x) + core.LOG_N_LINES
            prev = [e for e in ledger_entries + new if e["lane"] == lane and e["formulation"] == f]
            cum = (prev[-1]["cumulative_log_e"] if prev else 0.0) + lr
            run_max = max([e["cumulative_log_e"] for e in prev] + [cum])
            basket = L["descriptive_K13"][f]["basket"]
            new.append({"target_date": target, "lane": lane, "formulation": f, "primary": f == PRIMARY,
                        "winners": sorted(rows[i]["main_numbers"]), "log_ratio_vs_uniform": lr,
                        "cumulative_log_e": cum, "e_value": float(np.exp(cum)),
                        "running_max_e": float(np.exp(run_max)), "n_prospective_targets": len(prev) + 1,
                        "gate_crossed": bool(run_max >= log(THRESHOLD)),
                        "descriptive_K13_hits": int(len(set(basket) & set(rows[i]["main_numbers"]))),
                        "freeze_content_sha256": content["content_sha256"]})
    return new


def read_ledger() -> list:
    if not LEDGER.exists():
        return []
    return [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]


def score(target_date: str) -> None:
    fpath = ROOT / "cycles" / target_date / "pre_draw" / FREEZE_NAME
    content = json.loads(fpath.read_text(encoding="utf-8"))
    new = score_entries(content, {lane: load_rows(lane) for lane in LANES}, read_ledger())
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8", newline="\n") as fh:
        for e in new:
            fh.write(json.dumps(e) + "\n")
    post = ROOT / "cycles" / target_date / "post_draw"
    post.mkdir(parents=True, exist_ok=True)
    (post / SCORE_NAME).write_text(json.dumps({"target_date": target_date, "entries": new}, indent=1) + "\n",
                                   encoding="utf-8")
    for e in new:
        print(f"{e['lane']:5s} {e['formulation']} log LR {e['log_ratio_vs_uniform']:+.4f}  e {e['e_value']:.4f}"
              f"  running max {e['running_max_e']:.4f}  K13 hits {e['descriptive_K13_hits']}"
              f"{'  GATE CROSSED' if e['gate_crossed'] else ''}")


def status() -> None:
    entries = read_ledger()
    if not entries:
        print("no prospective targets scored yet")
        return
    for lane in LANES:
        for f in FORMULATIONS:
            es = [e for e in entries if e["lane"] == lane and e["formulation"] == f]
            if es:
                e = es[-1]
                print(f"{lane:5s} {f} targets {e['n_prospective_targets']:3d}  e {e['e_value']:.4f}  "
                      f"running max {e['running_max_e']:.4f}  gate {'CROSSED' if e['gate_crossed'] else 'not crossed'}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("freeze", "score", "status"):
        raise SystemExit(__doc__)
    if sys.argv[1] == "status":
        status()
    else:
        {"freeze": freeze, "score": score}[sys.argv[1]](sys.argv[2])
