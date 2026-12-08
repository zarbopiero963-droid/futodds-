"""Batch 3B quantitative-research laboratory (QR01-QR15). PRE-MATCH only.

Standard stochastic-process, inference and optimisation routines on
caller-supplied data. Not Futodds vendor formulas; not validated OOS.
"""

from __future__ import annotations

import math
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


# --------------------------------------------------------------------------- QR06
def cox_gamma_poisson_pmf(k: ArrayLike, shape: float, rate: float, exposure: float = 1.0) -> NDArray[np.floating]:
    """Doubly-stochastic (Cox) Poisson count with Λ ~ Gamma(shape, rate) per unit
    time: N(t) ~ NegBin(r=shape, p=rate/(rate+t)) (Cox 1955; Greenwood & Yule 1920)."""
    kk = np.asarray(k, float)
    a = require_positive("shape", shape)
    b = require_positive("rate", rate)
    t = require_positive("exposure", exposure)
    if np.any(kk < 0) or np.any(kk != np.round(kk)):
        raise ScienceBatch3Error("k must be non-negative integers")
    logp = (special.gammaln(kk + a) - special.gammaln(a) - special.gammaln(kk + 1)
            + a * math.log(b / (b + t)) + kk * math.log(t / (b + t)))
    return np.exp(logp)


# --------------------------------------------------------------------------- QR07
def _hmm_check(pi, A, B, obs):
    pi, A, B = as_vector(pi, "pi"), as_matrix(A, "A"), as_matrix(B, "B")
    o = np.asarray(obs, int)
    S = pi.size
    if A.shape != (S, S) or B.shape[0] != S or abs(pi.sum() - 1) > 1e-9 or np.any(np.abs(A.sum(1) - 1) > 1e-9) \
            or np.any(np.abs(B.sum(1) - 1) > 1e-9) or o.ndim != 1 or o.size == 0 or np.any(o < 0) or np.any(o >= B.shape[1]):
        raise ScienceBatch3Error("invalid HMM parameters or observations")
    return pi, A, B, o


def hmm_forward_backward(pi: ArrayLike, A: ArrayLike, B: ArrayLike, obs: Sequence[int]) -> dict[str, Any]:
    """Scaled forward–backward (Rabiner 1989): log-likelihood and smoothed state posteriors."""
    pi, A, B, o = _hmm_check(pi, A, B, obs)
    T, S = o.size, pi.size
    alpha = np.zeros((T, S)); c = np.zeros(T)
    alpha[0] = pi * B[:, o[0]]; c[0] = alpha[0].sum(); alpha[0] /= c[0]
    for t in range(1, T):
        alpha[t] = (alpha[t - 1] @ A) * B[:, o[t]]
        c[t] = alpha[t].sum(); alpha[t] /= c[t]
    beta = np.ones((T, S))
    for t in range(T - 2, -1, -1):
        beta[t] = A @ (B[:, o[t + 1]] * beta[t + 1]) / c[t + 1]
    gamma = alpha * beta
    gamma /= gamma.sum(axis=1, keepdims=True)
    return {"loglik": float(np.log(c).sum()), "posterior": gamma}


def hmm_viterbi(pi: ArrayLike, A: ArrayLike, B: ArrayLike, obs: Sequence[int]) -> dict[str, Any]:
    """Most likely state path (Viterbi 1967) in log space."""
    pi, A, B, o = _hmm_check(pi, A, B, obs)
    with np.errstate(divide="ignore"):
        lA, lB, lp = np.log(A), np.log(B), np.log(pi)
    T, S = o.size, pi.size
    d = lp + lB[:, o[0]]
    bp = np.zeros((T, S), int)
    for t in range(1, T):
        sc = d[:, None] + lA
        bp[t] = np.argmax(sc, axis=0)
        d = sc[bp[t], np.arange(S)] + lB[:, o[t]]
    path = [int(np.argmax(d))]
    for t in range(T - 1, 0, -1):
        path.append(int(bp[t, path[-1]]))
    return {"path": path[::-1], "log_prob": float(np.max(d))}


