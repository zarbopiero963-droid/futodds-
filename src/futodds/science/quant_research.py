"""Batch 3B quantitative-research laboratory (QR01-QR15).

Standard stochastic-process, inference and optimisation routines on
caller-supplied data. Not Futodds vendor formulas; not validated OOS.
PRE-MATCH research integration requires a separate point-in-time contract;
full-sequence smoothing and decoding are not point-in-time features.
"""

from __future__ import annotations

import math
from fractions import Fraction
from itertools import chain
from typing import Any, Callable, Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize, special, stats

from futodds.science.b3_common import (
    ScienceBatch3Error,
    as_matrix,
    as_vector,
    require_int,
    require_positive,
)
from futodds.science.player_models import gaussian_process_team_strength


# --------------------------------------------------------------------------- QR01
def nonhomogeneous_poisson_thinning(rate_fn: Callable[[NDArray], NDArray], rate_max: float, horizon: float, *, seed: int = 0) -> NDArray:
    """Event times of a non-homogeneous Poisson process on [0, horizon] by
    Lewis–Shedler thinning: candidates at rate λ*, accepted w.p. λ(t)/λ*."""
    lm = require_positive("rate_max", rate_max)
    T = require_positive("horizon", horizon)
    rng = np.random.default_rng(seed)
    mean = lm * T
    if not math.isfinite(mean):
        raise ScienceBatch3Error("candidate Poisson mean must be finite")
    try:
        n = rng.poisson(mean)
    except ValueError as exc:
        raise ScienceBatch3Error("candidate Poisson mean outside sampler range") from exc
    cand = np.sort(rng.uniform(0, T, n))
    lam = np.asarray(rate_fn(cand), float)
    if lam.ndim == 0:
        lam = np.broadcast_to(lam, cand.shape) if math.isfinite(float(lam)) and 0 <= lam <= lm else lam
    if lam.shape != cand.shape or not np.all(np.isfinite(lam)) or np.any(lam < 0) or np.any(lam > lm):
        raise ScienceBatch3Error("rate_fn must return finite 0 <= λ(t) <= rate_max for each candidate")
    return cand[rng.random(n) < lam / lm]


# --------------------------------------------------------------------------- QR02
def lyapunov_exponent_1d(f: Callable[[float], float], df: Callable[[float], float], x0: float, *, n: int = 20000, burn: int = 1000) -> float:
    """Largest Lyapunov exponent of a 1-D map: λ = lim (1/n) Σ log|f'(x_t)|."""
    x = float(x0)
    if not math.isfinite(x):
        raise ScienceBatch3Error("x0 must be finite")
    def advance(current):
        state = float(f(current))
        if not math.isfinite(state):
            raise ScienceBatch3Error("map produced non-finite state")
        return state

    n = require_int("n", n)
    for _ in range(require_int("burn", burn, 0)):
        x = advance(x)

    def log_slopes():
        nonlocal x
        for _ in range(n):
            d = abs(float(df(x)))
            if not math.isfinite(d):
                raise ScienceBatch3Error("map derivative must be finite")
            yield math.log(d) if d > 0 else -math.inf
            x = advance(x)

    return math.fsum(log_slopes()) / n


# --------------------------------------------------------------------------- QR03
def _normalized_probability_atoms(values, name):
    if np.any(values < 0) or np.any(values > 1):
        raise ScienceBatch3Error(f"{name} must have probability atoms in [0, 1]")
    norm = math.fsum(values.flat)
    if abs(norm - 1) > 1e-9:
        raise ScienceBatch3Error(f"{name} probability mass must be within 1e-9 of one")
    return values / norm


def _pvec(p, name):
    return _normalized_probability_atoms(as_vector(p, name), name)


def information_measures(p: ArrayLike, q: ArrayLike) -> dict[str, float]:
    """Shannon entropy H(p), cross-entropy H(p,q), KL(p||q) and Jensen–Shannon
    divergence (natural logs; Cover & Thomas 2006)."""
    p, q = _pvec(p, "p"), _pvec(q, "q")
    if p.size != q.size:
        raise ScienceBatch3Error("p and q must have equal length")
    nz = p > 0
    lp = np.log(p[nz])
    H = float(-np.sum(p[nz] * lp))
    if np.any(q[nz] == 0):
        kl, ce = math.inf, math.inf
    else:
        lq = np.log(q[nz])
        kl = float(np.sum(p[nz] * (lp - lq)))
        ce = float(-np.sum(p[nz] * lq))
    # A positive subnormal coordinate can disappear in the explicitly halved
    # mixture. Work on the log mixture and do not form p/q.
    high = np.maximum(p, q)
    present = high > 0
    logm = np.zeros_like(high)
    logm[present] = np.log(high[present]) + (np.log1p(
        np.minimum(p[present], q[present]) / high[present]) - math.log(2.0))
    def half_kl(a):
        z = a > 0
        return float(np.sum(a[z] * ((np.log(a[z]) - logm[z]) * 0.5)))
    return {"entropy": H, "cross_entropy": ce, "kl": kl, "js": half_kl(p) + half_kl(q)}


def mutual_information(joint: ArrayLike) -> float:
    """I(X;Y) = Σ p(x,y) log[p(x,y)/(p(x)p(y))] from a joint probability table."""
    J = _normalized_probability_atoms(as_matrix(joint, "joint"), "joint")
    px, py = J.sum(axis=1, keepdims=True), J.sum(axis=0, keepdims=True)
    nz = J > 0
    rows, cols = np.nonzero(nz)
    return float(np.sum(J[nz] * (np.log(J[nz]) - np.log(px[rows, 0]) - np.log(py[0, cols]))))


