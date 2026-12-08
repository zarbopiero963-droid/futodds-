"""Batch 3B statistical-physics / dynamical-systems laboratory (SP01-SP10).

Applied to pre-match time series (e.g. team rating or goal-difference
histories). Not Futodds vendor formulas; not validated OOS.
"""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize, stats

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, require_int, require_positive, softmax


# --------------------------------------------------------------------------- SP01
def hurst_rescaled_range(x: ArrayLike, *, min_window: int = 8) -> dict[str, Any]:
    """Hurst exponent by rescaled-range analysis (Hurst 1951): slope of
    log E[R/S](n) on log n over dyadic window sizes."""
    v = as_vector(x)
    if v.size < 4 * min_window:
        raise ScienceBatch3Error("series too short")
    ns, rs = [], []
    n = min_window
    while n <= v.size // 2:
        vals = []
        for s in range(0, v.size - n + 1, n):
            seg = v[s : s + n]
            z = np.cumsum(seg - seg.mean())
            sd = seg.std()
            if sd > 0:
                vals.append((z.max() - z.min()) / sd)
        if vals:
            ns.append(n); rs.append(np.mean(vals))
        n *= 2
    if len(ns) < 2:
        raise ScienceBatch3Error("R/S undefined: fewer than 2 window sizes with non-zero spread")
    slope, intercept = np.polyfit(np.log(ns), np.log(rs), 1)
    return {"hurst": float(slope), "window_sizes": np.array(ns), "rs": np.array(rs)}


# --------------------------------------------------------------------------- SP02
def linear_system_stability(A: ArrayLike, *, discrete: bool = True) -> dict[str, Any]:
    """Stability of x_{t+1}=Ax_t (spectral radius < 1) or dx/dt=Ax (max Re λ < 0)."""
    raw = np.asarray(A)
    if np.iscomplexobj(raw) or (raw.dtype.kind == "O" and any(np.iscomplexobj(x) for x in raw.flat)):
        raise ScienceBatch3Error("A must be a real matrix")
    M = as_matrix(raw, "A")
    if M.shape[0] != M.shape[1]:
        raise ScienceBatch3Error("A must be square")
    try:
        ev = np.linalg.eigvals(M)
    except np.linalg.LinAlgError as exc:
        raise ScienceBatch3Error("eigenvalues did not converge") from exc
    rad, re = float(np.max(np.abs(ev))), float(np.max(ev.real))
    if not math.isfinite(rad) or not math.isfinite(re):
        raise ScienceBatch3Error("spectrum not representable")
    if M.shape == (2, 2):
        a,b,c,d = (Fraction(float(x)) for x in M.flat)
        trace, det = a+d, a*d-b*c
        # Exact Schur/Jury or Routh-Hurwitz test on the represented real matrix.
        stable = ((1-trace+det > 0) and (1+trace+det > 0) and (1-det > 0)
                  if discrete else trace < 0 and det > 0)
    else:
        stable = rad < 1 if discrete else re < 0
    return {"eigenvalues": ev, "spectral_radius": rad, "max_real_part": re, "stable": stable}


# --------------------------------------------------------------------------- SP03
def bocpd_poisson(counts: ArrayLike, *, hazard: float = 1 / 50, a0: float = 1.0, b0: float = 1.0) -> dict[str, Any]:
    """Bayesian online change-point detection (Adams & MacKay 2007) with a
    Poisson–Gamma conjugate model: run-length posterior P(r_t | x_1:t).

    With constant hazard, the run-length-zero entry equals the hazard after
    normalization; use the full posterior or MAP for a data-dependent signal.
    """
    x = as_vector(counts)
    if np.any(x < 0) or np.any(x != np.round(x)):
        raise ScienceBatch3Error("counts must be non-negative integers")
    if not (0 < hazard < 1):
        raise ScienceBatch3Error("hazard must lie in (0,1)")
    a0 = require_positive("a0", a0)
    b0 = require_positive("b0", b0)
    T = x.size
    R = np.zeros((T + 1, T + 1)); R[0, 0] = 1.0
    a, b = np.array([a0]), np.array([b0])
    from scipy.special import gammaln
    for t in range(T):
        # NegBin predictive of a Gamma(a,b)-Poisson
        lp = gammaln(x[t] + a) - gammaln(a) - gammaln(x[t] + 1) + a * np.log(b / (b + 1)) - x[t] * np.log(b + 1)
        pred = np.exp(lp)
        growth = R[t, : t + 1] * pred * (1 - hazard)
        cp = float(np.sum(R[t, : t + 1] * pred * hazard))
        R[t + 1, 1 : t + 2] = growth
        R[t + 1, 0] = cp
        normalizer = float(R[t + 1].sum())
        if not math.isfinite(normalizer) or normalizer <= 0.0:
            raise ScienceBatch3Error("no finite positive run-length posterior mass")
        R[t + 1] /= normalizer
        a = np.r_[a0, a + x[t]]
        b = np.r_[b0, b + 1]
    return {"run_length_posterior": R, "map_run_length": R.argmax(axis=1), "p_changepoint": R[1:, 0]}


