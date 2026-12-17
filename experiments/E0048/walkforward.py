"""E0048 strict walk-forward engine (protocol sections 3-6).

For every row t (1-based) the components are fitted on rows 1..t-1 only, the predictive law is
frozen, and only then is row t used for scoring and, from t+1 on, for fitting/BMA weights.
"""
from __future__ import annotations

from math import comb, log

import numpy as np

import e0048_core as core

TAU_S = (0.05, 0.10, 0.20, 0.40)
TAU_B = (0.05, 0.10, 0.20)
LAGS = 10
FIRST_TARGET_ROW = 6  # 1-based; rows 6..57 -> 52 targets
K_PRIMARY = 13
K_SECONDARY = (7, 10, 14, 20)
ALT_SEEDS = tuple(range(1, 9))

COMPONENTS = ([("U", None, None)] + [("S", ts, None) for ts in TAU_S]
              + [("M", None, tb) for tb in TAU_B]
              + [("SM", ts, tb) for ts in TAU_S for tb in TAU_B])


def _prior(formulation: str) -> np.ndarray:
    pr = np.zeros(len(COMPONENTS))
    for c, (kind, _, _) in enumerate(COMPONENTS):
        if kind == "U":
            pr[c] = 0.5
        elif formulation == "F1" and kind == "S":
            pr[c] = 0.5 / len(TAU_S)
        elif formulation == "F2" and kind == "M":
            pr[c] = 0.5 / len(TAU_B)
        elif formulation == "F3":
            pr[c] = {"S": (1 / 6) / len(TAU_S), "M": (1 / 6) / len(TAU_B),
                     "SM": (1 / 6) / (len(TAU_S) * len(TAU_B))}[kind]
    assert abs(pr.sum() - 1.0) < 1e-12
    return pr


PRIORS = {f: _prior(f) for f in ("F1", "F2", "F3")}


def component_predictives(X: np.ndarray, kinds=("S", "M", "SM")):
    """theta[c, t] = frozen predictive tilt for row t (0-based) using rows < t; logq[c, t]."""
    T = X.shape[0]
    F = core.lag_features(X, LAGS)
    theta = np.zeros((len(COMPONENTS), T, core.N))
    for c, (kind, ts, tb) in enumerate(COMPONENTS):
        if kind == "U" or kind not in kinds:
            continue
        use_s, use_b = ts is not None, tb is not None
        p = None
        for t in range(1, T):
            p = core.fit_map(X[:t], F[:t] if use_b else None, ts, tb, init=p)
            theta[c, t] = core.predict_theta(p, F[t] if use_b else None, use_s, use_b)
    logq = core.line_logprob(theta, X[None, :, :])
    return theta, logq


def mixture_weights(logq: np.ndarray, prior: np.ndarray, t: int) -> np.ndarray:
    """BMA weights entering row t (0-based): prior x prequential likelihood of rows 1..t-1."""
    lw = np.log(np.where(prior > 0, prior, 1.0)) + logq[:, 1:t].sum(axis=1)
    lw = np.where(prior > 0, lw, -np.inf)
    lw -= lw.max()
    w = np.exp(lw)
    return w / w.sum()


def baseline_theta(X: np.ndarray, t: int, kind: str) -> np.ndarray:
    if kind == "SHRUNK_FREQ":
        c, n, m = X[:t].sum(axis=0), t, 50.0
    elif kind == "RECENT5_CB":
        lo = max(0, t - 5)
        c, n, m = X[lo:t].sum(axis=0), t - lo, 5.0
    else:
        raise ValueError(kind)
    q = (c + 0.1 * m) / (n + m)
    return np.log(q / 0.1)


class Arm:
    """A predictive law at one target: a mixture of CB tilts (weights, thetas)."""

    def __init__(self, weights, thetas):
        keep = weights > 0
        self.w = np.asarray(weights)[keep]
        self.th = np.asarray(thetas)[keep]
        pis = core.cb_marginals(self.th)[0]
        self.pi = self.w @ pis

    def logprob(self, x):
        lp = core.line_logprob(self.th, x[None, :])
        m = lp.max()
        return float(m + np.log(np.sum(self.w * np.exp(lp - m))))

    def law_of(self, mask):
        return self.w @ core.h_law(self.th, mask)


