"""Tests for scripts/blind_backtest.py (no-peeking harness).  python -m unittest tests.test_blind_backtest -v"""
from __future__ import annotations

import sys
import tempfile
import textwrap
import unittest
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import blind_backtest as bb  # noqa: E402


def strategy_file(src: str) -> Path:
    d = Path(tempfile.mkdtemp())
    p = d / "s.py"
    p.write_text(textwrap.dedent(src), encoding="utf-8")
    return p


class TestGuard(unittest.TestCase):
    def test_rejects_disk_and_dynamic_access(self):
        bad = [
            "def predict(h, K):\n    open('data/draw_history.jsonl')\n",
            "import os\ndef predict(h, K):\n    return {}\n",
            "import numpy as np\ndef predict(h, K):\n    np.loadtxt('x')\n",
            "def predict(h, K):\n    return ().__class__\n",
            "from pathlib import Path\ndef predict(h, K):\n    return {}\n",
            "def predict(h, K):\n    eval('1')\n",
            "def other(h, K):\n    return {}\n",
        ]
        for src in bad:
            with self.assertRaises(SystemExit, msg=src):
                bb.static_guard(strategy_file(src))

    def test_accepts_reference_strategies(self):
        for p in sorted((ROOT / "scripts" / "blind_strategies").glob("*.py")):
            bb.static_guard(p)


class TestNoPeeking(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(5)
        self.draws = [tuple(sorted(int(v) + 1 for v in rng.choice(50, 5, replace=False))) for _ in range(30)]
        self.dates = [f"2026-07-{i + 1:02d}" for i in range(30)]

    def test_strategy_only_sees_strictly_earlier_draws(self):
        probe = strategy_file("""
            def predict(history, K):
                last = list(history[-1])
                rest = [v for v in range(1, 51) if v not in last]
                return {"basket": last + rest[:K - 5], "theta": None}
            """)
        res = bb.run(probe, self.draws, self.dates, 13, 6, label_blind=False)
        for rec in res["targets"]:
            t = rec["row"] - 1
            self.assertTrue(set(self.draws[t - 1]) <= set(rec["basket"]))  # previous draw is visible
        self.assertEqual(res["DISCOVERY"]["targets"], 25)
        self.assertEqual(res["BLIND"]["targets"], 0)

    def test_nondeterminism_is_caught(self):
        noisy = strategy_file("""
            import random
            def predict(history, K):
                return {"basket": random.sample(range(1, 51), K), "theta": None}
            """)
        with self.assertRaises(RuntimeError):
            bb.run(noisy, self.draws, self.dates, 13, 6, label_blind=False)

    def test_illegal_basket_rejected(self):
        dup = strategy_file("""
            def predict(history, K):
                return {"basket": [1] * K, "theta": None}
            """)
        with self.assertRaises(ValueError):
            bb.run(dup, self.draws, self.dates, 13, 6, label_blind=False)


class TestLabelsAndExactNull(unittest.TestCase):
    def test_blind_label_requires_commit_before_cutoff(self):
        t = datetime(2026, 12, 18, 16, 59, tzinfo=timezone.utc)
        self.assertTrue(bb.is_blind("2026-12-18", t))
        self.assertFalse(bb.is_blind("2026-12-18", datetime(2026, 12, 18, 17, 1, tzinfo=timezone.utc)))
        self.assertFalse(bb.is_blind("2026-12-15", t))
        self.assertFalse(bb.is_blind("2026-12-22", None))

    def test_exact_null_and_uniform_logprob(self):
        pmf = bb.null_total(13, 52)
        self.assertAlmostEqual(pmf.sum(), 1.0, places=12)
        self.assertAlmostEqual(float(np.dot(np.arange(len(pmf)), pmf)), 67.6, places=8)
        self.assertAlmostEqual(bb.line_logprob([0.3] * 50, (1, 2, 3, 4, 5)), -bb.LOG_LINES, places=10)

    def test_power_check_detects_planted_bias(self):
        draws, dates = bb.synthetic_lane(0.04, 400, 7)
        res = bb.run(ROOT / "scripts" / "blind_strategies" / "frequency.py", draws, dates, 13, 6, label_blind=False)
        s = res["DISCOVERY"]
        self.assertLess(s["exact_p_hits_ge"], 0.01)
        self.assertGreater(s["e_value"], 20)


if __name__ == "__main__":
    unittest.main()