# --------------------------------------------------------------------------- QR04
def max_entropy_count_distribution(mean: float, support_max: int) -> dict[str, Any]:
    """Maximum-entropy distribution on {0..N} with a fixed mean (Jaynes 1957):
    p_k ∝ exp(−θk), θ solved so that Σ k p_k = mean."""
    N = require_int("support_max", support_max)
    m = float(mean)
    if not (0 < m < N):
        raise ScienceBatch3Error("mean must lie strictly inside (0, support_max)")
    if N == 1:
        return {"theta": math.log1p(-m) - math.log(m), "pmf": np.asarray([1.0-m, m]),
                "entropy": -m * math.log(m) - (1.0-m) * math.log1p(-m)}
    k = np.arange(N + 1)

    reflect = m > N / 2
    low_mean = N - m if reflect else m

    def weights(theta):
        with np.errstate(under="ignore"):
            return np.exp(-theta * k)

    def mean_of(theta):
        w = weights(theta)
        return float((k * w).sum() / w.sum())

    midpoint = N / 2
    distance = abs(m - midpoint)
    if 0.0 < distance <= midpoint / 128:
        # E_uniform[k - midpoint] = 0. Subtract the uniform contribution
        # term by term, rather than subtracting two rounded means.
        centered = k - midpoint
        variance = N * (N + 2) / 12
        scale = distance / variance

        def relative_residual(ratio):
            z = -(ratio * scale) * centered
            denominator = float(np.exp(z).sum())
            shifted = -float((centered * np.expm1(z)).sum())
            return (shifted / denominator) / distance - 1.0

        # On [0, 2*scale], |theta * centered| < 3/64, so each normalized
        # weight is >= exp(-3/32) times its uniform value. The tilted
        # variance (derivative of the mean shift) thus exceeds half the
        # uniform variance, bracketing the root before ratio=2.
        theta = scale * optimize.brentq(relative_residual, 0.0, 2.0, xtol=1e-14)
    else:
        theta = optimize.brentq(lambda t: mean_of(t) - low_mean, 0.0, 800.0, xtol=1e-14)
    w = weights(theta)
    p = w / w.sum()
    return {"theta": float(-theta if reflect else theta), "pmf": p[::-1].copy() if reflect else p,
            "entropy": float(-np.sum(p[p > 0] * np.log(p[p > 0])))}


# --------------------------------------------------------------------------- QR05
def hawkes_exp_intensity(t: float, times: ArrayLike, mu: float, alpha: float, beta: float) -> float:
    """λ(t) = μ + Σ_{t_i<t} α e^{−β(t−t_i)} (Hawkes 1971)."""
    ts = as_vector(times, "times", allow_empty=True)
    past = ts[ts < t]
    return float(mu + alpha * np.sum(np.exp(-beta * (t - past))))


def hawkes_exp_loglik(times: ArrayLike, horizon: float, mu: float, alpha: float, beta: float) -> float:
    """Exact log-likelihood of an exponential-kernel Hawkes process on [0,T]
    using Ozaki's O(n) recursion A_i = e^{−β(t_i−t_{i−1})}(1 + A_{i−1})."""
    ts = as_vector(times, "times", allow_empty=True)
    T = require_positive("horizon", horizon)
    mu = require_positive("mu", mu)
    alpha = require_positive("alpha", alpha, strict=False)
    beta = require_positive("beta", beta)
    if ts.size and (np.any(ts[1:] <= ts[:-1]) or ts[0] < 0 or ts[-1] > T):
        raise ScienceBatch3Error("times must be strictly increasing within [0, horizon]")
    logmu = math.log(mu)
    logalpha = math.log(alpha) if alpha else -math.inf
    log_a = -math.inf
    ll = 0.0
    for i, t in enumerate(ts):
        if i > 0:
            log_a = float(np.logaddexp(0.0, log_a)) - beta * float(t - ts[i - 1])
        ll += float(np.logaddexp(logmu, logalpha + log_a))

    def integral(gap):
        z = beta * gap
        # (1-exp(-βs))/β = s[−expm1(−βs)/(βs)] with continuous limit at zero.
        if z <= 1:
            return alpha * (gap * (-math.expm1(-z) / z if z > 0 else 1.0))
        return alpha * (-math.expm1(-z) / beta)

    try:
        comp = math.fsum(chain((mu * T,), (integral(T - float(t)) for t in ts))) if alpha else mu * T
    except OverflowError as exc:
        raise ScienceBatch3Error("Hawkes compensator not representable") from exc
    if not math.isfinite(comp) or not math.isfinite(ll - comp):
        raise ScienceBatch3Error("Hawkes likelihood not representable")
    return ll - comp


def hawkes_exp_fit(times: ArrayLike, horizon: float) -> dict[str, float]:
    """MLE of (μ, α, β) under stationarity α/β < 1 (L-BFGS on log-parameters)."""
    ts = as_vector(times, "times", allow_empty=True)
    if ts.size < 2:
        raise ScienceBatch3Error("need at least 2 events to fit a Hawkes process")
    require_positive("horizon", horizon)

    def nll(z):
        mu, a, b = np.exp(z)
        if a / b >= 1:
            return 1e12
        return -hawkes_exp_loglik(ts, horizon, mu, a, b)

    z0 = np.log([max(ts.size, 1) / horizon * 0.5, 0.5, 1.0])
    res = optimize.minimize(nll, z0, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 4000})
    mu, a, b = np.exp(res.x)
    return {"mu": float(mu), "alpha": float(a), "beta": float(b), "loglik": float(-res.fun), "branching_ratio": float(a / b)}


def _qr_real_array(value, name):
    """Reject complex inputs, including NumPy scalar values in object arrays."""
    raw = np.asarray(value)
    if np.iscomplexobj(raw) or (raw.dtype.kind == "O"
                                and any(np.iscomplexobj(item) for item in raw.flat)):
        raise ScienceBatch3Error(f"{name} must be real")
    return raw