# --------------------------------------------------------------------------- QR08
def bootstrap_particle_filter(y: ArrayLike, *, a: float, q: float, r: float, m0: float, p0: float, n_particles: int = 2000,
                              seed: int = 0) -> dict[str, NDArray]:
    """Bootstrap particle filter (Gordon, Salmond & Smith 1993) for the
    state-space model x_t = a x_{t−1} + N(0,q), y_t = x_t + N(0,r);
    multinomial resampling every step. Returns filtered means/variances and
    the log-likelihood estimate."""
    yv = as_vector(y, "y")
    for nm, v in (("q", q), ("r", r), ("p0", p0)):
        require_positive(nm, v)
    N = require_int("n_particles", n_particles)
    rng = np.random.default_rng(seed)
    x = rng.normal(m0, math.sqrt(p0), N)
    means, vars_, ll = [], [], 0.0
    for t, yt in enumerate(yv):
        x = a * x + rng.normal(0, math.sqrt(q), N)
        lw = -0.5 * (yt - x) ** 2 / r - 0.5 * math.log(2 * math.pi * r)
        m = lw.max()
        w = np.exp(lw - m)
        ll += m + math.log(w.mean())
        w /= w.sum()
        means.append(float(w @ x)); vars_.append(float(w @ (x - w @ x) ** 2))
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


def smc_tempered_poisson_rate(counts: ArrayLike, *, a0: float = 2.0, b0: float = 1.0, n_particles: int = 4000,
                              n_temps: int = 20, seed: int = 0) -> dict[str, float]:
    """Tempered SMC sampler (Del Moral, Doucet & Jasra 2006) for the rate of
    i.i.d. Poisson counts with a Gamma(a0, b0) prior: prior → posterior through
    likelihood powers φ_0=0<…<φ_K=1 with reweight/resample/RW-MH move."""
    c = as_vector(counts, "counts")
    if np.any(c < 0) or np.any(c != np.round(c)):
        raise ScienceBatch3Error("counts must be non-negative integers")
    a0, b0 = require_positive("a0", a0), require_positive("b0", b0)
    rng = np.random.default_rng(seed)
    N = require_int("n_particles", n_particles)
    x = rng.gamma(a0, 1 / b0, N)
    S, n = c.sum(), c.size
    loglik = lambda v: S * np.log(v) - n * v
    phis = np.linspace(0, 1, require_int("n_temps", n_temps) + 1)
    logZ = 0.0
    for k in range(1, phis.size):
        dphi = phis[k] - phis[k - 1]
        lw = dphi * loglik(x)
        m = lw.max(); w = np.exp(lw - m)
        logZ += m + math.log(w.mean())
        x = x[rng.choice(N, N, p=w / w.sum())]
        step = 2.38 * x.std() + 1e-12
        for _ in range(3):
            prop = x + rng.normal(0, step, N)
            def lt(v):
                with np.errstate(divide="ignore", invalid="ignore"):
                    return np.where(v > 0, (a0 - 1) * np.log(np.abs(v)) - b0 * v + phis[k] * loglik(np.abs(v)), -np.inf)
            acc = np.log(rng.random(N)) < lt(prop) - lt(x)
            x = np.where(acc, prop, x)
    return {"posterior_mean": float(x.mean()), "posterior_sd": float(x.std(ddof=1)), "log_evidence_rel": logZ}


