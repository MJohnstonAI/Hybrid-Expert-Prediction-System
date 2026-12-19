"""E0048 core mathematics.

Exact conditional-Bernoulli (CB) tilts of the uniform legal 5-of-50 line law:

    P_theta(W) = exp(sum_{i in W} theta_i) / e_5(exp(theta)),   |W| = 5.

The law equals the uniform legal-line null exactly when theta is constant. Normalization
over all C(50,5) legal lines is exact via elementary symmetric polynomials (no enumeration,
no product of slot marginals, no HLR/VVD/terminal factors).

Also provides the exact acquisition-information frontier (Theorem T2) and the exact
distribution-free acquisition null (Theorem T1).
"""
from __future__ import annotations

from math import comb, exp, log

import numpy as np

N = 50
PICK = 5
N_LINES = comb(N, PICK)  # 2,118,760
LOG_N_LINES = log(N_LINES)  # 14.566342...
# Uniform inclusion covariance: Var = 0.09, Cov = 20/2450 - 0.01; eigenvalue on centred subspace:
COV_EIG = 0.09 + (0.01 - 20.0 / 2450.0)  # 0.0918367...


# ---------------------------------------------------------------------------
# Elementary symmetric polynomials and CB statistics
# ---------------------------------------------------------------------------

def esp(w: np.ndarray, kmax: int = PICK) -> np.ndarray:
    """e_0..e_kmax of the last axis of w (vectorised over leading axes)."""
    w = np.asarray(w, dtype=float)
    E = np.zeros(w.shape[:-1] + (kmax + 1,))
    E[..., 0] = 1.0
    for j in range(w.shape[-1]):
        # RHS is evaluated with the old E, so this is the descending in-place update.
        E[..., 1:] = E[..., 1:] + w[..., j : j + 1] * E[..., :-1]
    return E


def centre(theta: np.ndarray) -> np.ndarray:
    theta = np.asarray(theta, dtype=float)
    return theta - theta.mean(axis=-1, keepdims=True)


def cb_marginals(theta: np.ndarray):
    """Inclusion probabilities pi_i = w_i e_4(w_-i)/e_5(w), log e_5, centred theta."""
    th = centre(theta)
    w = np.exp(th)
    E = esp(w)
    em = np.ones_like(w)
    for k in range(1, PICK):
        em = E[..., k : k + 1] - w * em
    pi = w * em / E[..., PICK : PICK + 1]
    return pi, np.log(E[..., PICK]), th


def cb_pairs(theta: np.ndarray):
    """Marginals, pairwise inclusion matrix P2[i,j] = P(i,j in W) and log e_5."""
    th = centre(theta)
    w = np.exp(th)
    E = esp(w)
    em = [np.ones_like(w)]
    for k in range(1, PICK):
        em.append(E[..., k : k + 1] - w * em[k - 1])  # e_k(w without i)
    pi = w * em[PICK - 1] / E[..., PICK : PICK + 1]
    emm = np.ones(w.shape + (w.shape[-1],))  # e_0(w without i, j)
    for k in range(1, PICK - 1):
        emm = em[k][..., :, None] - w[..., None, :] * emm  # e_k(w without i and j)
    P2 = w[..., :, None] * w[..., None, :] * emm / E[..., PICK, None, None]
    idx = np.arange(w.shape[-1])
    P2[..., idx, idx] = pi
    return pi, P2, np.log(E[..., PICK]), th


def line_logprob(theta: np.ndarray, X: np.ndarray) -> np.ndarray:
    """log P_theta(W) for indicator vectors X (same leading shape as theta, or broadcast)."""
    _, log_e5, th = cb_marginals(theta)
    return (th * X).sum(axis=-1) - log_e5