def _qr_real_scalar(value, name):
    raw = _qr_real_array(value, name)
    if raw.ndim != 0:
        raise ScienceBatch3Error(f"{name} must be a real scalar")
    try:
        return float(raw.item())
    except (ValueError, OverflowError, TypeError):
        raise ScienceBatch3Error(f"{name} must be a real scalar") from None


# --------------------------------------------------------------------------- QR06
def cox_gamma_poisson_pmf(k: ArrayLike, shape: float, rate: float, exposure: float = 1.0) -> NDArray[np.floating]:
    """Gamma(shape, rate) per unit time mixed with Poisson(Λ * exposure).

    Greenwood & Yule (1920); compute both log odds without summing rate and
    exposure, with floating-point tail underflow allowed to return zero.
    """
    raw = _qr_real_array(k, "k")
    a = require_positive("shape", _qr_real_scalar(shape, "shape"))
    b = require_positive("rate", _qr_real_scalar(rate, "rate"))
    t = require_positive("exposure", _qr_real_scalar(exposure, "exposure"))
    if raw.dtype.kind not in "iuf":
        raise ScienceBatch3Error("k must be non-negative integers")
    kk = raw.astype(float)
    if np.any(~np.isfinite(kk)) or np.any(kk < 0) or np.any(kk != np.floor(kk)):
        raise ScienceBatch3Error("k must be finite non-negative integers")
    # log(p), log(1-p), computed without subtraction of nearby probabilities.
    if b >= t:
        lp = -math.log1p(t / b)
        lq = math.log(t) - math.log(b) + lp
    else:
        lq = -math.log1p(b / t)
        lp = math.log(b) - math.log(t) + lq
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        # 1 / ((a+k) B(a,k+1)) equals Gamma(a+k)/(Gamma(a) Gamma(k+1)).
        log_choose = np.where(kk == 0, 0.0, -special.betaln(a, kk + 1) - np.log(a + kk))
        logp = log_choose + a * lp + kk * lq
        if np.any(np.isnan(logp)) or np.any(logp > 1e-10):
            raise ScienceBatch3Error("mixed count probability not numerically representable")
        return np.exp(np.minimum(logp, 0.0))


# --------------------------------------------------------------------------- QR07
def _hmm_check(pi, A, B, obs):
    pi_raw, A_raw, B_raw = (_qr_real_array(x, name) for name, x in (("pi", pi), ("A", A), ("B", B)))
    if pi_raw.ndim != 1 or A_raw.ndim != 2 or B_raw.ndim != 2:
        raise ScienceBatch3Error("invalid HMM dimensions")
    pi, A, B = as_vector(pi_raw, "pi"), as_matrix(A_raw, "A"), as_matrix(B_raw, "B")
    o = _qr_real_array(obs, "observations")
    S = pi.size
    if (A.shape != (S, S) or B.shape[0] != S or B.shape[1] == 0
            or any(np.any(a < 0) or np.any(a > 1) for a in (pi, A, B))
            or abs(pi.sum() - 1) > 1e-9 or np.any(np.abs(A.sum(1) - 1) > 1e-9)
            or np.any(np.abs(B.sum(1) - 1) > 1e-9) or o.ndim != 1 or o.size == 0
            or o.dtype.kind not in "iuf" or np.any(~np.isfinite(o)) or np.any(o < 0)
            or np.any(o >= B.shape[1]) or np.any(o != np.floor(o))):
        raise ScienceBatch3Error("invalid HMM parameters or observations")
    # Accept stochastic rows rounded within 1e-9, but use normalized
    # distributions, not the input masses as unnormalized Markov weights.
    return (pi / pi.sum(), A / A.sum(axis=1, keepdims=True),
            B / B.sum(axis=1, keepdims=True), o.astype(int))


def _hmm_logs(pi, A, B, obs):
    pi, A, B, o = _hmm_check(pi, A, B, obs)
    with np.errstate(divide="ignore"):
        return np.log(pi), np.log(A), np.log(B), o


def hmm_forward_backward(pi: ArrayLike, A: ArrayLike, B: ArrayLike, obs: Sequence[int]) -> dict[str, Any]:
    """Log-domain forward–backward (Rabiner 1989).

    Stochastic distributions rounded within 1e-9 are normalized first.
    Smoothed posterior at time t conditions on the entire supplied sequence;
    it is not a PRE-MATCH prediction or a point-in-time filtered feature.
    """
    lp, lA, lB, o = _hmm_logs(pi, A, B, obs)
    T, S = o.size, lp.size
    alpha = np.empty((T, S))
    alpha[0] = lp + lB[:, o[0]]
    for t in range(1, T):
        alpha[t] = special.logsumexp(alpha[t - 1, :, None] + lA, axis=0) + lB[:, o[t]]
    loglik = float(special.logsumexp(alpha[-1]))
    if not math.isfinite(loglik):
        raise ScienceBatch3Error("impossible HMM observation sequence")
    beta = np.zeros((T, S))
    for t in range(T - 2, -1, -1):
        beta[t] = special.logsumexp(lA + (lB[:, o[t + 1]] + beta[t + 1])[None, :], axis=1)
    gamma = alpha + beta
    gamma -= special.logsumexp(gamma, axis=1, keepdims=True)
    with np.errstate(under="ignore"):
        posterior = np.exp(gamma)
    return {"loglik": min(loglik, 0.0), "posterior": posterior}