def _mask(idx):
    m = np.zeros(core.N)
    m[np.asarray(idx, dtype=int)] = 1.0
    return m


def score_arm(arm: Arm, x: np.ndarray, row: int, K: int, groups: dict, detailed: bool = True):
    sure, block, seats = core.select_with_ties(arm.pi, K)
    law = core.neutral_hit_law(sure, block, seats, x)
    rec = {"neutral_E": float(np.dot(np.arange(6), law)), "neutral_law": law.tolist()}
    if not detailed:
        return rec
    basket = core.realized_basket(sure, block, seats, np.random.default_rng(48000 + row))
    lp = arm.logprob(x)
    implied = arm.law_of(_mask(basket))
    rec.update({
        "basket": [int(i) + 1 for i in basket],
        "hits": int(x[basket].sum()),
        "tie_block": int(len(block)), "tie_seats": int(seats),
        "alt_seed_hits": [int(x[core.realized_basket(sure, block, seats,
                                                     np.random.default_rng(48000 + 1000 * k + row))].sum())
                          for k in ALT_SEEDS],
        "loss_delta": float(-lp - core.LOG_N_LINES),
        "brier_delta": float(np.sum((arm.pi - x) ** 2) - 4.5),
        "implied": {"E_H": float(np.dot(np.arange(6), implied)), "P3plus": float(implied[3:].sum()),
                    "P4plus": float(implied[4:].sum()), "P5": float(implied[5])},
    })
    for gname, gidx in groups.items():
        gm = _mask(gidx)
        r = int(x[np.asarray(gidx, dtype=int)].sum())
        RL = arm.law_of(gm)
        h0 = comb(13, r) * comb(37, 5 - r) / core.N_LINES
        comp = log(RL[r]) - log(h0)
        ident = (lp - log(RL[r])) + log(comb(13, r) * comb(37, 5 - r))
        rec[f"decomp_{gname}"] = {"R": r, "comp_nats": comp, "ident_nats": ident}
    return rec


def run_lane(X: np.ndarray, dates=None, external_groups=None, detailed: bool = True, kinds=("S", "M", "SM")):
    """Walk-forward over targets rows 6..T. Returns list of per-target records."""
    T = X.shape[0]
    theta, logq = component_predictives(X, kinds)
    records = []
    for t in range(FIRST_TARGET_ROW - 1, T):
        row = t + 1
        x = X[t]
        arms = {}
        for f, prior in PRIORS.items():
            w = mixture_weights(logq, prior, t)
            arms[f] = (Arm(w, theta[:, t]), w)
        for b in ("SHRUNK_FREQ", "RECENT5_CB"):
            arms[b] = (Arm(np.ones(1), baseline_theta(X, t, b)[None, :]), None)
        arms["UNIFORM"] = (Arm(np.ones(1), np.zeros((1, core.N))), None)
        groups = {}
        if detailed:
            r5 = arms["RECENT5_CB"][0]
            s, bl, se = core.select_with_ties(r5.pi, K_PRIMARY)
            groups["recent5cb"] = core.realized_basket(s, bl, se, np.random.default_rng(48000 + row))
            if external_groups is not None:
                groups["e0039"] = np.asarray(external_groups[t], dtype=int) - 1
        rec = {"row": row, "date": None if dates is None else dates[t],
               "winners": [int(i) + 1 for i in np.flatnonzero(x)], "arms": {}}
        for name, (arm, w) in arms.items():
            rec["arms"][name] = score_arm(arm, x, row, K_PRIMARY, groups, detailed)
            if w is not None and detailed:
                fam = {}
                for c, (kind, _, _) in enumerate(COMPONENTS):
                    fam[kind] = fam.get(kind, 0.0) + float(w[c])
                rec["arms"][name]["bma_family_weights"] = fam
        if detailed:
            rec["F3_secondary_K"] = {str(K): score_arm(arms["F3"][0], x, row, K, {}, detailed=False)
                                     for K in K_SECONDARY}
            rec["F3_component_logratio"] = {f"{k}|{ts}|{tb}": float(logq[c, t] + core.LOG_N_LINES)
                                            for c, (k, ts, tb) in enumerate(COMPONENTS)}
        else:
            for name, (arm, _) in arms.items():
                rec["arms"][name]["loss_delta"] = float(-arm.logprob(x) - core.LOG_N_LINES)
        records.append(rec)
    return records
