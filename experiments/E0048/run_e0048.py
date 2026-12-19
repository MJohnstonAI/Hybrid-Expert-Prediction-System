"""E0048 orchestrator: theory, exchangeability battery, learnability, walk-forward, decision inputs.

Run from the HEPS root:  python -B experiments/E0048/run_e0048.py
Writes: results.json, main_scorecard.jsonl, xtra_scorecard.jsonl, imported_benchmarks_main.json
(iid_calibration.json is produced separately by iid_calibration.py and summarised here if present).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from math import comb, log
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import e0048_core as core  # noqa: E402
import walkforward as wf  # noqa: E402

N_TARGETS = 52
SRC_COMMIT = "2dd22c8"
SRC_PATH = "collaboration/contributions/astra_2026-12-17_acquisition/dates.jsonl"
IMPORTED_ARMS = ("e0039", "adaptive", "recent5", "frequency", "uniform", "e0042")
PORTFOLIO_4PLUS_STATES = 4520  # E0044 twenty-line ceiling


# ---------------------------------------------------------------------------- data
def load_lane(name):
    rows = [json.loads(l) for l in (ROOT / "data" / name).read_text(encoding="utf-8").splitlines() if l.strip()]
    X = np.zeros((len(rows), core.N))
    for t, r in enumerate(rows):
        X[t, np.array(r["main_numbers"]) - 1] = 1.0
    assert np.all(X.sum(axis=1) == 5)
    return X, [r["draw_date"] for r in rows], hashlib.sha256((ROOT / "data" / name).read_bytes()).hexdigest()


def imported_benchmarks(dates, X):
    cache = HERE / "imported_benchmarks_main.json"
    try:
        blob = subprocess.run(["git", "show", f"{SRC_COMMIT}:{SRC_PATH}"], cwd=ROOT, capture_output=True,
                              check=True).stdout
        recs = [json.loads(l) for l in blob.decode("utf-8").splitlines() if l.strip()]
        data = {"source_commit": SRC_COMMIT, "source_path": SRC_PATH,
                "source_sha256": hashlib.sha256(blob).hexdigest(),
                "note": "Imported per-draw benchmark arms (Astra 2026-12-17). Not re-implemented by E0048.",
                "targets": [{"date": r["date"], "winners": r["winners"],
                             "arms": {a: {k: r["scores"][a][k] for k in ("basket", "hits", "neutral", "expected", "loss")}
                                      for a in IMPORTED_ARMS}} for r in recs]}
        cache.write_text(json.dumps(data, indent=1), encoding="utf-8")
    except (subprocess.CalledProcessError, FileNotFoundError):
        data = json.loads(cache.read_text(encoding="utf-8"))
    tg = data["targets"]
    assert len(tg) == N_TARGETS
    for i, r in enumerate(tg):
        t = wf.FIRST_TARGET_ROW - 1 + i
        assert r["date"] == dates[t], (r["date"], dates[t])
        assert sorted(r["winners"]) == [int(v) + 1 for v in np.flatnonzero(X[t])]
    return data


# ---------------------------------------------------------------------------- stats helpers
def block_boot(d, B=10000, block=4, seed=48017):
    d = np.asarray(d, dtype=float)
    n = len(d)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, (B, nb))
    idx = ((starts[:, :, None] + np.arange(block)) % n).reshape(B, -1)[:, :n]
    means = d[idx].mean(axis=1)
    return {"mean": float(d.mean()), "ci95": [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]}


NULL13 = core.total_hits_null(13, N_TARGETS)


def null_p(total, K=13):
    pmf = NULL13 if K == 13 else core.total_hits_null(K, N_TARGETS)
    return core.upper_tail(pmf, total)


def pctile(pmf, q):
    return int(np.searchsorted(np.cumsum(pmf), q))


# ---------------------------------------------------------------------------- theory
def theory_tables():
    out = {}
    Ds = [0.001, 0.0025, 0.005, 0.01, 0.02, round(log(20) / N_TARGETS, 6), 0.1]
    out["D_grid_nats_per_draw"] = Ds
    out["D_oracle_expected_e20_over_52"] = log(20) / N_TARGETS
    fr = {}
    for K in (7, 10, 13, 14, 20):
        h0 = core.hyper_pmf(K)
        rows = []
        for D in Ds:
            mean, _ = core.max_mean_given_kl(h0, D)
            rows.append({"D": D, "max_E_H": mean, "max_lift_per_draw": mean - K / 10,
                         "max_P4plus": core.kl_inverse_upper(float(h0[4:].sum()), D),
                         "max_P5": core.kl_inverse_upper(float(h0[5]), D)})
        fr[str(K)] = {"uniform": {"E_H": K / 10, "P4plus": float(h0[4:].sum()), "P5": float(h0[5])}, "frontier": rows}
    out["frontier_by_K"] = fr
    p0 = PORTFOLIO_4PLUS_STATES / core.N_LINES
    out["portfolio_20_lines_any_4plus"] = {"uniform": p0, "states": PORTFOLIO_4PLUS_STATES,
                                           "frontier": [{"D": D, "max_P": core.kl_inverse_upper(p0, D)} for D in Ds]}
    out["T1_null_K13_52_targets"] = {"mean": 67.6, "sd": float(np.sqrt(np.dot((np.arange(len(NULL13)) - 67.6) ** 2, NULL13))),
                                     "p95": pctile(NULL13, 0.95), "p99": pctile(NULL13, 0.99),
                                     "P_ge": {str(x): null_p(x) for x in (75, 78, 80, 81, 84)}}
    out["static_heterogeneity_to_KL"] = [{"sigma_pi": s, "KL_nats_per_draw_approx": 0.5 * 50 * s * s / core.COV_EIG}
                                         for s in (0.0025, 0.005, 0.01, 0.02)]
    e45 = 0.005709 * log(2)
    h0 = core.hyper_pmf(13)
    out["E0045_main_composition_gain"] = {"bits_per_draw": 0.005709, "nats_per_draw": e45,
                                          "max_K13_lift_per_draw_if_true_KL": core.max_mean_given_kl(h0, e45)[0] - 1.3,
                                          "max_K13_lift_52_targets": 52 * (core.max_mean_given_kl(h0, e45)[0] - 1.3)}
    return out


def benchmark_prices(imp):
    h0 = core.hyper_pmf(13)
    out = {}
    for a in IMPORTED_ARMS:
        tg = imp["targets"]
        hits = sum(r["arms"][a]["hits"] for r in tg)
        neutral = sum(r["arms"][a]["neutral"] for r in tg)
        expected = sum(r["arms"][a]["expected"] for r in tg)
        loss = np.array([r["arms"][a]["loss"] for r in tg])
        out[a] = {"realized_hits": hits, "neutral_hits": neutral, "self_expected_hits": expected,
                  "min_KL_for_realized_lift": core.min_kl_for_mean(h0, hits / N_TARGETS),
                  "min_KL_for_neutral_lift": core.min_kl_for_mean(h0, neutral / N_TARGETS),
                  "realized_mean_logscore_gain_nats": float(-loss.mean()),
                  "cumulative_likelihood_ratio_vs_uniform": float(np.exp(-loss.sum())),
                  "exact_T1_p_realized": null_p(hits), "exact_T1_p_neutral": null_p(neutral)}
    return out


# ---------------------------------------------------------------------------- exchangeability battery
def battery(lanes, S=200_000, chunk=10_000, seed=48029, L=10):
    T = 57
    rng = np.random.default_rng(seed)
    disp, ov = [], []
    for _ in range(S // chunk):
        idx = np.argpartition(rng.random((chunk * T, core.N), dtype=np.float32), core.PICK, axis=1)[:, :core.PICK]
        Xs = np.zeros((chunk * T, core.N), dtype=np.uint8)
        np.put_along_axis(Xs, idx, 1, axis=1)
        Xs = Xs.reshape(chunk, T, core.N)
        c = Xs.sum(axis=1).astype(float)
        disp.append(((c - 0.1 * T) ** 2).sum(axis=1))
        ov.append(np.stack([(Xs[:, l:] * Xs[:, :-l]).sum(axis=(1, 2)) for l in range(1, L + 1)], axis=1))
    disp = np.concatenate(disp)
    ov = np.concatenate(ov).astype(float)
    mu, sd = ov.mean(axis=0), ov.std(axis=0)
    Qsim = (((ov - mu) / sd) ** 2).sum(axis=1)
    out = {"simulated_histories": S, "seed": seed}
    for name, X in lanes.items():
        c = X.sum(axis=0)
        d_obs = float(((c - 0.1 * T) ** 2).sum())
        o_obs = np.array([float((X[l:] * X[:-l]).sum()) for l in range(1, L + 1)])
        z = (o_obs - mu) / sd
        q_obs = float((z ** 2).sum())
        out[name] = {"count_dispersion": d_obs, "p_dispersion": float((np.sum(disp >= d_obs) + 1) / (S + 1)),
                     "count_min_max": [int(c.min()), int(c.max())],
                     "lag_overlaps": o_obs.tolist(), "lag_null_mean": mu.tolist(), "lag_z": z.tolist(),
                     "omnibus_Q": q_obs, "p_omnibus": float((np.sum(Qsim >= q_obs) + 1) / (S + 1))}
    return out


def laplace_logml(X, F, tau_s, tau_b):
    T = X.shape[0]
    if tau_s is None and tau_b is None:
        return -T * core.LOG_N_LINES
    p = core.fit_map(X, F, tau_s, tau_b)
    use_s, use_b = tau_s is not None, tau_b is not None
    th = np.zeros((T, core.N))
    if use_s:
        th += p[: core.N]
    if use_b:
        th += F @ p[core.N if use_s else 0 :]
    pi, P2, le5, thc = core.cb_pairs(th)
    loglik = float((thc * X).sum() - le5.sum())
    C = P2 - pi[:, :, None] * pi[:, None, :]
    J = []
    if use_s:
        J.append(np.broadcast_to(np.eye(core.N), (T, core.N, core.N)))
    if use_b:
        J.append(F)
    J = np.concatenate(J, axis=2)
    A = np.einsum("uia,uij,ujb->ab", J, C, J)
    parts = []
    if use_s:
        parts.append(np.full(core.N, 1 / tau_s**2))
    if use_b:
        parts.append(np.full(F.shape[2], 1 / tau_b**2))
    prec = np.concatenate(parts)
    A += np.diag(prec)
    _, logdet = np.linalg.slogdet(A)
    log_prior_terms = -0.5 * np.sum(prec * p * p) + 0.5 * np.sum(np.log(prec))
    return loglik + log_prior_terms - 0.5 * logdet


def heterogeneity_posterior(X):
    F = core.lag_features(X, wf.LAGS)
    out = {}
    coarse = [0.0, 0.025, 0.05, 0.10, 0.20, 0.40]
    lm0 = laplace_logml(X, None, None, None)
    out["static_log_bayes_factor_vs_uniform"] = {str(t): (laplace_logml(X, None, t, None) - lm0) if t > 0 else 0.0
                                                for t in coarse}
    out["memory_log_bayes_factor_vs_uniform"] = {str(t): (laplace_logml(X, F, None, t) - lm0) if t > 0 else 0.0
                                                for t in [0.0, 0.025, 0.05, 0.10, 0.20, 0.40]}
    fine = np.round(np.arange(0.0, 0.4001, 0.0125), 6)
    lm = np.array([laplace_logml(X, None, t, None) if t > 0 else lm0 for t in fine])
    post = np.exp(lm - lm.max())
    post /= post.sum()
    cdf = np.cumsum(post)
    ub = float(fine[np.searchsorted(cdf, 0.95)])
    out["static_tau_posterior_uniform_prior_0_to_0.4"] = {"grid": fine.tolist(), "posterior": post.tolist(),
                                                          "posterior_mean_tau": float(np.dot(fine, post)),
                                                          "tau_95_upper": ub, "sigma_pi_95_upper": ub * core.COV_EIG}
    return out


# ---------------------------------------------------------------------------- learnability
def learnability(sigmas=(0.0025, 0.005, 0.01, 0.02), ns=(57, 104, 260, 520, 1040), reps=100, seed=48031):
    rng = np.random.default_rng(seed)
    table = []
    for sg in sigmas:
        tau = sg / core.COV_EIG
        for n in ns:
            acc = {k: [] for k in ("oracle_lift", "learner_lift", "freq_lift", "oracle_P4", "learner_P4",
                                   "oracle_KL", "learner_gain")}
            for _ in range(reps):
                th = rng.normal(0, tau, core.N)
                pi, le5, thc = core.cb_marginals(th)
                ob = np.argsort(-pi)[:13]
                acc["oracle_lift"].append(pi[ob].sum() - 1.3)
                acc["oracle_P4"].append(core.h_law(th, np.isin(np.arange(50), ob))[4:].sum())
                acc["oracle_KL"].append(float(pi @ thc - le5 + core.LOG_N_LINES))
                Xs = core.sample_cb(th, n, rng)
                est = core.fit_map(Xs, None, tau, None)
                s, b, k = core.select_with_ties(est, 13)
                acc["learner_lift"].append(pi[s].sum() + (k / len(b)) * pi[b].sum() - 1.3)
                p4 = []
                for _r in range(10):
                    bk = core.realized_basket(s, b, k, rng)
                    p4.append(core.h_law(th, np.isin(np.arange(50), bk))[4:].sum())
                acc["learner_P4"].append(float(np.mean(p4)))
                _, le5h, thh = core.cb_marginals(est)
                acc["learner_gain"].append(float(pi @ thh - le5h + core.LOG_N_LINES))
                s2, b2, k2 = core.select_with_ties(Xs.sum(axis=0), 13)
                acc["freq_lift"].append(pi[s2].sum() + (k2 / len(b2)) * pi[b2].sum() - 1.3)
            table.append({"sigma_pi": sg, "n_draws": n, "reps": reps,
                          **{k: float(np.mean(v)) for k, v in acc.items()},
                          "learner_lift_sd": float(np.std(acc["learner_lift"])),
                          "learner_gain_sd": float(np.std(acc["learner_gain"]))})
    return {"uniform_P4plus_K13": float(core.hyper_pmf(13)[4:].sum()), "seed": seed, "table": table}


def learnable_lift_at(learn, sigma, n=57):
    pts = [(0.0, 0.0)] + [(r["sigma_pi"], r["learner_lift"]) for r in learn["table"] if r["n_draws"] == n]
    xs, ys = zip(*sorted(pts))
    return float(np.interp(sigma, xs, ys))


# ---------------------------------------------------------------------------- aggregation
def summarise_arm(recs, arm, imported=None):
    if imported is not None:
        hits = np.array([r["arms"][arm]["hits"] for r in imported])
        neutral = np.array([r["arms"][arm]["neutral"] for r in imported])
        loss = np.array([r["arms"][arm]["loss"] for r in imported])
        hd = np.bincount(hits, minlength=6)
        return {"source": "imported", "realized_hits": int(hits.sum()), "neutral_hits": float(neutral.sum()),
                "H_distribution_realized": hd.tolist(), "catastrophic_le1_realized": int(hd[:2].sum()),
                "three_plus_realized": int(hd[3:].sum()), "four_plus_realized": int(hd[4:].sum()),
                "five_realized": int(hd[5]), "loss": block_boot(loss), "log_e": float(-loss.sum()),
                "e_value": float(np.exp(-loss.sum())), "running_max_e": float(np.exp(np.cumsum(-loss).max())),
                "exact_T1_p_neutral": null_p(neutral.sum()),
                "exact_T1_p_realized": null_p(hits.sum())}
    A = [r["arms"][arm] for r in recs]
    hits = np.array([a["hits"] for a in A])
    neutral = np.array([a["neutral_E"] for a in A])
    laws = np.array([a["neutral_law"] for a in A])
    loss = np.array([a["loss_delta"] for a in A])
    alt = np.array([a["alt_seed_hits"] for a in A]).sum(axis=0)
    hd = np.bincount(hits, minlength=6)
    out = {"source": "E0048", "realized_hits": int(hits.sum()), "neutral_hits": float(neutral.sum()),
           "alt_seed_realized_hits": alt.tolist(),
           "H_distribution_realized": hd.tolist(), "H_distribution_neutral_expected": laws.sum(axis=0).tolist(),
           "catastrophic_le1_realized": int(hd[:2].sum()), "catastrophic_le1_neutral": float(laws[:, :2].sum()),
           "three_plus_realized": int(hd[3:].sum()), "three_plus_neutral": float(laws[:, 3:].sum()),
           "four_plus_realized": int(hd[4:].sum()), "four_plus_neutral": float(laws[:, 4:].sum()),
           "five_realized": int(hd[5]), "five_neutral": float(laws[:, 5].sum()),
           "loss": block_boot(loss), "log_e": float(-loss.sum()), "e_value": float(np.exp(-loss.sum())),
           "running_max_e": float(np.exp(np.cumsum(-loss).max())),
           "brier": block_boot([a["brier_delta"] for a in A]),
           "self_implied_E_hits": float(sum(a["implied"]["E_H"] for a in A)),
           "self_implied_4plus_draws": float(sum(a["implied"]["P4plus"] for a in A)),
           "self_implied_5_draws": float(sum(a["implied"]["P5"] for a in A)),
           "exact_T1_p_neutral": null_p(neutral.sum()), "exact_T1_p_realized": null_p(hits.sum()),
           "early_late": {"neutral_hits": [float(neutral[:26].sum()), float(neutral[26:].sum())],
                          "mean_loss": [float(loss[:26].mean()), float(loss[26:].mean())]},
           "tie_dates": int(sum(1 for a in A if a["tie_block"] > a["tie_seats"]))}
    for key in A[0]:
        if key.startswith("decomp_"):
            comp = np.array([a[key]["comp_nats"] for a in A])
            ident = np.array([a[key]["ident_nats"] for a in A])
            out[key] = {"composition": block_boot(comp), "identity": block_boot(ident),
                        "composition_bits_per_target": float(comp.mean() / log(2)),
                        "identity_bits_per_target": float(ident.mean() / log(2)),
                        "identity_cumulative_LR": float(np.exp(ident.sum()))}
    return out


def paired(recs, a, b, imported=None):
    la = np.array([r["arms"][a]["loss_delta"] for r in recs])
    na = np.array([r["arms"][a]["neutral_E"] for r in recs])
    if imported is not None:
        lb = np.array([r["arms"][b]["loss"] for r in imported])
        nb = np.array([r["arms"][b]["neutral"] for r in imported])
    else:
        lb = np.array([r["arms"][b]["loss_delta"] for r in recs])
        nb = np.array([r["arms"][b]["neutral_E"] for r in recs])
    return {"delta_loss_a_minus_b": block_boot(la - lb), "delta_neutral_hits_a_minus_b": block_boot(na - nb),
            "delta_neutral_hits_total": float((na - nb).sum())}


def seeded_random_paths(X, seeds=range(48100, 48109)):
    """Protocol section 4: nine seeded uniformly random K13 basket paths over the 52 targets."""
    out = {}
    for sd in seeds:
        rng = np.random.default_rng(sd)
        hits = [int(X[t, rng.choice(core.N, 13, replace=False)].sum())
                for t in range(wf.FIRST_TARGET_ROW - 1, X.shape[0])]
        hd = np.bincount(hits, minlength=6)
        out[str(sd)] = {"hits": int(sum(hits)), "le1": int(hd[:2].sum()), "four_plus": int(hd[4:].sum())}
    return out


def lane_summary(recs, imported=None):
    arms = list(recs[0]["arms"].keys())
    s = {"arms": {a: summarise_arm(recs, a) for a in arms}}
    if imported is not None:
        for a in IMPORTED_ARMS:
            s["arms"][f"imported_{a}"] = summarise_arm(None, a, imported)
    s["paired_F3_vs"] = {b: paired(recs, "F3", b) for b in arms if b != "F3"}
    if imported is not None:
        s["paired_F3_vs"].update({f"imported_{b}": paired(recs, "F3", b, imported) for b in IMPORTED_ARMS})
    sec = {}
    for K in wf.K_SECONDARY:
        laws = np.array([r["F3_secondary_K"][str(K)]["neutral_law"] for r in recs])
        tot = float((laws @ np.arange(6)).sum())
        sec[str(K)] = {"neutral_hits": tot, "uniform_expected": K / 10 * N_TARGETS,
                       "exact_T1_p": null_p(tot, K), "four_plus_neutral": float(laws[:, 4:].sum()),
                       "five_neutral": float(laws[:, 5].sum()), "le1_neutral": float(laws[:, :2].sum())}
    s["F3_secondary_K"] = sec
    comp_lr = {}
    for key in recs[0]["F3_component_logratio"]:
        comp_lr[key] = float(sum(r["F3_component_logratio"][key] for r in recs))
    s["component_cumulative_log_LR_targets"] = comp_lr
    s["F3_final_family_weights"] = recs[-1]["arms"]["F3"]["bma_family_weights"]
    return s


def main():
    Xm, dm, hm = load_lane("draw_history.jsonl")
    Xx, dx, hx = load_lane("powerball_xtra_history.jsonl")
    assert Xm.shape[0] == 57 and Xx.shape[0] == 57 and dm[0] >= "2026-06-02"
    imp = imported_benchmarks(dm, Xm)
    results = {"experiment": "E0048", "protocol_commit": "9dca394",
               "data": {"main_rows": 57, "xtra_rows": 57, "first": dm[0], "last": dm[-1],
                        "main_sha256": hm, "xtra_sha256": hx,
                        "targets": f"rows 6-57 ({dm[5]} to {dm[-1]}), 52 per lane"}}
    print("theory ...", flush=True)
    results["theory"] = theory_tables()
    results["benchmark_information_prices_main"] = benchmark_prices(imp)
    print("battery ...", flush=True)
    results["exchangeability_battery"] = battery({"main": Xm, "xtra": Xx})
    print("heterogeneity posterior ...", flush=True)
    results["heterogeneity_posterior"] = {"main": heterogeneity_posterior(Xm), "xtra": heterogeneity_posterior(Xx)}
    print("learnability ...", flush=True)
    learn = learnability()
    results["learnability_static"] = learn
    print("walk-forward main ...", flush=True)
    groups = [None] * 57
    for i, r in enumerate(imp["targets"]):
        groups[wf.FIRST_TARGET_ROW - 1 + i] = r["arms"]["e0039"]["basket"]
    rm = wf.run_lane(Xm, dm, external_groups=groups)
    print("walk-forward xtra ...", flush=True)
    rx = wf.run_lane(Xx, dx)
    for name, recs in (("main_scorecard.jsonl", rm), ("xtra_scorecard.jsonl", rx)):
        (HERE / name).write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")
    results["walkforward"] = {"main": lane_summary(rm, imp["targets"]), "xtra": lane_summary(rx)}
    results["walkforward"]["main"]["seeded_random_paths_K13"] = seeded_random_paths(Xm)
    results["walkforward"]["xtra"]["seeded_random_paths_K13"] = seeded_random_paths(Xx)
    iid_path = HERE / "iid_calibration.json"
    if iid_path.exists():
        cal = json.loads(iid_path.read_text(encoding="utf-8"))
        H = cal["histories"]
        summ = {"histories_completed": len(H)}
        for a in H[0]:
            tot = np.array([h[a]["neutral_total"] for h in H])
            le = np.array([h[a]["log_e"] for h in H])
            summ[a] = {"neutral_total_mean": float(tot.mean()), "neutral_total_sd": float(tot.std()),
                       "neutral_total_max": float(tot.max()), "frac_ge_80": float(np.mean(tot >= 80)),
                       "log_e_mean": float(le.mean()), "frac_e_ge_20": float(np.mean(le >= log(20))),
                       "mean_e_value": float(np.mean(np.exp(le)))}
        best = np.array([max(h[a]["neutral_total"] for a in ("F1", "F2", "F3", "SHRUNK_FREQ", "RECENT5_CB")) for h in H])
        summ["best_of_5_arms_frac_ge_80"] = float(np.mean(best >= 80))
        results["iid_pipeline_calibration"] = summ
    # ------------------------------------------------------------- frozen decision rules
    dec = {}
    for lane, Xl in (("main", Xm), ("xtra", Xx)):
        f3 = results["walkforward"][lane]["arms"]["F3"]
        ub = results["heterogeneity_posterior"][lane]["static_tau_posterior_uniform_prior_0_to_0.4"]["sigma_pi_95_upper"]
        learn_ub = learnable_lift_at(learn, ub, 57)
        gate = f3["e_value"] >= 20
        acq = (f3["neutral_hits"] >= pctile(NULL13, 0.95) and f3["loss"]["ci95"][1] < 0
               and f3["loss"]["mean"] <= min(results["walkforward"][lane]["arms"]["F1"]["loss"]["mean"],
                                             results["walkforward"][lane]["arms"]["F2"]["loss"]["mean"]))
        if gate and acq:
            cls = "PROVISIONAL_SIGNAL"
        elif not gate and (f3["e_value"] < 1 or learn_ub < 0.05):
            cls = "REJECT"
        else:
            cls = "INSUFFICIENT_EVIDENCE"
        dec[lane] = {"F3_e_value": f3["e_value"], "gate_e_ge_20": gate, "leans_null_e_lt_1": f3["e_value"] < 1,
                     "acquisition_conditions_met": acq, "sigma_pi_95_upper": ub,
                     "learnable_K13_lift_per_draw_at_upper_bound_n57": learn_ub, "classification": cls}
    results["decision_inputs"] = dec
    # Post-freeze DESCRIPTIVE addendum (does not enter the frozen decision rule): the posterior 95%
    # upper bounds exceeded the frozen learnability grid (max sigma 0.02), so the rule's interpolation
    # is clamped. Evaluate the learner directly at sigma 0.03 for n=57 and n=104.
    add = learnability(sigmas=(0.03,), ns=(57, 104), reps=100, seed=48032)
    results["learnability_addendum_post_freeze_descriptive"] = add
    (HERE / "results.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(json.dumps(dec, indent=1))


if __name__ == "__main__":
    main()