def hmm_viterbi(pi: ArrayLike, A: ArrayLike, B: ArrayLike, obs: Sequence[int]) -> dict[str, Any]:
    """Most likely state path (Viterbi 1967), conditioned on the full sequence."""
    lp, lA, lB, o = _hmm_logs(pi, A, B, obs)
    T, S = o.size, lp.size
    d = lp + lB[:, o[0]]
    bp = np.zeros((T, S), int)
    for t in range(1, T):
        sc = d[:, None] + lA
        bp[t] = np.argmax(sc, axis=0)
        d = sc[bp[t], np.arange(S)] + lB[:, o[t]]
    log_prob = float(np.max(d))
    if not math.isfinite(log_prob):
        raise ScienceBatch3Error("impossible HMM observation sequence")
    path = [int(np.argmax(d))]
    for t in range(T - 1, 0, -1):
        path.append(int(bp[t, path[-1]]))
    return {"path": path[::-1], "log_prob": log_prob}


# --------------------------------------------------------------------------- QR08
def bootstrap_particle_filter(y: ArrayLike, *, a: float, q: float, r: float, m0: float, p0: float, n_particles: int = 2000,
                              seed: int = 0) -> dict[str, NDArray | float]:
    """Bootstrap particle filter (Gordon, Salmond & Smith 1993) for the
    state-space model x_t = a x_{t−1} + N(0,q), y_t = x_t + N(0,r);
    multinomial resampling every step. Returns filtered means/variances and
    the log-likelihood estimate; fails closed when all weights collapse.
    """
    yv = as_vector(_qr_real_array(y, "y"), "y")
    a, m0 = _qr_real_scalar(a, "a"), _qr_real_scalar(m0, "m0")
    if not math.isfinite(a) or not math.isfinite(m0):
        raise ScienceBatch3Error("a and m0 must be finite")
    q, r, p0 = (require_positive(name, _qr_real_scalar(value, name))
                for name, value in (("q", q), ("r", r), ("p0", p0)))
    _qr_real_array(n_particles, "n_particles")
    _qr_real_array(seed, "seed")
    N = require_int("n_particles", n_particles)
    rng = np.random.default_rng(seed)
    norm = 0.5 * (math.log(2 * math.pi) + math.log(r))
    scale = math.sqrt(r)
    means, vars_, ll = [], [], 0.0
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        x = rng.normal(m0, math.sqrt(p0), N)
        for yt in yv:
            x = a * x + rng.normal(0, math.sqrt(q), N)
            if not np.all(np.isfinite(x)):
                raise ScienceBatch3Error("particle state not numerically representable")
            residual = yt - x
            z = residual / scale
            # Only when subtraction overflowed, rescale before subtracting.
            wide = ~np.isfinite(residual)
            if np.any(wide):
                z[wide] = yt / scale - x[wide] / scale
            lw = -0.5 * z * z - norm
            if np.any(np.isnan(lw)) or not np.isfinite(lw).any():
                raise ScienceBatch3Error("particle likelihood collapsed")
            peak = float(np.max(lw))
            w = np.exp(lw - peak)
            ll += peak + math.log(float(w.mean()))
            w /= w.sum()
            pos = w > 0
            mean = float(w[pos] @ x[pos])
            weighted_deltas = np.sqrt(w[pos]) * (x[pos] - mean)
            var = float(weighted_deltas @ weighted_deltas)
            if not all(math.isfinite(value) for value in (ll, mean, var)):
                raise ScienceBatch3Error("particle summary not numerically representable")
            means.append(mean)
            vars_.append(var)
            x = x[rng.choice(N, N, p=w)]
    return {"mean": np.array(means), "var": np.array(vars_), "loglik": ll}


# --------------------------------------------------------------------------- QR09 / QR10 targets
def _poisson_gamma_logpost(lam: NDArray, counts: NDArray, exposure: float, a0: float, b0: float) -> NDArray:
    lam = np.asarray(lam, float)
    out = np.full(lam.shape, -np.inf)
    ok = lam > 0
    S = counts.sum()
    out[ok] = (a0 - 1 + S) * np.log(lam[ok]) - (b0 + exposure * counts.size) * lam[ok]
    return out


def _qr_poisson_inputs(counts, a0, b0):
    c = as_vector(_qr_real_array(counts, "counts"), "counts")
    if np.any(c < 0) or np.any(c != np.floor(c)):
        raise ScienceBatch3Error("counts must be non-negative integers")
    a0 = require_positive("a0", _qr_real_scalar(a0, "a0"))
    b0 = require_positive("b0", _qr_real_scalar(b0, "b0"))
    try:
        total = math.fsum(c)
    except OverflowError:
        raise ScienceBatch3Error("total count not representable") from None
    if not math.isfinite(a0 + total) or not math.isfinite(b0 + c.size):
        raise ScienceBatch3Error("Gamma posterior parameters not representable")
    return total, c.size, a0, b0


def _qr_positive_summary(draws, *, ddof):
    """Compute moments at unit scale so tiny or huge draws need not be squared."""
    scale = float(np.max(draws))
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        scaled = draws / scale
        return float(scaled.mean()) * scale, float(scaled.std(ddof=ddof)) * scale