def h_law(theta: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Exact law of H = |W cap B| under P_theta for basket mask B (bool/0-1 over 50)."""
    th = centre(theta)
    w = np.exp(th)
    m = np.asarray(mask, dtype=float)
    EB = esp(w * m)
    EC = esp(w * (1.0 - m))
    E5 = esp(w)[..., PICK]
    out = np.stack([EB[..., h] * EC[..., PICK - h] for h in range(PICK + 1)], axis=-1)
    return out / E5[..., None]


def count_law(theta: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Alias: law of R = |W cap G| for a group mask G (composition law)."""
    return h_law(theta, mask)


# ---------------------------------------------------------------------------
# Hypergeometric / exact nulls
# ---------------------------------------------------------------------------

def hyper_pmf(K: int, n: int = N, draws: int = PICK) -> np.ndarray:
    """P(H=h), h=0..draws, for a K-basket under uniform draws of `draws` from n."""
    return np.array([comb(K, h) * comb(n - K, draws - h) / comb(n, draws) for h in range(draws + 1)])


def hyper_general(m: int, b: int, s: int) -> np.ndarray:
    """P(J=j), j=0..s: J = winners among s seats chosen uniformly from a block of m with b winners."""
    tot = comb(m, s)
    return np.array([comb(b, j) * comb(m - b, s - j) / tot for j in range(s + 1)])


def total_hits_null(K: int, n_targets: int) -> np.ndarray:
    """Exact law of total hits over n_targets i.i.d. Hypergeometric(50,5,K) (Theorem T1)."""
    base = hyper_pmf(K)
    out = np.array([1.0])
    for _ in range(n_targets):
        out = np.convolve(out, base)
    return out


def upper_tail(pmf: np.ndarray, x: float) -> float:
    k = int(np.ceil(x - 1e-9))
    return float(pmf[k:].sum()) if k < len(pmf) else 0.0


# ---------------------------------------------------------------------------
# Exact acquisition-information frontier (Theorem T2)
# ---------------------------------------------------------------------------

def _kl(p: np.ndarray, q: np.ndarray) -> float:
    m = p > 0
    return float(np.sum(p[m] * np.log(p[m] / q[m])))


def tilt(h0: np.ndarray, lam: float) -> np.ndarray:
    k = np.arange(len(h0))
    lw = np.log(np.maximum(h0, 1e-300)) + lam * k
    lw -= lw.max()
    p = np.exp(lw) * (h0 > 0)
    return p / p.sum()


def max_mean_given_kl(h0: np.ndarray, D: float) -> tuple[float, float]:
    """max E[H] over laws with KL(.||h0) <= D; returns (max mean, lambda)."""
    if D <= 0:
        return float(np.dot(np.arange(len(h0)), h0)), 0.0
    lo, hi = 0.0, 1.0
    while _kl(tilt(h0, hi), h0) < D and hi < 1e4:
        hi *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _kl(tilt(h0, mid), h0) < D:
            lo = mid
        else:
            hi = mid
    p = tilt(h0, lo)
    return float(np.dot(np.arange(len(h0)), p)), lo


def binary_kl(q: float, p: float) -> float:
    out = 0.0
    if q > 0:
        out += q * log(q / p)
    if q < 1:
        out += (1 - q) * log((1 - q) / (1 - p))
    return out


def kl_inverse_upper(p0: float, D: float) -> float:
    """Largest q >= p0 with binary KL(q || p0) <= D."""
    if D <= 0:
        return p0
    lo, hi = p0, 1.0
    if binary_kl(hi, p0) <= D:
        return 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if binary_kl(mid, p0) <= D:
            lo = mid
        else:
            hi = mid
    return lo


def min_kl_for_mean(h0: np.ndarray, target_mean: float) -> float:
    """Minimum KL (nats/draw) any law needs to raise E[H] to target_mean."""
    base = float(np.dot(np.arange(len(h0)), h0))
    if target_mean <= base:
        return 0.0
    lo, hi = 0.0, 1.0
    while float(np.dot(np.arange(len(h0)), tilt(h0, hi))) < target_mean:
        hi *= 2.0
        if hi > 1e4:
            return float("inf")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if float(np.dot(np.arange(len(h0)), tilt(h0, mid))) < target_mean:
            lo = mid
        else:
            hi = mid
    return _kl(tilt(h0, hi), h0)


# ---------------------------------------------------------------------------
# MAP fitting of static / memory / union CB models
# ---------------------------------------------------------------------------

def lag_features(X: np.ndarray, L: int) -> np.ndarray:
    """F[u, i, l-1] = X[u-l, i] (0 when u-l < 0). Uses only draws strictly before u."""
    T = X.shape[0]
    F = np.zeros((T, X.shape[1], L))
    for l in range(1, L + 1):
        if l < T:
            F[l:, :, l - 1] = X[:-l]
    return F


def fit_map(X: np.ndarray, F: np.ndarray | None, tau_s: float | None, tau_b: float | None,
            init: np.ndarray | None = None, tol: float = 1e-7, max_iter: int = 500) -> np.ndarray:
    """Exact Newton MAP for theta_u = s + F_u @ beta under Gaussian priors.

    X: (T,50) training indicators; F: (T,50,L) lag features (None if no memory);
    tau_s None -> no static block; tau_b None -> no memory block.
    Returns parameter vector [s (50)] + [beta (L)].
    """
    T = X.shape[0]
    use_s = tau_s is not None
    use_b = tau_b is not None
    L = F.shape[2] if use_b else 0
    ds = N if use_s else 0
    d = ds + L
    prec = np.concatenate([np.full(ds, 1.0 / tau_s**2) if use_s else np.zeros(0),
                           np.full(L, 1.0 / tau_b**2) if use_b else np.zeros(0)])
    p = np.zeros(d) if init is None else np.array(init, dtype=float)
    if T == 0:
        return np.zeros(d)
    static_only = use_s and not use_b
    csum = X.sum(axis=0)

    def theta_of(pv):
        th = np.zeros((T, N))
        if use_s:
            th = th + pv[:ds][None, :]
        if use_b:
            th = th + F @ pv[ds:]
        return th

    def logpost(pv):
        if static_only:
            _, le5, th = cb_marginals(pv)
            return float(csum @ th - T * le5 - 0.5 * np.sum(prec * pv * pv))
        th = theta_of(pv)
        _, le5, thc = cb_marginals(th)
        return float(np.sum(thc * X) - le5.sum() - 0.5 * np.sum(prec * pv * pv))

    cur = logpost(p)
    for _ in range(max_iter):
        if static_only:
            pi, P2, _, _ = cb_pairs(p)
            C = P2 - np.outer(pi, pi)
            g = (csum - T * pi) - prec * p
            Hn = T * C + np.diag(prec)
        else:
            th = theta_of(p)
            pi, P2, _, _ = cb_pairs(th)
            C = P2 - pi[:, :, None] * pi[:, None, :]  # (T,50,50)
            R = X - pi
            g_parts, blocks = [], []
            if use_s:
                g_parts.append(R.sum(axis=0))
            if use_b:
                g_parts.append(np.einsum("uil,ui->l", F, R))
            g = np.concatenate(g_parts) - prec * p
            Hn = np.zeros((d, d))
            if use_s:
                Hn[:ds, :ds] = C.sum(axis=0)
            if use_b:
                CF = np.einsum("uij,ujl->uil", C, F)  # (T,50,L)
                Hn[ds:, ds:] = np.einsum("uil,uim->lm", F, CF)
                if use_s:
                    cross = CF.sum(axis=0)  # (50,L)
                    Hn[:ds, ds:] = cross
                    Hn[ds:, :ds] = cross.T
            Hn = Hn + np.diag(prec)
        step = np.linalg.solve(Hn, g)
        if np.max(np.abs(step)) < tol:
            break
        a = 1.0
        while a > 1e-8:
            cand = p + a * step
            val = logpost(cand)
            if val >= cur - 1e-12:
                p, cur = cand, val
                break
            a *= 0.5
        else:
            break
    return p


def predict_theta(p: np.ndarray, F_t: np.ndarray | None, use_s: bool, use_b: bool) -> np.ndarray:
    th = np.zeros(N)
    if use_s:
        th = th + p[:N]
    if use_b:
        th = th + F_t @ p[N if use_s else 0 :]
    return th


# ---------------------------------------------------------------------------
# Exact sampling from a CB law (conditional Poisson rejection)
# ---------------------------------------------------------------------------

def sample_cb(theta: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    """n exact draws (n,50) from P_theta via conditional-Poisson rejection sampling."""
    w = np.exp(centre(theta))
    lo, hi = 1e-8, 1e8
    for _ in range(200):  # lambda so that sum p_i = PICK
        lam = np.sqrt(lo * hi)
        s = np.sum(lam * w / (1 + lam * w))
        if s < PICK:
            lo = lam
        else:
            hi = lam
    p = lam * w / (1 + lam * w)
    out = []
    got = 0
    while got < n:
        B = rng.random((max(64, 6 * (n - got)), w.size)) < p
        ok = B[B.sum(axis=1) == PICK]
        out.append(ok)
        got += len(ok)
    return np.concatenate(out)[:n].astype(float)


def sample_uniform_lines(n: int, rng: np.random.Generator) -> np.ndarray:
    idx = np.argpartition(rng.random((n, N)), PICK, axis=1)[:, :PICK]
    X = np.zeros((n, N))
    np.put_along_axis(X, idx, 1.0, axis=1)
    return X


# ---------------------------------------------------------------------------
# Basket selection with explicit tie handling
# ---------------------------------------------------------------------------

def select_with_ties(score: np.ndarray, K: int, rtol: float = 1e-12):
    """Return (sure indices, tied-block indices, seats left for the block)."""
    order = np.argsort(-score, kind="stable")
    kth = score[order[K - 1]]
    tol = rtol * max(1.0, abs(kth))
    sure = np.flatnonzero(score > kth + tol)
    block = np.flatnonzero(np.abs(score - kth) <= tol)
    return sure, block, K - len(sure)


def neutral_hit_law(sure, block, seats, winners: np.ndarray) -> np.ndarray:
    """Exact law of H averaged over all tie resolutions (uniform over seat assignments)."""
    win = set(np.flatnonzero(winners).tolist())
    hs = len(win & set(sure.tolist()))
    b = len(win & set(block.tolist()))
    J = hyper_general(len(block), b, seats)
    out = np.zeros(PICK + 1)
    for j, pj in enumerate(J):
        if pj > 0:
            out[hs + j] += pj
    return out


def realized_basket(sure, block, seats, rng: np.random.Generator) -> np.ndarray:
    pick = rng.choice(block, size=seats, replace=False) if seats > 0 else np.array([], dtype=int)
    return np.sort(np.concatenate([sure, pick]).astype(int))