def metropolis_poisson_rate(counts: ArrayLike, *, a0: float = 2.0, b0: float = 1.0, n_iter: int = 20000, burn: int = 2000,
                            step: float = 0.2, seed: int = 0) -> dict[str, Any]:
    """Random-walk Metropolis on log λ (Metropolis et al. 1953; Hastings 1970)
    for the Poisson rate with Gamma(a0,b0) prior; Jacobian of the log transform included."""
    c = as_vector(counts, "counts")
    if np.any(c < 0) or np.any(c != np.round(c)):
        raise ScienceBatch3Error("counts must be non-negative integers")
    require_positive("a0", a0); require_positive("b0", b0); require_positive("step", step)
    if require_int("burn", burn, 0) >= require_int("n_iter", n_iter) - 1:
        raise ScienceBatch3Error("burn must leave at least 2 retained draws")
    rng = np.random.default_rng(seed)
    S, n = c.sum(), c.size
    lt = lambda z: (a0 + S) * z - (b0 + n) * math.exp(z)  # includes Jacobian e^z
    z = math.log(max(c.mean(), 0.1))
    cur = lt(z)
    draws, acc = [], 0
    for i in range(require_int("n_iter", n_iter)):
        zp = z + rng.normal(0, step)
        lp = lt(zp)
        if math.log(rng.random()) < lp - cur:
            z, cur = zp, lp
            acc += 1
        if i >= burn:
            draws.append(math.exp(z))
    d = np.array(draws)
    return {"posterior_mean": float(d.mean()), "posterior_sd": float(d.std(ddof=1)), "acceptance": acc / n_iter, "draws": d}


# --------------------------------------------------------------------------- QR11
def cavi_normal_gamma(x: ArrayLike, *, mu0: float = 0.0, lambda0: float = 1.0, a0: float = 1.0, b0: float = 1.0,
                      max_iter: int = 500, tol: float = 1e-12) -> dict[str, float]:
    """Mean-field CAVI for x_i ~ N(μ, τ⁻¹), μ|τ ~ N(μ0, (λ0 τ)⁻¹), τ ~ Gamma(a0,b0)
    with q(μ)q(τ) (Bishop 2006 §10.1.3; Blei et al. 2017)."""
    xv = as_vector(x, "x")
    if xv.size < 2:
        raise ScienceBatch3Error("need at least 2 observations")
    for nm, v in (("lambda0", lambda0), ("a0", a0), ("b0", b0)):
        require_positive(nm, v)
    N, xb = xv.size, float(xv.mean())
    muN = (lambda0 * mu0 + N * xb) / (lambda0 + N)
    aN = a0 + (N + 1) / 2
    Etau = a0 / b0
    for _ in range(require_int("max_iter", max_iter)):
        lamN = (lambda0 + N) * Etau
        Emu2 = muN**2 + 1 / lamN
        bN = b0 + 0.5 * (np.sum(xv**2) - 2 * muN * xv.sum() + N * Emu2 + lambda0 * (Emu2 - 2 * mu0 * muN + mu0**2))
        new = aN / bN
        if abs(new - Etau) < tol:
            Etau = new
            break
        Etau = new
    return {"mu_mean": muN, "mu_precision": (lambda0 + N) * Etau, "tau_shape": aN, "tau_rate": float(bN), "tau_mean": Etau}


# --------------------------------------------------------------------------- QR12
def gp_fit_hyperparameters(times: ArrayLike, values: ArrayLike, *, init: tuple[float, float, float] = (1.0, 30.0, 0.5)) -> dict[str, float]:
    """Type-II ML of (variance, length_scale, noise) of an RBF GP by maximising the
    log marginal likelihood (Rasmussen & Williams 2006, ch. 5)."""
    t, y = as_vector(times), as_vector(values)
    q = t[:1]

    if t.size != y.size or t.size < 3:
        raise ScienceBatch3Error("times and values must have the same length >= 3")
    if len(init) != 3 or not all(math.isfinite(v) and v > 0 for v in init):
        raise ScienceBatch3Error("init must be three positive finite numbers")
    lo, hi = -12.0, 12.0  # log-parameter box keeps the kernel numerically valid

    def nlml(z):
        v, l, s = np.exp(np.clip(z, lo, hi))
        try:
            return -gaussian_process_team_strength(t, y, q, variance=v, length_scale=l, noise=s, prior_mean=float(y.mean()))[
                "log_marginal_likelihood"]
        except (np.linalg.LinAlgError, ScienceBatch3Error):
            return 1e12

    z0 = np.clip(np.log(np.asarray(init, dtype=float)), lo, hi)
    res = optimize.minimize(nlml, z0, method="L-BFGS-B", bounds=[(lo, hi)] * 3)
    res2 = optimize.minimize(nlml, res.x, method="Nelder-Mead", options={"maxiter": 3000, "xatol": 1e-8, "fatol": 1e-10})
    if res2.fun < res.fun:
        res = res2
    v, l, s = np.exp(np.clip(res.x, lo, hi))
    return {"variance": float(v), "length_scale": float(l), "noise": float(s), "log_marginal_likelihood": float(-res.fun)}