def smc_tempered_poisson_rate(counts: ArrayLike, *, a0: float = 2.0, b0: float = 1.0, n_particles: int = 4000,
                              n_temps: int = 20, seed: int = 0) -> dict[str, float]:
    """Tempered SMC (Del Moral, Doucet & Jasra 2006), Gamma shape/rate prior.

    Unit exposure per count. The evidence is for the likelihood kernel
    λ**sum(counts) * exp(-len(counts)*λ): it omits the count factorials.
    """
    S, n, a0, b0 = _qr_poisson_inputs(counts, a0, b0)
    _qr_real_array(n_particles, "n_particles")
    _qr_real_array(n_temps, "n_temps")
    _qr_real_array(seed, "seed")
    N = require_int("n_particles", n_particles, 2)
    K = require_int("n_temps", n_temps)
    rng = np.random.default_rng(seed)
    scale = 1 / b0
    if not math.isfinite(scale):
        raise ScienceBatch3Error("Gamma prior scale not representable")
    phis = np.linspace(0, 1, K + 1)
    logZ = 0.0
    with np.errstate(over="ignore", under="ignore", divide="ignore", invalid="ignore"):
        x = rng.gamma(a0, scale, N)
        if not np.all(np.isfinite(x) & (x > 0)):
            raise ScienceBatch3Error("Gamma prior draws not representable")
        for k in range(1, phis.size):
            dphi = phis[k] - phis[k - 1]
            lw = dphi * (S * np.log(x) - n * x)
            if np.isnan(lw).any() or np.isposinf(lw).any() or not np.isfinite(lw).any():
                raise ScienceBatch3Error("tempered weights not representable")
            peak = float(lw.max())
            w = np.exp(lw - peak)
            logZ += peak + math.log(float(w.mean()))
            x = x[rng.choice(N, N, p=w / w.sum())]
            _, spread = _qr_positive_summary(x, ddof=0)
            step = 2.38 * spread + 1e-12
            if not math.isfinite(step):
                raise ScienceBatch3Error("SMC proposal scale not representable")
            shape_minus_one = a0 + phis[k] * S - 1
            rate = b0 + phis[k] * n

            def lt(v):
                ok = (v > 0) & np.isfinite(v)
                logp = np.full(v.shape, -np.inf)
                values = shape_minus_one * np.log(v[ok]) - rate * v[ok]
                logp[ok] = np.where(np.isfinite(values), values, -np.inf)
                return logp

            for _ in range(3):
                cur = lt(x)
                if not np.all(np.isfinite(cur)):
                    raise ScienceBatch3Error("tempered current state not representable")
                prop = x + rng.normal(0, step, N)
                acc = np.log(rng.random(N)) < lt(prop) - cur
                x = np.where(acc, prop, x)
        mean, sd = _qr_positive_summary(x, ddof=1)
    if not all(math.isfinite(value) for value in (mean, sd, logZ)):
        raise ScienceBatch3Error("SMC summary not representable")
    return {"posterior_mean": mean, "posterior_sd": sd, "log_evidence_rel": logZ}


def metropolis_poisson_rate(counts: ArrayLike, *, a0: float = 2.0, b0: float = 1.0, n_iter: int = 20000, burn: int = 2000,
                            step: float = 0.2, seed: int = 0) -> dict[str, Any]:
    """RW Metropolis on log λ, including the Jacobian of the log transform."""
    S, n, a0, b0 = _qr_poisson_inputs(counts, a0, b0)
    step = require_positive("step", _qr_real_scalar(step, "step"))
    for name, value in (("burn", burn), ("n_iter", n_iter), ("seed", seed)):
        _qr_real_array(value, name)
    burn, n_iter = require_int("burn", burn, 0), require_int("n_iter", n_iter)
    if burn >= n_iter - 1:
        raise ScienceBatch3Error("burn must leave at least 2 retained draws")
    rng = np.random.default_rng(seed)
    shape, rate = a0 + S, b0 + n

    def lt(z):
        if not math.isfinite(z):
            return -math.inf
        try:
            lam = math.exp(z)
        except OverflowError:
            return -math.inf
        if lam == 0:
            return -math.inf
        value = shape * z - rate * lam
        return value if math.isfinite(value) else -math.inf

    z = math.log(max(S / n, 0.1))
    cur = lt(z)
    if not math.isfinite(cur):
        raise ScienceBatch3Error("Metropolis initial target not representable")
    draws, acc = [], 0
    for i in range(n_iter):
        zp = z + float(rng.normal(0, step))
        lp = lt(zp)
        u = float(rng.random())
        if math.isfinite(lp) and (u == 0 or math.log(u) < lp - cur):
            z, cur = zp, lp
            acc += 1
        if i >= burn:
            draws.append(math.exp(z))
    d = np.array(draws)
    mean, sd = _qr_positive_summary(d, ddof=1)
    if not math.isfinite(mean) or not math.isfinite(sd):
        raise ScienceBatch3Error("Metropolis summary not representable")
    return {"posterior_mean": mean, "posterior_sd": sd, "acceptance": acc / n_iter, "draws": d}