# --------------------------------------------------------------------------- SP04
def rolling_outcome_entropy(labels: ArrayLike, n_classes: int, *, window: int = 20, pseudo: float = 0.0) -> NDArray[np.floating]:
    """Shannon entropy (nats) of the empirical outcome distribution in a trailing
    window ending at t−1 (strictly past data; NaN until the window is full)."""
    raw = np.asarray(labels)
    if raw.ndim != 1:
        raise ScienceBatch3Error("labels must be a one-dimensional chronological series")
    if (np.iscomplexobj(raw) or any(np.iscomplexobj(x) for x in (n_classes, window, pseudo))
            or (raw.dtype.kind == "O" and any(np.iscomplexobj(x) for x in raw.flat))):
        raise ScienceBatch3Error("labels and entropy parameters must be real")
    yf = np.asarray(raw, dtype=float)
    if yf.size == 0 or not np.all(np.isfinite(yf)) or np.any(yf != np.round(yf)):
        raise ScienceBatch3Error("labels must be non-empty integer class labels")
    K = require_int("n_classes", n_classes, 2)
    w = require_int("window", window)
    prior = require_positive("pseudo", pseudo, strict=False)
    if np.any((yf < 0) | (yf >= K) | (yf >= 2 ** (np.iinfo(np.intp).bits - 1))):
        raise ScienceBatch3Error("labels out of range")
    y = yf.astype(np.intp)
    scale = max(w, prior)
    out = np.full(y.size, np.nan)
    for t in range(w, y.size):
        counts = np.bincount(y[t - w : t], minlength=K)
        relative = counts / scale + prior / scale
        p = relative / math.fsum(relative)
        present = p > 0
        out[t] = float(-np.sum(p[present] * np.log(p[present])))
    return out


# --------------------------------------------------------------------------- SP05
def boltzmann_distribution(energies: ArrayLike, temperature: float) -> dict[str, Any]:
    """p_i = e^{−E_i/T}/Z, free energy F = −T log Z, mean energy ⟨E⟩, entropy S."""
    E = as_vector(energies)
    T = require_positive("temperature", temperature)
    p = softmax(-E / T)
    logZ = float(np.logaddexp.reduce(-E / T))
    return {"p": p, "log_partition": logZ, "free_energy": -T * logZ, "mean_energy": float(p @ E),
            "entropy": float(-np.sum(p[p > 0] * np.log(p[p > 0])))}


def fit_temperature(logits: ArrayLike, y: ArrayLike) -> float:
    """MLE temperature of softmax(logits/T) (Guo et al. 2017 temperature scaling
    seen as a canonical ensemble); fit on past data only."""
    Lg = as_matrix(logits, "logits")
    yf = np.asarray(y, dtype=float).reshape(-1)
    if yf.size != Lg.shape[0] or np.any(yf != np.round(yf)) or np.any((yf < 0) | (yf >= Lg.shape[1])):
        raise ScienceBatch3Error("y must be class labels in [0, n_classes) aligned with logits")
    yy = yf.astype(int)

    def nll(lt):
        P = softmax(Lg / math.exp(lt), axis=1)
        return -float(np.mean(np.log(np.clip(P[np.arange(yy.size), yy], 1e-300, 1))))

    return float(math.exp(optimize.minimize_scalar(nll, bounds=(-5, 5), method="bounded", options={"xatol": 1e-10}).x))


# --------------------------------------------------------------------------- SP06
def pagerank(adjacency: ArrayLike, *, damping: float = 0.85, tol: float = 1e-13, max_iter: int = 10000) -> NDArray[np.floating]:
    """PageRank (Brin & Page 1998) by power iteration; W[i, j] > 0 = link i→j
    (e.g. loser → winner). Dangling nodes redistribute uniformly."""
    W = as_matrix(adjacency, "adjacency")
    n = W.shape[0]
    if W.shape[1] != n or np.any(W < 0):
        raise ScienceBatch3Error("adjacency must be square and non-negative")
    if not (0 < damping < 1):
        raise ScienceBatch3Error("damping must be in (0,1)")
    out = W.sum(axis=1)
    P = np.where(out[:, None] > 0, W / np.where(out[:, None] > 0, out[:, None], 1), 1.0 / n)
    r = np.full(n, 1.0 / n)
    for _ in range(max_iter):
        nr = (1 - damping) / n + damping * r @ P
        if np.abs(nr - r).sum() < tol:
            return nr / nr.sum()
        r = nr
    return r / r.sum()