# --------------------------------------------------------------------------- QR13
def gpd_peaks_over_threshold_fit(x: ArrayLike, threshold: float) -> dict[str, float]:
    """MLE of the generalised Pareto distribution of excesses y = x − u > 0
    (Pickands 1975; Coles 2001): f(y)=σ⁻¹(1+ξy/σ)^{−1/ξ−1}."""
    xv = as_vector(x)
    y = xv[xv > threshold] - threshold
    if y.size < 10:
        raise ScienceBatch3Error("need at least 10 exceedances")

    def nll(p):
        xi, ls = p
        s = math.exp(ls)
        z = 1 + xi * y / s
        if np.any(z <= 0):
            return 1e12
        if abs(xi) < 1e-9:
            return float(y.size * ls + y.sum() / s)
        return float(y.size * ls + (1 / xi + 1) * np.log(z).sum())

    res = optimize.minimize(nll, [0.1, math.log(y.mean())], method="Nelder-Mead", options={"xatol": 1e-10, "fatol": 1e-12, "maxiter": 5000})
    xi, ls = res.x
    return {"xi": float(xi), "sigma": float(math.exp(ls)), "n_exceed": int(y.size), "loglik": float(-res.fun),
            "exceedance_rate": float(y.size / xv.size)}


# --------------------------------------------------------------------------- QR14
def ipw_average_treatment_effect(y: ArrayLike, treated: ArrayLike, propensity: ArrayLike, *, mu1: ArrayLike | None = None,
                                 mu0: ArrayLike | None = None, clip: float = 1e-3) -> dict[str, float]:
    """Hájek (normalised) IPW ATE (Rosenbaum & Rubin 1983) and, when outcome
    models μ1, μ0 are supplied, the doubly-robust AIPW estimator (Robins,
    Rotnitzky & Zhao 1994)."""
    yv, tr, e = as_vector(y), as_vector(treated), as_vector(propensity)
    if not (yv.size == tr.size == e.size) or np.any((tr != 0) & (tr != 1)):
        raise ScienceBatch3Error("y, treated (0/1) and propensity must align")
    if np.any((e <= 0) | (e >= 1)):
        raise ScienceBatch3Error("propensities must lie in (0, 1)")
    if tr.sum() == 0 or tr.sum() == tr.size:
        raise ScienceBatch3Error("need both treated and control units")
    e = np.clip(e, clip, 1 - clip)
    w1, w0 = tr / e, (1 - tr) / (1 - e)
    out = {"ate_ipw": float((w1 * yv).sum() / w1.sum() - (w0 * yv).sum() / w0.sum())}
    if mu1 is not None and mu0 is not None:
        m1, m0 = as_vector(mu1), as_vector(mu0)
        psi = m1 - m0 + tr * (yv - m1) / e - (1 - tr) * (yv - m0) / (1 - e)
        out["ate_aipw"] = float(psi.mean())
        out["se_aipw"] = float(psi.std(ddof=1) / math.sqrt(psi.size))
    return out


# --------------------------------------------------------------------------- QR15
def project_to_simplex(v: ArrayLike, z: float = 1.0) -> NDArray[np.floating]:
    """Euclidean projection onto {w ≥ 0, Σw = z} (Duchi et al. 2008, Fig. 1)."""
    v = as_vector(v)
    z = require_positive("z", z)
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    rho = np.nonzero(u * np.arange(1, v.size + 1) > (css - z))[0][-1]
    theta = (css[rho] - z) / (rho + 1.0)
    return np.maximum(v - theta, 0)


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