# --------------------------------------------------------------------------- QR11
def cavi_normal_gamma(x: ArrayLike, *, mu0: float = 0.0, lambda0: float = 1.0, a0: float = 1.0, b0: float = 1.0,
                      max_iter: int = 500, tol: float = 1e-12) -> dict[str, float]:
    """Mean-field Normal-Gamma CAVI; tol is a relative precision tolerance.

    x_i ~ N(μ, τ⁻¹), μ|τ ~ N(μ0, (λ0 τ)⁻¹), τ ~ Gamma(a0,b0).
    The iterate must converge to the analytic factor fixed point within the
    iteration budget. Otherwise no converged factors are returned.
    """
    xv = as_vector(_qr_real_array(x, "x"), "x")
    if xv.size < 2:
        raise ScienceBatch3Error("need at least 2 observations")
    mu0 = _qr_real_scalar(mu0, "mu0")
    if not math.isfinite(mu0):
        raise ScienceBatch3Error("mu0 must be finite")
    lambda0, a0, b0, tol = (require_positive(name, _qr_real_scalar(value, name))
                           for name, value in (("lambda0", lambda0), ("a0", a0), ("b0", b0), ("tol", tol)))
    if tol >= 1:
        raise ScienceBatch3Error("tol must be a relative tolerance below one")
    _qr_real_array(max_iter, "max_iter")
    iterations = require_int("max_iter", max_iter)
    n = xv.size
    kappa = lambda0 + n
    exact_shape = a0 + n / 2
    shape = exact_shape + 0.5
    # Compute data location independently of the prior. Exact binary-rational
    # scalar aggregation preserves both a small mean beside a remote prior
    # and residuals under a large common shift; no squared raw observations.
    datum_mean = sum(Fraction(float(item)) for item in xv) / n
    prior_mean, prior_weight = Fraction(mu0), Fraction(lambda0)
    full_weight = prior_weight + n
    try:
        mu = float((n * datum_mean + prior_weight * prior_mean) / full_weight)
        anchor = float(xv[0])
        offset = float(datum_mean - Fraction(anchor))
        with np.errstate(over="ignore", invalid="ignore", under="ignore"):
            centered = (xv - anchor) - offset
            if not np.isfinite(centered).all():
                raise ScienceBatch3Error("centered normal-gamma data not representable")
            amplitude = float(np.max(np.abs(centered)))
            data_sq = Fraction(0)
            if amplitude > 0:
                unit_sq = math.fsum((centered / amplitude) ** 2)
                data_sq = Fraction(amplitude) ** 2 * Fraction(unit_sq)
        # Keep the prior weight exact until multiplication by its offset
        # squared, so a tiny prior need not underflow before a large gap.
        prior_sq = prior_weight * n / full_weight * (datum_mean - prior_mean) ** 2
        rate = float(Fraction(b0) + (data_sq + prior_sq) / 2)
    except OverflowError:
        raise ScienceBatch3Error("normal-gamma rate or location not representable") from None
    fixed = exact_shape / rate
    initial = a0 / b0
    if not all(math.isfinite(v) and v > 0 for v in (kappa, shape, rate, fixed, initial)):
        raise ScienceBatch3Error("normal-gamma parameters not representable")
    ratio = initial / fixed
    if not math.isfinite(ratio) or ratio <= 0:
        raise ScienceBatch3Error("normal-gamma initial precision ratio not representable")
    # Dimensionless CAVI avoids large/small absolute convergence errors:
    # Etau_next / Etau_fixed = shape / (exact_shape + 1/(2*ratio)).
    for _ in range(iterations):
        ratio = shape / (exact_shape + 0.5 / ratio)
        if ratio <= 0 or not math.isfinite(ratio):
            raise ScienceBatch3Error("normal-gamma precision iteration not representable")
        if abs(ratio - 1) <= tol:
            break
    else:
        raise ScienceBatch3Error("normal-gamma CAVI did not converge within max_iter")
    # Report the exact factors once the computed iterates have
    # reached the fixed point within the caller's requested tolerance.
    precision = kappa * fixed
    rate_factor = shape / fixed
    if not math.isfinite(mu) or not all(math.isfinite(v) and v > 0 for v in (precision, rate_factor)):
        raise ScienceBatch3Error("normal-gamma factors not representable")
    return {"mu_mean": mu, "mu_precision": precision, "tau_shape": shape,
            "tau_rate": rate_factor, "tau_mean": fixed}


# --------------------------------------------------------------------------- QR12
def gp_fit_hyperparameters(times: ArrayLike, values: ArrayLike, *, init: tuple[float, float, float] = (1.0, 30.0, 0.5)) -> dict[str, float]:
    """Local Type-II ML candidate for the RBF GP, not a global optimum."""
    t, y = _qr_input_vector(times, "times"), _qr_input_vector(values, "values")
    if t.size != y.size or t.size < 3:
        raise ScienceBatch3Error("times and values must have the same length >= 3")
    initial = _qr_input_vector(init, "init")
    if initial.size != 3 or np.any(initial <= 0):
        raise ScienceBatch3Error("init must be three positive finite numbers")
    lo, hi = -12.0, 12.0
    bounds = [(lo, hi)] * 3
    with np.errstate(over="ignore", invalid="ignore"):
        residual = y - y[0]
    if not np.isfinite(residual).all():
        raise ScienceBatch3Error("GP observations not numerically representable")
    try:
        prior = math.fsum(float(item) / residual.size for item in residual)
    except OverflowError:
        raise ScienceBatch3Error("GP observation mean not numerically representable") from None

    def nlml(z, *, check_condition=False):
        z = np.asarray(z)
        if z.shape != (3,) or not np.isfinite(z).all() or np.any((z < lo) | (z > hi)):
            return math.inf
        variance, length, noise = np.exp(z)
        try:
            with np.errstate(over="ignore", under="ignore", invalid="ignore"):
                lml = gaussian_process_team_strength(
                    t, residual, t[:1], variance=variance, length_scale=length,
                    noise=noise, prior_mean=prior)["log_marginal_likelihood"]
                if check_condition:
                    from futodds.science.player_models import rbf_kernel

                    cov = rbf_kernel(t, t, variance=variance, length_scale=length)
                    cov.flat[::t.size + 1] += noise ** 2
                    condition = float(np.linalg.cond(cov))
                    if not math.isfinite(condition) or condition > 1e12:
                        return math.inf
        except (np.linalg.LinAlgError, ScienceBatch3Error):
            return math.inf
        return float(-lml) if math.isfinite(lml) else math.inf

    z0 = np.clip(np.log(initial), lo, hi)
    if not math.isfinite(nlml(z0)):
        raise ScienceBatch3Error("initial GP objective not numerically representable")
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        primary = optimize.minimize(nlml, z0, method="L-BFGS-B", bounds=bounds)
        start = primary.x if primary.success and math.isfinite(nlml(primary.x)) else z0
        secondary = optimize.minimize(nlml, start, method="Nelder-Mead", bounds=bounds,
                                      options={"maxiter": 3000, "xatol": 1e-8, "fatol": 1e-10})
    checked = [(nlml(result.x, check_condition=True), result.x)
               for result in (primary, secondary) if result.success]
    finite = [(loss, z) for loss, z in checked if math.isfinite(loss)]
    if not finite:
        raise ScienceBatch3Error("no successful numerically stable GP fit")
    score, selected = min(finite, key=lambda fit: fit[0])
    if score > nlml(z0) + 1e-8:
        raise ScienceBatch3Error("GP optimizer did not improve the starting objective")
    v, l, s = np.exp(selected)
    return {"variance": float(v), "length_scale": float(l), "noise": float(s),
            "log_marginal_likelihood": -score}