# --------------------------------------------------------------------------- SP07
def detrended_fluctuation_analysis(x: ArrayLike, *, scales: ArrayLike | None = None) -> dict[str, Any]:
    """DFA-1 (Peng et al. 1994): profile Y=cumsum(x−x̄), linear detrending in
    windows of size s, F(s)=rms residual; α = slope of log F on log s."""
    v = as_vector(x)
    Y = np.cumsum(v - v.mean())
    sc = np.unique(np.asarray(scales if scales is not None else np.geomspace(8, v.size // 4, 10).astype(int)))
    if sc.size < 3 or sc.min() < 4 or sc.max() > v.size // 2:
        raise ScienceBatch3Error("invalid scales for series length")
    F = []
    for s in sc:
        nseg = v.size // s
        segs = Y[: nseg * s].reshape(nseg, s)
        t = np.arange(s)
        res = []
        for seg in segs:
            c = np.polyfit(t, seg, 1)
            res.append(np.mean((seg - np.polyval(c, t)) ** 2))
        F.append(math.sqrt(np.mean(res)))
    alpha = np.polyfit(np.log(sc), np.log(F), 1)[0]
    return {"alpha": float(alpha), "scales": sc, "fluctuation": np.array(F)}


# --------------------------------------------------------------------------- SP08
def brownian_goal_difference(mu: float, sigma: float, *, t: float = 1.0, current_lead: float = 0.0) -> dict[str, float]:
    """Stern (1994) Brownian-motion model of the score difference X(t) ~ N(μt, σ²t):
    P(home ahead at time t | lead ℓ at time 0) = Φ((ℓ + μt)/(σ√t))."""
    s = require_positive("sigma", sigma)
    tt = require_positive("t", t)
    z = (current_lead + mu * tt) / (s * math.sqrt(tt))
    return {"p_home_ahead": float(stats.norm.cdf(z)), "mean": current_lead + mu * tt, "sd": s * math.sqrt(tt)}


# --------------------------------------------------------------------------- SP09
def ou_ar1_fit(x: ArrayLike, *, dt: float = 1.0) -> dict[str, float]:
    """Exact-discretisation OU fit via AR(1) OLS: x_{t+1} = c + φ x_t + ε,
    θ = −ln φ / Δt, μ = c/(1−φ), σ² = Var(ε)·2θ/(1−φ²), half-life ln2/θ
    (Uhlenbeck & Ornstein 1930)."""
    v = as_vector(x)
    if v.size < 10:
        raise ScienceBatch3Error("need at least 10 observations")
    require_positive("dt", dt)
    if np.ptp(v[:-1]) == 0:
        raise ScienceBatch3Error("constant series: AR(1) slope undefined")
    X = np.column_stack([np.ones(v.size - 1), v[:-1]])
    (c, phi), *_ = np.linalg.lstsq(X, v[1:], rcond=None)
    if not (0 < phi < 1):
        return {"phi": float(phi), "mean_reverting": False, "theta": float("nan"), "mu": float("nan"), "sigma": float("nan"),
                "half_life": float("nan")}
    resid = v[1:] - X @ np.array([c, phi])
    s2 = resid.var(ddof=2)
    theta = -math.log(phi) / dt
    return {"phi": float(phi), "mean_reverting": True, "theta": theta, "mu": float(c / (1 - phi)),
            "sigma": float(math.sqrt(s2 * 2 * theta / (1 - phi**2))), "half_life": math.log(2) / theta}


# --------------------------------------------------------------------------- SP10
def haar_wavelet_decomposition(x: ArrayLike, levels: int) -> dict[str, Any]:
    """Orthonormal Haar DWT (Mallat 1989): approximation a and details d_j per
    level; energy per scale (Parseval: Σ x² = Σ a² + Σ_j Σ d_j²)."""
    v = as_vector(x)
    L = require_int("levels", levels)
    if v.size % (2**L):
        raise ScienceBatch3Error("length must be divisible by 2**levels")
    a = v.copy()
    details = []
    for _ in range(L):
        ev, od = a[0::2], a[1::2]
        details.append((ev - od) / math.sqrt(2))
        a = (ev + od) / math.sqrt(2)
    return {"approximation": a, "details": details, "energy_per_level": np.array([float(d @ d) for d in details]),
            "energy_approx": float(a @ a)}


def haar_wavelet_reconstruct(approximation: ArrayLike, details: list) -> NDArray[np.floating]:
    a = as_vector(approximation)
    for d in reversed(details):
        d = as_vector(d)
        out = np.empty(2 * a.size)
        out[0::2] = (a + d) / math.sqrt(2)
        out[1::2] = (a - d) / math.sqrt(2)
        a = out
    return a
