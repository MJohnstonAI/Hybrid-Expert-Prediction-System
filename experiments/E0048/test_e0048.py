"""E0048 mathematical and data-integrity tests.  Run: python experiments/E0048/test_e0048.py -v"""
from __future__ import annotations

import itertools
import json
import sys
import unittest
from math import comb, log
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e0048_core as core  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def brute_lines(n, k=5):
    return np.array(list(itertools.combinations(range(n), k)))


def brute_law(theta):
    lines = brute_lines(theta.size)
    lw = theta[lines].sum(axis=1)
    p = np.exp(lw - lw.max())
    return lines, p / p.sum()


class TestExactCB(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(1)
        self.theta = self.rng.normal(0, 0.7, 12)

    def test_esp_matches_bruteforce(self):
        w = np.exp(self.theta)
        E = core.esp(w)
        for k in range(6):
            bf = sum(np.prod(w[list(c)]) for c in itertools.combinations(range(12), k))
            self.assertAlmostEqual(E[k] / bf, 1.0, places=12)

    def test_marginals_pairs_line_prob_bruteforce(self):
        lines, p = brute_law(self.theta)
        pi, P2, _, _ = core.cb_pairs(self.theta)
        X = np.zeros((len(lines), 12))
        np.put_along_axis(X, lines, 1.0, axis=1)
        np.testing.assert_allclose(pi, p @ X, rtol=1e-11)
        np.testing.assert_allclose(P2, (X * p[:, None]).T @ X, rtol=1e-10, atol=1e-14)
        np.testing.assert_allclose(core.line_logprob(self.theta[None, :], X[:7]), np.log(p[:7]), rtol=1e-11)
        self.assertAlmostEqual(pi.sum(), 5.0, places=12)

    def test_h_law_bruteforce(self):
        lines, p = brute_law(self.theta)
        mask = np.zeros(12)
        mask[[0, 3, 4, 7, 9, 11]] = 1
        H = mask[lines].sum(axis=1).astype(int)
        bf = np.bincount(H, weights=p, minlength=6)
        np.testing.assert_allclose(core.h_law(self.theta, mask), bf, rtol=1e-11, atol=1e-15)

    def test_null_recovery_50(self):
        for const in (0.0, 3.7):
            pi, le5, th = core.cb_marginals(np.full(50, const))
            np.testing.assert_allclose(pi, 0.1, rtol=1e-13)
            x = np.zeros(50)
            x[[1, 9, 20, 33, 49]] = 1
            self.assertAlmostEqual(float(core.line_logprob(np.full(50, const), x)), -core.LOG_N_LINES, places=10)
        self.assertEqual(core.N_LINES, 2118760)

    def test_composition_has_no_identity_information_T3(self):
        theta = np.where(np.arange(50) < 13, 0.4, -0.2)  # law depends on W only via R=|W cap G|
        G = (np.arange(50) < 13).astype(float)
        R_law = core.count_law(theta, G)
        rng = np.random.default_rng(3)
        for _ in range(20):
            x = np.zeros(50)
            x[rng.choice(50, 5, replace=False)] = 1
            r = int(x[:13].sum())
            ident = float(core.line_logprob(theta, x)) - log(R_law[r]) + log(comb(13, r) * comb(37, 5 - r))
            self.assertAlmostEqual(ident, 0.0, places=10)


class TestExactNullsAndFrontier(unittest.TestCase):
    def test_hypergeometric_constants(self):
        h = core.hyper_pmf(13)
        self.assertAlmostEqual(float(np.dot(np.arange(6), h)), 1.3, places=12)
        self.assertAlmostEqual(h[4:].sum(), 0.013094, places=6)
        self.assertAlmostEqual(h[5], 0.000607, places=6)
        self.assertAlmostEqual(h[:2].sum(), 0.610962, places=6)
        tot = core.total_hits_null(13, 52)
        self.assertAlmostEqual(float(np.dot(np.arange(len(tot)), tot)), 67.6, places=8)
        self.assertAlmostEqual(tot.sum(), 1.0, places=12)

    def test_T1_distribution_free_under_iid(self):
        rng = np.random.default_rng(11)
        X = core.sample_uniform_lines(20001, rng)
        # an adaptive strategy: top-13 by count in the previous 5 draws (ties random)
        hits = []
        for t in range(5, 20001):
            c = X[t - 5 : t].sum(axis=0) + rng.random(50) * 1e-3
            B = np.argsort(-c)[:13]
            hits.append(X[t, B].sum())
        hits = np.array(hits)
        self.assertAlmostEqual(hits.mean(), 1.3, delta=0.03)
        self.assertAlmostEqual(hits.var(), 5 * 0.26 * 0.74 * 45 / 49, delta=0.04)

    def test_frontier_is_optimal(self):
        h0 = core.hyper_pmf(13)
        rng = np.random.default_rng(5)
        for D in (0.001, 0.01, 0.05):
            best, lam = core.max_mean_given_kl(h0, D)
            self.assertAlmostEqual(core._kl(core.tilt(h0, lam), h0), D, places=7)
            for _ in range(3000):  # no random law within the budget exceeds the frontier
                q = h0 * np.exp(rng.normal(0, 0.5, 6))
                q /= q.sum()
                if core._kl(q, h0) <= D:
                    self.assertLessEqual(float(np.dot(np.arange(6), q)), best + 1e-9)
            self.assertAlmostEqual(core.min_kl_for_mean(h0, best), D, places=6)
            q4 = core.kl_inverse_upper(h0[4:].sum(), D)
            self.assertAlmostEqual(core.binary_kl(q4, h0[4:].sum()), D, places=8)


class TestFittingAndIntegrity(unittest.TestCase):
    def test_map_gradient_zero_and_shrinkage(self):
        rng = np.random.default_rng(7)
        X = core.sample_uniform_lines(40, rng)
        F = core.lag_features(X, 10)
        p = core.fit_map(X, F, 0.2, 0.1)
        th = p[:50][None, :] + F @ p[50:]
        pi, _, _ = core.cb_marginals(th)
        g = np.concatenate([(X - pi).sum(0), np.einsum("uil,ui->l", F, X - pi)])
        g -= np.concatenate([p[:50] / 0.04, p[50:] / 0.01])
        self.assertLess(np.abs(g).max(), 1e-6)
        tiny = core.fit_map(X, F, 1e-4, 1e-4)
        self.assertLess(np.abs(tiny).max(), 1e-5)
        s_only = core.fit_map(X, None, 0.2, None)
        th2 = np.tile(s_only, (40, 1))
        pi2, _, _ = core.cb_marginals(th2)
        self.assertLess(np.abs((X - pi2).sum(0) - s_only / 0.04).max(), 1e-6)

    def test_static_map_ordering_equals_count_ordering(self):
        """Theorem: under an exchangeable Gaussian prior the static MAP ranks coordinates exactly by
        cumulative count, so the Bayes static K-basket is the cumulative-frequency basket."""
        rng = np.random.default_rng(21)
        for tau in (0.05, 0.2, 0.4):
            X = core.sample_cb(rng.normal(0, 0.3, 50), 57, rng)
            c = X.sum(axis=0)
            s = core.fit_map(X, None, tau, None)
            for i in range(50):
                for j in range(50):
                    if c[i] > c[j]:
                        self.assertGreater(s[i], s[j])
                    elif c[i] == c[j]:
                        self.assertAlmostEqual(s[i], s[j], places=8)

    def test_lag_features_use_only_past(self):
        rng = np.random.default_rng(9)
        X = core.sample_uniform_lines(30, rng)
        F = core.lag_features(X, 10)
        X2 = X.copy()
        X2[20:] = core.sample_uniform_lines(10, rng)
        F2 = core.lag_features(X2, 10)
        np.testing.assert_array_equal(F[:21], F2[:21])  # F[20] uses draws <= 19 only

    def test_sampler_matches_law(self):
        rng = np.random.default_rng(13)
        theta = rng.normal(0, 0.5, 50)
        S = core.sample_cb(theta, 40000, rng)
        self.assertTrue(np.all(S.sum(axis=1) == 5))
        pi, _, _ = core.cb_marginals(theta)
        self.assertLess(np.abs(S.mean(axis=0) - pi).max(), 0.012)

    def test_tie_law(self):
        sure = np.array([0, 1, 2])
        block = np.array([3, 4, 5, 6])
        x = np.zeros(50)
        x[[0, 3, 4, 40, 41]] = 1
        law = core.neutral_hit_law(sure, block, 2, x)
        self.assertAlmostEqual(float(np.dot(np.arange(6), law)), 1 + 2 * 2 / 4, places=12)


class TestProspective(unittest.TestCase):
    def test_freeze_path_reproduces_walkforward_row57(self):
        import prospective as pr
        rows = pr.load_rows("main")[:57]
        X = pr.indicator(rows)
        theta, weights = pr.predictive_for_next(X[:56])
        lr = pr.mixture_logprob(theta, weights["F3"], X[56]) + core.LOG_N_LINES
        card = [json.loads(l) for l in (Path(__file__).resolve().parent / "main_scorecard.jsonl")
                .read_text(encoding="utf-8").splitlines() if l.strip()]
        rec = [r for r in card if r["row"] == 57][0]
        self.assertAlmostEqual(lr, -rec["arms"]["F3"]["loss_delta"], places=8)

    def test_freeze_score_roundtrip_and_guards(self):
        import prospective as pr
        rng = np.random.default_rng(31)
        X = core.sample_uniform_lines(21, rng)
        dates = [f"2026-07-{d:02d}" for d in range(1, 22)]
        rows = [{"draw_date": d, "main_numbers": [int(i) + 1 for i in np.flatnonzero(x)]} for d, x in zip(dates, X)]
        content = pr.build_freeze("2026-07-21", {"main": rows[:20]})
        with self.assertRaises(ValueError):
            pr.build_freeze("2026-07-20", {"main": rows[:20]})  # ledger already holds the target date
        entries = pr.score_entries(content, {"main": rows}, [])
        self.assertEqual([e["formulation"] for e in entries], ["F1", "F2", "F3"])
        theta, w = pr.predictive_for_next(X[:20])
        self.assertAlmostEqual(entries[2]["log_ratio_vs_uniform"],
                               pr.mixture_logprob(theta, w["F3"], X[20]) + core.LOG_N_LINES, places=10)
        self.assertAlmostEqual(entries[2]["cumulative_log_e"], entries[2]["log_ratio_vs_uniform"], places=12)
        with self.assertRaises(ValueError):
            pr.score_entries(content, {"main": rows}, entries)  # double scoring
        bad = [dict(r) for r in rows]
        bad[3] = {"draw_date": bad[3]["draw_date"], "main_numbers": [1, 2, 3, 4, 5]}
        with self.assertRaises(ValueError):
            pr.score_entries(content, {"main": bad}, [])  # prefix altered after freeze
        tampered = json.loads(json.dumps(content))
        tampered["lanes"]["main"]["weights"]["F3"][0] = 0.99
        with self.assertRaises(ValueError):
            pr.score_entries(tampered, {"main": rows}, [])  # artifact altered after freeze


class TestCanonicalData(unittest.TestCase):
    def test_ledgers_active_era_and_legal(self):
        for name in ("draw_history.jsonl", "powerball_xtra_history.jsonl"):
            rows = [json.loads(l) for l in (ROOT / "data" / name).read_text(encoding="utf-8").splitlines() if l.strip()]
            dates = [r["draw_date"] for r in rows]
            self.assertEqual(dates, sorted(dates))
            self.assertGreaterEqual(dates[0], "2026-06-02")
            for r in rows:
                m = r["main_numbers"]
                self.assertEqual(len(set(m)), 5)
                self.assertTrue(all(1 <= v <= 50 for v in m))


if __name__ == "__main__":
    unittest.main()