# --------------------------------------------------------------------------- QR13
def _qr_gpd_negative_loglik(unit_excess, shape, log_scale):
    """Negative log likelihood on scaled positive excesses, with strict support."""
    sigma = math.exp(log_scale)
    with np.errstate(over="ignore", under="ignore", invalid="ignore", divide="ignore"):
        q = unit_excess / sigma
        if not np.isfinite(q).all():
            return math.inf
        if shape == 0:
            terms = q
        else:
            u = shape * q
            if not np.isfinite(u).all() or np.any(u <= -1):
                return math.inf
            log = np.log1p(u)
            ratio = np.divide(log, u, out=np.ones_like(u), where=u != 0)
            terms = log + q * ratio
    if not np.isfinite(terms).all():
        return math.inf
    try:
        return math.fsum(terms) + unit_excess.size * log_scale
    except OverflowError:
        return math.inf


def gpd_peaks_over_threshold_fit(x: ArrayLike, threshold: float) -> dict[str, float]:
    """Bounded local GPD fit on strict exceedances, without global-optimum claims."""
    xv = _qr_input_vector(x, "x")
    threshold = _qr_real_scalar(threshold, "threshold")
    if not math.isfinite(threshold):
        raise ScienceBatch3Error("threshold must be finite")
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        y = xv[xv > threshold] - threshold
    if y.size < 10:
        raise ScienceBatch3Error("need at least 10 exceedances")
    if not np.isfinite(y).all() or np.any(y <= 0) or y.min() == y.max():
        raise ScienceBatch3Error("excesses must be representable, positive and nonconstant")
    scale = float(y.max())
    with np.errstate(under="ignore"):
        unit = y / scale
    if np.any(unit == 0):
        raise ScienceBatch3Error("excess scale range not representable")
    anchor = math.log(float(unit.mean()))
    lo, hi = -0.49, 5.0
    scale_lo, scale_hi = anchor - 20, anchor + 20
    bounds = [(lo, hi), (scale_lo, scale_hi)]

    def nll(z):
        shape, ls = z
        if not (lo <= shape <= hi and scale_lo <= ls <= scale_hi):
            return math.inf
        return _qr_gpd_negative_loglik(unit, shape, ls)

    checked = []
    for shape_start in (0.0, 0.1):
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            result = optimize.minimize(nll, [shape_start, anchor], method="Nelder-Mead", bounds=bounds,
                                       options={"xatol": 1e-9, "fatol": 1e-10, "maxiter": 5000})
        if result.success and math.isfinite(nll(result.x)):
            checked.append((nll(result.x), result.x))
    if not checked:
        raise ScienceBatch3Error("no successful finite GPD fit")
    best_loss, (xi, ls) = min(checked, key=lambda fit: fit[0])
    if best_loss > min(nll([0.0, anchor]), nll([0.1, anchor])) + 1e-8:
        raise ScienceBatch3Error("GPD optimizer did not improve the starting objective")
    if not lo + 1e-8 < xi < hi - 1e-8 or not scale_lo + 1e-8 < ls < scale_hi - 1e-8:
        raise ScienceBatch3Error("GPD fit attained a numerical search boundary")
    sigma = scale * math.exp(ls)
    if not math.isfinite(sigma) or sigma <= 0:
        raise ScienceBatch3Error("GPD scale not representable")
    if xi < 0 and Fraction(sigma) + Fraction(float(xi)) * Fraction(scale) <= 0:
        raise ScienceBatch3Error("returned GPD scale and shape violate strict endpoint support")
    rounded_loss = _qr_gpd_negative_loglik(unit, xi, math.log(sigma / scale))
    # A heavily quantized subnormal scale can invalidate an otherwise
    # successful fit in normalized units. Do not report its old likelihood.
    if not math.isfinite(rounded_loss) or abs(rounded_loss - best_loss) > 1e-8 * y.size:
        raise ScienceBatch3Error("GPD scale rounding changes the fitted likelihood")
    loglik = -rounded_loss - y.size * math.log(scale)
    if not math.isfinite(loglik):
        raise ScienceBatch3Error("GPD likelihood not representable")
    return {"xi": float(xi), "sigma": sigma, "n_exceed": int(y.size), "loglik": loglik,
            "exceedance_rate": float(y.size / xv.size)}


# --------------------------------------------------------------------------- QR14
def _qr_input_vector(value, name):
    raw = _qr_real_array(value, name)
    if raw.ndim != 1:
        raise ScienceBatch3Error(f"{name} must be a one-dimensional vector")
    return as_vector(raw, name)


def _qr_fraction_sum(terms):
    """Balanced reduction keeps growing unrelated denominators out of a serial loop."""
    level = list(terms)
    if not level:
        return Fraction(0)
    while len(level) > 1:
        pair = iter(level)
        next_level = [a + b for a, b in zip(pair, pair)]
        if len(level) % 2:
            next_level.append(level[-1])
        level = next_level
    return level[0]


def _qr_hajek_exact_mean(y, denominators):
    """Compute each arm's weighted mean without rounding before differencing."""
    weights = [1 / p for p in denominators]
    numerator = _qr_fraction_sum(w * Fraction(float(outcome))
                                 for w, outcome in zip(weights, y, strict=True))
    return numerator / _qr_fraction_sum(weights)


