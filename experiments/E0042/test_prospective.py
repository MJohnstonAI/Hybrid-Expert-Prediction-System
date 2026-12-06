import json
import math
from pathlib import Path
import tempfile
import unittest

import prospective as p


class FrozenMainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.freeze = json.loads(p.FREEZE.read_text(encoding="utf-8"))
        cls.rows = [row for _, row in p.load_jsonl(p.DEFAULT_LEDGER)][:54]

    def result(self, line):
        return dict(draw_id=55, draw_date=p.TARGET, main_numbers=line, data_quality_flags=[],
                    source_url="https://www.lottery.co.za/powerball/results/2026")

    def test_pending_hash_and_provenance(self):
        self.assertEqual(p.score(self.freeze, self.rows)["status"], "awaiting_verified_main_result")
        with self.assertRaises(ValueError):
            p.score(dict(self.freeze, forecast_sha256="altered"), self.rows)
        target = self.result([1, 2, 3, 4, 5])
        target["data_quality_flags"].append("user_reported_pending_external_verification")
        self.assertEqual(p.score(self.freeze, self.rows + [target])["status"], "awaiting_verified_main_result")

    def test_exact_retention_and_joint_line_probability(self):
        for arm, field in self.freeze["fields"].items():
            basket = field["basket"]
            outside = sorted(set(range(1, 51)).difference(basket))
            for h in (0, 3, 4, 5):
                with self.subTest(arm=arm, hits=h):
                    line = sorted(basket[:h] + outside[:5-h])
                    metrics = p.score(self.freeze, self.rows + [self.result(line)])["metrics"][arm]
                    self.assertEqual((metrics["actual_hits"], metrics["exactly_four"], metrics["four_plus"],
                                      metrics["all_five"]), (h, h == 4, h >= 4, h == 5))
                    self.assertAlmostEqual(metrics["actual_minus_expected"], h - field["expected_hits"])
                    probability = sum(c["share"] * math.prod(c["weights"][n-1] for n in line) / c["normalizer"]
                                      for c in field["components"])
                    self.assertAlmostEqual(metrics["full_line_probability"] / probability, 1)
                    self.assertAlmostEqual(metrics["line_log_loss"], -math.log(probability))

    def test_refuses_replacement(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "artifact.json"
            p.write_once(path, {"original": True})
            with self.assertRaises(FileExistsError):
                p.write_once(path, {"replacement": True})
            self.assertEqual(json.loads(path.read_text()), {"original": True})
