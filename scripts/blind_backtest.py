#!/usr/bin/env python3
"""HEPS blind backtest harness: test a strategy with no peeking, by the algorithm or by its designer.

    python -B scripts/blind_backtest.py scripts/blind_strategies/frequency.py [more strategies ...]
           [--lane main|xtra] [--k 13] [--first-row 6] [--out results.json]
    python -B scripts/blind_backtest.py STRATEGY --synthetic-sigma 0.02 --synthetic-draws 300

Two kinds of peeking are blocked:

1. Algorithm peeking (enforced).
   - Each strategy runs in an isolated subprocess (`python -I`, empty working directory) that
     receives only the draws strictly before each target. Outcomes are never sent to it.
   - A static AST guard rejects file, network and dynamic-code access and allows only an
     import whitelist, so the strategy cannot read the ledger from disk.
   - Every prediction is re-requested and must be identical (determinism).
2. Designer peeking (labelled).
   - A target counts as BLIND only if the strategy file was committed, unchanged, before
     17:00 UTC on the draw date (about two hours before the evening draw). All other targets
     are DISCOVERY: the designer could have seen them.
   - Only BLIND targets are evidence of lift. Commit timestamps are set by the committer;
     the GitHub push record is the audit trail.

Strategy contract (one .py file, standard library math/itertools/collections/functools/
statistics/heapq/bisect/random and numpy only):

    NAME = "short name"
    def predict(history, K):
        # history: tuple of sorted 5-tuples (main numbers, oldest first), draws before the target only
        return {"basket": [K distinct ints 1..50],          # required: the frozen candidate basket
                "theta": [50 floats] or None}               # optional: tilt of the uniform 5/50 law,
                                                            #   P(W) proportional to exp(sum theta_i over W)

Scoring per segment (DISCOVERY / BLIND):
- hits against the exact null: total hits ~ sum of i.i.d. Hypergeometric(50,5,K) under fair draws,
  whatever the strategy;
- the H = 0..5 distribution, H <= 1, 3+, 4+ and 5;
- when theta is given, mean exact-line log-loss versus uniform and the e-value
  prod Q(W)/U(W) (anytime-valid: P(e >= 20 ever | fair draws) <= 0.05).
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from math import comb, log
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LANES = {"main": ROOT / "data" / "draw_history.jsonl", "xtra": ROOT / "data" / "powerball_xtra_history.jsonl"}
N, PICK = 50, 5
LOG_LINES = log(comb(N, PICK))
BLIND_CUTOFF_UTC_HOUR = 17

ALLOWED_IMPORTS = {"math", "itertools", "collections", "functools", "statistics", "heapq", "bisect", "random", "numpy"}
FORBIDDEN_NAMES = {"open", "eval", "exec", "compile", "__import__", "globals", "locals", "vars", "getattr",
                   "setattr", "delattr", "input", "breakpoint", "memoryview", "__builtins__"}
FORBIDDEN_ATTRS = {"load", "loadtxt", "genfromtxt", "fromfile", "memmap", "save", "savez", "savetxt", "tofile",
                   "DataSource", "lib", "ctypeslib", "f2py", "testing", "distutils"}

WORKER = r"""
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location("strategy", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
for line in sys.stdin:
    req = json.loads(line)
    hist = tuple(tuple(r) for r in req["history"])
    out = mod.predict(hist, req["K"])
    theta = out.get("theta")
    print(json.dumps({"basket": [int(v) for v in out["basket"]],
                      "theta": None if theta is None else [float(v) for v in theta]}), flush=True)
"""


# ---------------------------------------------------------------------------- guards
def static_guard(path: Path) -> None:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            problems += [a.name for a in node.names if a.name.split(".")[0] not in ALLOWED_IMPORTS]
        elif isinstance(node, ast.ImportFrom):
            if node.level or (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                problems.append(f"from {node.module} import")
        elif isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            problems.append(node.id)
        elif isinstance(node, ast.Attribute) and (node.attr in FORBIDDEN_ATTRS or node.attr.startswith("__")):
            problems.append(f".{node.attr}")
    funcs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
    if "predict" not in funcs:
        problems.append("no top-level predict(history, K)")
    if problems:
        raise SystemExit(f"{path}: rejected by the no-peeking guard: {sorted(set(problems))}")


def commit_status(path: Path):
    """(commit time UTC, clean) for the strategy file; (None, False) if uncommitted or modified."""
    rel = path.resolve().relative_to(ROOT).as_posix()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=ROOT, capture_output=True,
                           text=True).stdout.strip()
    stamp = subprocess.run(["git", "log", "-1", "--format=%cI", "--", rel], cwd=ROOT, capture_output=True,
                           text=True).stdout.strip()
    if not stamp or dirty:
        return None, False
    return datetime.fromisoformat(stamp).astimezone(timezone.utc), True


def is_blind(draw_date: str, committed) -> bool:
    if committed is None:
        return False
    cutoff = datetime.fromisoformat(draw_date).replace(hour=BLIND_CUTOFF_UTC_HOUR, tzinfo=timezone.utc)
    return committed < cutoff


# ---------------------------------------------------------------------------- isolated execution
class IsolatedStrategy:
    def __init__(self, path: Path):
        self.path = path.resolve()
        static_guard(self.path)
        self.tmp = tempfile.TemporaryDirectory()
        self.proc = subprocess.Popen([sys.executable, "-I", "-B", "-c", WORKER, str(self.path)], cwd=self.tmp.name,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                     env={"PYTHONHASHSEED": "0", "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")})

    def predict(self, history, K):
        self.proc.stdin.write(json.dumps({"history": [list(r) for r in history], "K": K}) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError(f"{self.path.name}: strategy process died")
        return json.loads(line)

    def close(self):
        self.proc.stdin.close()
        self.proc.stdout.close()
        self.proc.wait(timeout=30)
        self.tmp.cleanup()


# ---------------------------------------------------------------------------- exact scoring
def esp5(w):
    E = np.zeros(PICK + 1)
    E[0] = 1.0
    for v in w:
        E[1:] = E[1:] + v * E[:-1]
    return E[PICK]


def line_logprob(theta, winners):
    th = np.asarray(theta, dtype=float)
    th = th - th.mean()
    return float(sum(th[i - 1] for i in winners) - log(esp5(np.exp(th))))


def null_total(K, n):
    base = np.array([comb(K, h) * comb(N - K, PICK - h) / comb(N, PICK) for h in range(PICK + 1)])
    out = np.array([1.0])
    for _ in range(n):
        out = np.convolve(out, base)
    return out


def validate_prediction(pred, K):
    b = pred["basket"]
    if len(b) != K or len(set(b)) != K or not all(1 <= v <= N for v in b):
        raise ValueError(f"illegal basket {b}")
    th = pred["theta"]
    if th is not None and (len(th) != N or not np.all(np.isfinite(th))):
        raise ValueError("theta must be 50 finite floats")


def summarise(recs, K):
    if not recs:
        return {"targets": 0}
    hits = np.array([r["hits"] for r in recs])
    n = len(recs)
    pmf = null_total(K, n)
    hd = np.bincount(hits, minlength=PICK + 1)
    out = {"targets": n, "hits": int(hits.sum()), "expected_if_fair": K / 10 * n,
           "exact_p_hits_ge": float(pmf[int(hits.sum()):].sum()),
           "H_distribution": hd.tolist(), "le1": int(hd[:2].sum()), "three_plus": int(hd[3:].sum()),
           "four_plus": int(hd[4:].sum()), "five": int(hd[5]),
           "four_plus_expected_if_fair": n * sum(comb(K, h) * comb(N - K, PICK - h) for h in (4, 5)) / comb(N, PICK)}
    lr = [r["log_ratio"] for r in recs if r["log_ratio"] is not None]
    if len(lr) == n:
        out.update({"mean_logloss_delta": float(-np.mean(lr)), "e_value": float(np.exp(np.sum(lr))),
                    "running_max_e": float(np.exp(np.max(np.cumsum(lr))))})
    return out


# ---------------------------------------------------------------------------- runner
def run(strategy_path: Path, draws, dates, K, first_row, check_determinism=True, label_blind=True):
    committed, clean = commit_status(strategy_path) if label_blind else (None, False)
    strat = IsolatedStrategy(strategy_path)
    recs = []
    try:
        for t in range(first_row - 1, len(draws)):
            history = tuple(draws[:t])  # strictly before the target; the outcome is never sent
            pred = strat.predict(history, K)
            validate_prediction(pred, K)
            if check_determinism and strat.predict(history, K) != pred:
                raise RuntimeError(f"{strategy_path.name}: non-deterministic prediction at row {t + 1}")
            win = draws[t]  # revealed only here, after the prediction is frozen
            lr = None if pred["theta"] is None else line_logprob(pred["theta"], win) + LOG_LINES
            recs.append({"row": t + 1, "date": dates[t], "basket": sorted(pred["basket"]), "winners": list(win),
                         "hits": len(set(pred["basket"]) & set(win)), "log_ratio": lr,
                         "segment": "BLIND" if is_blind(dates[t], committed) else "DISCOVERY"})
    finally:
        strat.close()
    src = strategy_path.read_bytes().replace(b"\r\n", b"\n")
    return {"strategy": strategy_path.name, "sha256": hashlib.sha256(src).hexdigest(),
            "committed_utc": committed.isoformat() if committed else None, "clean": clean,
            "DISCOVERY": summarise([r for r in recs if r["segment"] == "DISCOVERY"], K),
            "BLIND": summarise([r for r in recs if r["segment"] == "BLIND"], K), "targets": recs}


def load_lane(lane):
    rows = [json.loads(l) for l in LANES[lane].read_text(encoding="utf-8").splitlines() if l.strip()]
    assert all(r["draw_date"] >= "2026-06-02" for r in rows), "pre-June rows are excluded from active testing"
    return [tuple(sorted(r["main_numbers"])) for r in rows], [r["draw_date"] for r in rows]


def synthetic_lane(sigma, n, seed):
    """A fake lane with a KNOWN static bias of size sigma (inclusion-probability sd): a power check."""
    rng = np.random.default_rng(seed)
    w = np.exp(rng.normal(0, sigma / 0.0918367, N))
    lam_lo, lam_hi = 1e-8, 1e8
    for _ in range(200):
        lam = (lam_lo * lam_hi) ** 0.5
        if np.sum(lam * w / (1 + lam * w)) < PICK:
            lam_lo = lam
        else:
            lam_hi = lam
    p = lam * w / (1 + lam * w)
    draws = []
    while len(draws) < n:
        B = rng.random((64, N)) < p
        draws += [tuple(int(i) + 1 for i in np.flatnonzero(b)) for b in B if b.sum() == PICK]
    return draws[:n], [f"synthetic-{i:04d}" for i in range(n)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("strategies", nargs="+", type=Path)
    ap.add_argument("--lane", choices=list(LANES), default="main")
    ap.add_argument("--k", type=int, default=13)
    ap.add_argument("--first-row", type=int, default=6)
    ap.add_argument("--synthetic-sigma", type=float, default=None)
    ap.add_argument("--synthetic-draws", type=int, default=300)
    ap.add_argument("--seed", type=int, default=20261218)
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()
    if a.synthetic_sigma is not None:
        draws, dates = synthetic_lane(a.synthetic_sigma, a.synthetic_draws, a.seed)
        label = f"SYNTHETIC sigma={a.synthetic_sigma} draws={a.synthetic_draws} (power check, not evidence)"
    else:
        draws, dates = load_lane(a.lane)
        label = f"{a.lane.upper()} {dates[0]}..{dates[-1]}"
    results = [run(p, draws, dates, a.k, a.first_row, label_blind=a.synthetic_sigma is None) for p in a.strategies]
    print(f"{label}  K={a.k}  targets from row {a.first_row}")
    for r in results:
        for seg in ("DISCOVERY", "BLIND"):
            s = r[seg]
            if not s["targets"]:
                print(f"  {r['strategy']:22s} {seg:9s} no targets")
                continue
            extra = f"  logloss {s['mean_logloss_delta']:+.5f}  e {s['e_value']:.3f}" if "e_value" in s else ""
            print(f"  {r['strategy']:22s} {seg:9s} n={s['targets']:3d}  hits {s['hits']:4d} vs {s['expected_if_fair']:6.1f}"
                  f"  p={s['exact_p_hits_ge']:.3f}  <=1 {s['le1']:3d}  4+ {s['four_plus']} (fair {s['four_plus_expected_if_fair']:.2f})"
                  f"  5 {s['five']}{extra}")
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps({"label": label, "K": a.k, "results": results}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