def ipw_average_treatment_effect(y: ArrayLike, treated: ArrayLike, propensity: ArrayLike, *, mu1: ArrayLike | None = None,
                                 mu0: ArrayLike | None = None, clip: float = 1e-3) -> dict[str, float]:
    """Hájek ATE and optional AIPW score for supplied pointwise nuisance models.

    Requires positivity and both observed treatment groups. Neither clipping
    nor this calculation verifies identification assumptions or nuisance fit.
    """
    yv, tr, e = (_qr_input_vector(v, name) for name, v in
                 (("y", y), ("treated", treated), ("propensity", propensity)))
    if not (yv.size == tr.size == e.size) or np.any((tr != 0) & (tr != 1)):
        raise ScienceBatch3Error("y, treated (0/1) and propensity must align")
    if np.any((e <= 0) | (e >= 1)):
        raise ScienceBatch3Error("propensities must lie in (0, 1)")
    if tr.sum() == 0 or tr.sum() == tr.size:
        raise ScienceBatch3Error("need both treated and control units")
    clip = _qr_real_scalar(clip, "clip")
    if not math.isfinite(clip) or not 0 <= clip < 0.5:
        raise ScienceBatch3Error("clip must be in [0, 0.5)")
    if (mu1 is None) != (mu0 is None):
        raise ScienceBatch3Error("both nuisance outcome vectors are required")
    if mu1 is not None:
        m1, m0 = _qr_input_vector(mu1, "mu1"), _qr_input_vector(mu0, "mu0")
        if m1.size != yv.size or m0.size != yv.size:
            raise ScienceBatch3Error("nuisance outcome vectors must align with y")
    treated_mask = tr == 1
    # Change arms and clamp only after exact conversion. Even a subnormal e
    # can matter when a large outcome multiplies it through (1-e).
    lower = Fraction(clip)
    upper = 1 - lower
    propensity_q = [max(lower, min(upper, Fraction(float(p)))) for p in e]
    prob = [p if assigned else 1 - p for p, assigned in zip(propensity_q, treated_mask, strict=True)]
    try:
        # Keeping both arm means exact prevents large, nearly equal means
        # from rounding to the same value before a small contrast is formed.
        mean1 = _qr_hajek_exact_mean(yv[treated_mask], (p for p, t in zip(prob, treated_mask, strict=True) if t))
        mean0 = _qr_hajek_exact_mean(yv[~treated_mask], (p for p, t in zip(prob, treated_mask, strict=True) if not t))
        out = {"ate_ipw": float(mean1 - mean0)}
        if mu1 is not None:
            def score(obs, assigned, p, q1, q0):
                obs, q1, q0 = (Fraction(float(q)) for q in (obs, q1, q0))
                return q1 - q0 + ((obs - q1) / p if assigned else -(obs - q0) / p)

            psi = [score(*row) for row in zip(yv, treated_mask, prob, m1, m0, strict=True)]
            if max(map(abs, psi)) > Fraction(float(np.finfo(float).max)):
                raise ScienceBatch3Error("AIPW score not representable")
            aipw = float(_qr_fraction_sum(psi) / len(psi))
            location = psi[len(psi) // 2]
            offsets = [point - location for point in psi]
            scale = max(map(abs, offsets))
            se = 0.0
            if scale:
                # Center before rounding each score to preserve uncertainty
                # even if all score values round to the same large float.
                unit = np.fromiter((float(offset / scale) for offset in offsets),
                                   dtype=float, count=len(psi))
                with np.errstate(under="ignore"):
                    se = float(Fraction(float(unit.std(ddof=1)) / math.sqrt(len(psi))) * scale)
            if not math.isfinite(aipw) or not math.isfinite(se):
                raise ScienceBatch3Error("AIPW summary not representable")
            out.update(ate_aipw=aipw, se_aipw=se)
    except OverflowError:
        raise ScienceBatch3Error("treatment effect score not representable") from None
    return out


# --------------------------------------------------------------------------- QR15
def project_to_simplex(v: ArrayLike, z: float = 1.0) -> NDArray[np.floating]:
    """Euclidean projection onto {w ≥ 0, Σw = z} (Duchi et al. 2008, Fig. 1).

    Compute the active set on the supplied binary floating-point inputs using
    exact dyadic arithmetic before rounding each returned component. This does
    not establish convergence of a separate projected-gradient algorithm.
    """
    vector = _qr_input_vector(v, "v")
    z = require_positive("z", _qr_real_scalar(z, "z"))
    mass = Fraction(z)
    values = [Fraction(float(x)) for x in vector]
    center = max(values)
    centered = [x - center for x in values]
    running = Fraction(0)
    threshold = None
    for k, item in enumerate(sorted(centered, reverse=True), start=1):
        running += item
        candidate = (running - mass) / k
        if item <= candidate:
            break
        threshold = candidate
    # At least the maximal element is active since z > 0.
    weights = np.fromiter((float(max(w - threshold, 0)) for w in centered),
                          dtype=float, count=vector.size)
    try:
        summed = math.fsum(weights)
    except OverflowError:
        raise ScienceBatch3Error("simplex projection mass not representable") from None
    if not math.isclose(summed, z, rel_tol=8 * np.finfo(float).eps, abs_tol=0):
        raise ScienceBatch3Error("simplex projection mass not representable")
    return weights


def projected_gradient_simplex(grad_fn: Callable[[NDArray], NDArray], x0: ArrayLike, *, step: float = 0.1, n_iter: int = 2000,
                               tol: float = 1e-12) -> NDArray[np.floating]:
    """Projected gradient descent on the probability simplex."""
    x = project_to_simplex(x0)
    for _ in range(require_int("n_iter", n_iter)):
        nx = project_to_simplex(x - step * np.asarray(grad_fn(x), float))
        if np.max(np.abs(nx - x)) < tol:
            return nx
        x = nx
    return x
