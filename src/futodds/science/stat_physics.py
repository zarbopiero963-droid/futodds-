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
from scipy import optimize

from futodds.science.b3_common import ScienceBatch3Error, as_matrix, as_vector, require_int, require_positive


# --------------------------------------------------------------------------- SP01
def hurst_rescaled_range(x: ArrayLike, *, min_window: int = 8) -> dict[str, Any]:
    """Hurst exponent by rescaled-range analysis (Hurst 1951): slope of
    log E[R/S](n) on log n over dyadic window sizes."""
    raw = _sp_real(x, "signal")
    if raw.ndim != 1 or not 1 <= raw.size <= 131_072:
        raise ScienceBatch3Error("need a bounded one-dimensional signal")
    v = as_vector(raw)
    size = _sp_real(min_window,"min_window").item()
    if not 2 <= size <= v.size//4:
        raise ScienceBatch3Error("min_window outside supported range")
    n = require_int("min_window",size,2)
    ns, rs = [], []
    while n <= v.size // 2:
        blocks = v[:v.size//n*n].reshape(-1,n)
        spread = np.any(blocks != blocks[:,:1],axis=1)
        blocks = blocks[spread]
        if blocks.size:
            with np.errstate(over="ignore"):
                shifted = blocks - blocks[:,:1]
            wide = ~np.isfinite(shifted).all(axis=1)
            if np.any(wide):
                shifted[wide] = blocks[wide] / np.max(np.abs(blocks[wide]),axis=1,keepdims=True)
            scaled = shifted / np.max(np.abs(shifted),axis=1,keepdims=True)
            deviations = scaled-scaled.mean(axis=1,keepdims=True)
            profile = np.cumsum(deviations,axis=1)
            rms = np.sqrt(np.mean(deviations*deviations,axis=1))
            ratio = np.ptp(profile,axis=1)/rms
            average = float(ratio.mean())
            if not math.isfinite(average) or average<=0:
                raise ScienceBatch3Error("R/S spread outside numerical domain")
            ns.append(n)
            rs.append(average)
        n *= 2
    if len(ns) < 2:
        raise ScienceBatch3Error("R/S undefined: fewer than 2 window sizes with non-zero spread")
    slope = float(np.polyfit(np.log(ns), np.log(rs), 1)[0])
    if not math.isfinite(slope):
        raise ScienceBatch3Error("R/S slope outside numerical domain")
    return {"hurst": slope, "window_sizes": np.asarray(ns), "rs": np.asarray(rs)}


# --------------------------------------------------------------------------- SP02
def _strict_cubic_stability(M: NDArray, *, discrete: bool) -> bool:
    """Routh-Hurwitz with exact coefficients of the represented 3x3 matrix."""
    a, b, c, d, e, f, g, h, i = (Fraction(float(x)) for x in M.flat)
    # Coefficients of z**3 + q2*z**2 + q1*z + q0.
    q2 = -(a + e + i)
    q1 = (a*e - b*d) + (a*i - c*g) + (e*i - f*h)
    q0 = -(a*(e*i - f*h) - b*(d*i - f*g) + c*(d*h - e*g))
    if discrete:
        # z=(1+s)/(1-s): the open unit disk maps to Re(s)<0.
        # Clearing (1-s)**3 yields a cubic in s. A zero leading
        # coefficient means z=-1 is an eigenvalue, so stability is false.
        lead = 1 - q2 + q1 - q0
        if not lead:
            return False
        quadratic = 3 - q2 - q1 + 3*q0
        linear = 3 + q2 - q1 - 3*q0
        constant = 1 + q2 + q1 + q0
    else:
        lead, quadratic, linear, constant = 1, q2, q1, q0
    return (quadratic*lead > 0 and linear*lead > 0 and constant*lead > 0
            and quadratic*linear > lead*constant)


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
    elif M.shape == (3, 3):
        stable = _strict_cubic_stability(M, discrete=discrete)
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
    raw = _sp_real(counts,"counts")
    if raw.ndim != 1 or not 1 <= raw.size <= 2048 or raw.dtype.kind not in "iufO":
        raise ScienceBatch3Error("need 1–2048 one-dimensional non-negative counts")
    original = counts if isinstance(counts,(list,tuple)) else raw
    for value in original:
        if isinstance(value,(bool,np.bool_)) or not isinstance(value,(int,float,np.integer,np.floating)):
            raise ScienceBatch3Error("counts must be bounded real integers")
    try:
        x = as_vector(raw)
    except (ValueError,TypeError,OverflowError) as exc:
        raise ScienceBatch3Error("counts must be bounded non-negative integers") from exc
    if np.any((x<0)|(x>1_000_000)|(x!=np.floor(x))):
        raise ScienceBatch3Error("counts must be integers in [0, 1000000]")
    h = require_positive("hazard",_sp_real(hazard,"hazard").item())
    if not h < 1:
        raise ScienceBatch3Error("hazard must lie in (0,1)")
    a0 = require_positive("a0", _sp_real(a0,"a0").item())
    b0 = require_positive("b0", _sp_real(b0,"b0").item())
    if a0 > 1e6 or b0 > 1e6:
        raise ScienceBatch3Error("Gamma priors exceed qualified magnitude")
    steps = x.size
    R = np.zeros((steps+1,steps+1))
    R[0,0] = 1.0
    a,b = np.array([a0]),np.array([b0])
    from scipy.special import betaln, logsumexp
    previous = np.array([0.0])
    log_h, log_survive = math.log(h),math.log1p(-h)
    for t,count in enumerate(x):
        # log b/(b+1) without reciprocal overflow or rounding to one.
        neg_log_p = np.empty_like(b)
        larger = b >= 1
        neg_log_p[larger] = np.log1p(1/b[larger])
        neg_log_p[~larger] = np.log1p(b[~larger])-np.log(b[~larger])
        lp = -a*neg_log_p - count*np.log1p(b)
        if count:
            # Γ(a+k)/(Γ(a)Γ(k+1)) = a/[(a+k) k B(a+1,k)].
            lp = lp - betaln(a+1,count) + np.log(a) - np.log(a+count) - math.log(count)
        weighted = previous + lp
        maximum = float(weighted.max())
        if not math.isfinite(maximum):
            raise ScienceBatch3Error("no finite positive run-length posterior mass")
        centered = weighted-maximum
        # The time-t zero atom is h by this post-observation convention.
        # Keep relative masses in log space even when a displayed cell rounds to zero.
        previous = np.r_[log_h, centered-logsumexp(centered)+log_survive]
        with np.errstate(under="ignore"):
            R[t+1,1:t+2] = np.exp(previous[1:])
        R[t+1,0] = h
        a,b = np.r_[a0,a+count],np.r_[b0,b+1.0]
    return {"run_length_posterior": R, "map_run_length": R.argmax(axis=1),
            "p_changepoint": R[1:,0]}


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
def _sp_real(value, name):
    raw = np.asarray(value)
    if np.iscomplexobj(raw) or (raw.dtype.kind == "O" and any(np.iscomplexobj(x) for x in raw.flat)):
        raise ScienceBatch3Error(f"{name} must be real")
    return raw


def _positive_gaps_by_scale(high, low, scale):
    # Align to the best score before scaling. Only if the subtraction itself
    # overflows (opposite signs) may division-first rescue a finite gap.
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        gap = np.subtract(high, low)
        return np.where(np.isinf(gap), high / scale - low / scale, gap / scale)


def boltzmann_distribution(energies: ArrayLike, temperature: float) -> dict[str, Any]:
    """Centered Boltzmann distribution with finite returned thermodynamics."""
    E = as_vector(_sp_real(energies, "energies"))
    T = require_positive("temperature", _sp_real(temperature, "temperature").item())
    baseline = float(E.min())
    gaps = _positive_gaps_by_scale(E, baseline, T)
    with np.errstate(under="ignore"):
        weights = np.exp(-gaps)
    z = math.fsum(weights)
    p = weights / z
    anchor = int(np.argmin(E))
    centered_logz = math.log1p(math.fsum(weights[:anchor]) + math.fsum(weights[anchor+1:]))
    try:
        logZ = -baseline / T + centered_logz
        free = float(Fraction(baseline) - Fraction(T) * Fraction(centered_logz))
        # Sum without overflow or avoidable cancellation of weighted energies.
        mean_energy = float(sum(Fraction(float(w)) * Fraction(float(e)) for w,e in zip(weights,E,strict=True))
                            / sum(Fraction(float(w)) for w in weights))
    except OverflowError as exc:
        raise ScienceBatch3Error("thermodynamic output is not representable") from exc
    if not math.isfinite(logZ):
        raise ScienceBatch3Error("log partition is not representable")
    positive = p > 0
    return {"p": p, "log_partition": logZ, "free_energy": free, "mean_energy": mean_energy,
            "entropy": float(np.sum(p[positive] * (gaps[positive] + centered_logz)))}


def fit_temperature(logits: ArrayLike, y: ArrayLike) -> float:
    """Bounded NLL minimization in log-temperature; fit on past data only."""
    Lg = as_matrix(_sp_real(logits, "logits"), "logits")
    yf = as_vector(_sp_real(y, "y"), "y")
    if yf.size != Lg.shape[0] or np.any(yf != np.round(yf)) or np.any((yf < 0) | (yf >= Lg.shape[1])):
        raise ScienceBatch3Error("y must be class labels in [0, n_classes) aligned with logits")
    n = yf.size
    yy = yf.astype(int)
    best = Lg.max(axis=1)
    observed = Lg[np.arange(n), yy]

    def nll(lt):
        temp = math.exp(lt)
        gaps = _positive_gaps_by_scale(best[:, None], Lg, temp)
        with np.errstate(under="ignore"):
            centered_logz = np.logaddexp.reduce(-gaps, axis=1)
        observed_mean_terms = _positive_gaps_by_scale(best, observed, temp * n)
        try:
            return math.fsum(observed_mean_terms) + math.fsum(centered_logz) / n
        except OverflowError:
            return math.inf

    with np.errstate(over="ignore", invalid="ignore"):
        result = optimize.minimize_scalar(nll, bounds=(-5, 5), method="bounded", options={"xatol": 1e-10})
    candidates = [(nll(bound), bound) for bound in (-5.0, 5.0)]
    if result.success and math.isfinite(result.fun):
        candidates.insert(0, (float(result.fun), float(result.x)))
    best_nll, log_temp = min(candidates, key=lambda x:x[0])
    if not math.isfinite(best_nll):
        raise ScienceBatch3Error("temperature loss not representable")
    if not result.success:
        raise ScienceBatch3Error("temperature search did not converge")
    return math.exp(log_temp)


# --------------------------------------------------------------------------- SP06
def pagerank(adjacency: ArrayLike, *, damping: float = 0.85, tol: float = 1e-13, max_iter: int = 10000) -> NDArray[np.floating]:
    """PageRank via power iteration with an exact final L1 error bound <= tol."""
    W = as_matrix(_sp_real(adjacency, "adjacency"), "adjacency")
    n = W.shape[0]
    if W.shape[1] != n or np.any(W < 0):
        raise ScienceBatch3Error("adjacency must be square and non-negative")
    damping = require_positive("damping", _sp_real(damping,"damping").item())
    tol = require_positive("tol", _sp_real(tol,"tol").item())
    if not 0 < damping < 1:
        raise ScienceBatch3Error("damping must be in (0,1)")
    if tol >= 1:
        raise ScienceBatch3Error("tol must be in (0,1)")
    budget = _sp_real(max_iter,"max_iter").item()
    if not math.isfinite(budget):
        raise ScienceBatch3Error("max_iter must be finite")
    iterations = require_int("max_iter", budget)
    row_max = W.max(axis=1)
    present = row_max > 0
    P = np.full((n,n),1.0/n)
    scaled = W[present] / row_max[present,None]
    P[present] = scaled / scaled.sum(axis=1,keepdims=True)
    r = np.full(n, 1.0 / n)
    exact_d = Fraction(damping)
    exact_budget = Fraction(tol) * (1 - exact_d)
    check_threshold = float(exact_budget)
    exact_rows = None
    for _ in range(iterations):
        nr = (1 - damping) / n + damping * r @ P
        delta = float(np.abs(nr - r).sum())
        if delta <= check_threshold:
            candidate = nr / nr.sum()
            if exact_rows is None:
                exact_rows = []
                for row in W:
                    edges = [(j, Fraction(float(w))) for j, w in enumerate(row) if w]
                    exact_rows.append((edges, sum(w for _, w in edges)))
            values = [Fraction(float(x)) for x in candidate]
            residual_components = [(1-exact_d)/n - x for x in values]
            dangling = Fraction(0)
            for x, (edges, total) in zip(values,exact_rows,strict=True):
                if not total:
                    dangling += x * exact_d / n
                else:
                    mass_per_weight = x * exact_d / total
                    for j, weight in edges:
                        residual_components[j] += mass_per_weight * weight
            # The exact operator contracts by d in L1. Testing the exact
            # residual of the actual returned float vector gives the
            # a posteriori bound ||candidate - r*||₁ <= residual/(1-d).
            if sum(abs(v + dangling) for v in residual_components) <= exact_budget:
                return candidate
            if delta == 0:
                raise ScienceBatch3Error("PageRank accuracy is below numerical resolution")
        r = nr
    raise ScienceBatch3Error("PageRank did not converge within max_iter")


# --------------------------------------------------------------------------- SP07
def detrended_fluctuation_analysis(x: ArrayLike, *, scales: ArrayLike | None = None) -> dict[str, Any]:
    """DFA-1: per-window detrended integrated signal; reject undefined log-slope."""
    v = as_vector(_sp_real(x,"signal"))
    if scales is None:
        if v.size // 4 < 8:
            raise ScienceBatch3Error("invalid scales for series length")
        raw = np.geomspace(8, v.size // 4, 10).astype(int)
    else:
        raw = np.asarray(_sp_real(scales,"scales"),dtype=float)
    if (raw.ndim != 1 or not np.all(np.isfinite(raw)) or
            np.any((raw < 4) | (raw > v.size // 2) | (raw != np.floor(raw)))):
        raise ScienceBatch3Error("invalid scales for series length")
    sc = np.unique(raw.astype(int))
    if sc.size < 3:
        raise ScienceBatch3Error("invalid scales for series length")
    with np.errstate(over="ignore"):
        centered = v - v[0]
    if np.isfinite(centered).all():
        amplitude = float(np.max(np.abs(centered)))
        if amplitude == 0:
            raise ScienceBatch3Error("constant signal: DFA slope undefined")
        v0 = centered / amplitude
    else:
        amplitude = float(np.max(np.abs(v)))
        v0 = v / amplitude
    F = []
    for s in sc:
        original_segments = v[:v.size//s*s].reshape(-1,s)
        local_profiles = np.cumsum(v0[:v.size//s*s].reshape(-1,s),axis=1)
        # Replacing a global, mean-removed profile by local raw integrations
        # only introduces a constant and a linear trend, removed by the fit.
        t = np.arange(s,dtype=float) - (s-1)/2
        y = local_profiles - local_profiles.mean(axis=1,keepdims=True)
        residual = y - np.outer(y @ t / (t @ t),t)
        constant_increment = np.all(original_segments[:,1:] == original_segments[:,1:2],axis=1)
        residual[constant_increment] = 0
        # Norm scaling prevents needless underflow in the sum of squares.
        rm = float(np.max(np.abs(residual)))
        if rm == 0:
            raise ScienceBatch3Error("zero residual variance: DFA slope undefined")
        F.append(rm * math.sqrt(float(np.mean((residual/rm)**2))))
    with np.errstate(over="ignore", under="ignore"):
        fluctuation = np.asarray(F) * amplitude
    if not np.all(np.isfinite(fluctuation) & (fluctuation>0)):
        raise ScienceBatch3Error("DFA fluctuation not representable")
    alpha = np.polyfit(np.log(sc), np.log(F), 1)[0]
    return {"alpha": float(alpha), "scales": sc, "fluctuation": fluctuation}


# --------------------------------------------------------------------------- SP08
def _sp_finite_fraction(value, name):
    try:
        out = float(value)
    except OverflowError as exc:
        raise ScienceBatch3Error(f"{name} not representable") from exc
    if not math.isfinite(out):
        raise ScienceBatch3Error(f"{name} not representable")
    return out


def _sp_sqrt_fraction(value, name):
    if not value:
        return 0.0
    exponent = (value.numerator.bit_length()-value.denominator.bit_length()) // 2
    mantissa = value / (2**(2*exponent) if exponent >= 0 else Fraction(1,2**(-2*exponent)))
    try:
        root = math.ldexp(math.sqrt(float(mantissa)),exponent)
    except OverflowError as exc:
        raise ScienceBatch3Error(f"{name} not representable") from exc
    if root == 0:
        raise ScienceBatch3Error(f"{name} not representable")
    return root


def brownian_goal_difference(mu: float, sigma: float, *, t: float = 1.0, current_lead: float = 0.0) -> dict[str, float]:
    """Gaussian lead/goal-difference approximation; no discrete score or fit."""
    drift = float(_sp_real(mu,"mu").item())
    lead = float(_sp_real(current_lead,"current_lead").item())
    s = require_positive("sigma", _sp_real(sigma,"sigma").item())
    tt = require_positive("t", _sp_real(t,"t").item())
    if not math.isfinite(drift) or not math.isfinite(lead):
        raise ScienceBatch3Error("drift and current lead must be finite")
    mean_exact = Fraction(lead) + Fraction(drift) * Fraction(tt)
    mean = _sp_finite_fraction(mean_exact, "Brownian mean")
    variance = Fraction(s)**2 * Fraction(tt)
    sd = _sp_sqrt_fraction(variance, "Brownian standard deviation")
    # Standardize from the exact input variance, not the rounded diagnostic
    # standard deviation (which can have large relative error if subnormal).
    z_squared = mean_exact**2 / variance
    if z_squared >= 1600:
        p = 0.0 if mean_exact < 0 else 1.0
    elif z_squared <= Fraction(1,2**120):
        p = 0.5
    else:
        z = _sp_sqrt_fraction(z_squared,"standardized Brownian lead")
        p = 0.5 * math.erfc((z if mean_exact < 0 else -z) / math.sqrt(2))
    return {"p_home_ahead": p, "mean": mean, "sd": sd}


# --------------------------------------------------------------------------- SP09
def ou_ar1_fit(x: ArrayLike, *, dt: float = 1.0) -> dict[str, float]:
    """Conditional centered OLS with Gaussian OU parameter mapping for 0<φ<1."""
    v = as_vector(_sp_real(x,"series"),"series")
    if v.size < 10:
        raise ScienceBatch3Error("need at least 10 observations")
    dt = require_positive("dt", _sp_real(dt,"dt").item())
    values = tuple(Fraction(float(y)) for y in v)
    left,right = values[:-1],values[1:]
    n = len(left)
    sx,sy = sum(left),sum(right)
    sxx = sum(y*y for y in left) - sx*sx/n
    if sxx == 0:
        raise ScienceBatch3Error("constant lagged series: AR(1) slope undefined")
    sxy = sum(a*b for a,b in zip(left,right,strict=True)) - sx*sy/n
    exact_phi = sxy/sxx
    phi = _sp_finite_fraction(exact_phi,"AR(1) slope")
    if not 0 < exact_phi < 1:
        return {"phi": phi, "mean_reverting": False, "theta": math.nan,
                "mu": math.nan, "sigma": math.nan, "half_life": math.nan}
    if not 0 < phi < 1:
        raise ScienceBatch3Error("stationary AR(1) slope is below numerical resolution")
    gap = 1-exact_phi
    if phi >= 0.5:
        decay = -math.log1p(-float(gap))
    else:
        # Keep phi exact through normalization; direct conversion can lose
        # substantial relative information in the binary64 subnormal range.
        exponent = exact_phi.numerator.bit_length()-exact_phi.denominator.bit_length()
        scale = Fraction(1,2**(-exponent))
        decay = -(math.log(float(exact_phi/scale)) + exponent * math.log(2.0))
    theta = decay / dt
    if not math.isfinite(theta) or theta <= 0:
        raise ScienceBatch3Error("OU decay rate not representable")
    level = _sp_finite_fraction((sy-exact_phi*sx)/(n*gap),"OU stationary mean")
    syy = sum(y*y for y in right) - sy*sy/n
    residual_sum = syy - sxy*sxy/sxx
    sigma = _sp_sqrt_fraction(residual_sum*2*Fraction(theta)/((n-2)*(1-exact_phi**2)),
                              "OU diffusion")
    half_life = math.log(2) / theta
    if not math.isfinite(half_life) or half_life == 0:
        raise ScienceBatch3Error("OU half-life not representable")
    return {"phi": phi, "mean_reverting": True, "theta": theta, "mu": level,
            "sigma": sigma, "half_life": half_life}


# --------------------------------------------------------------------------- SP10
def _haar_vector(value, name):
    raw = _sp_real(value,name)
    if raw.ndim != 1:
        raise ScienceBatch3Error(f"{name} must be a one-dimensional series")
    return as_vector(raw,name)


def _haar_pair(a,d,sign):
    root = math.sqrt(2)
    with np.errstate(over="ignore", invalid="ignore"):
        pair = a + sign*d
        result = np.where(np.isinf(pair), a/root + sign*d/root, pair/root)
    if not np.all(np.isfinite(result)):
        raise ScienceBatch3Error("Haar coefficients not representable")
    return result


def _haar_energy(vector):
    return _sp_finite_fraction(sum(Fraction(float(v))**2 for v in vector),"Haar energy")


def haar_wavelet_decomposition(x: ArrayLike, levels: int) -> dict[str, Any]:
    """Orthonormal Haar DWT; detail arrays ordered finest to coarsest."""
    v = _haar_vector(x,"signal")
    raw_levels = _sp_real(levels,"levels").item()
    if not 1 <= raw_levels <= v.size.bit_length()-1:
        raise ScienceBatch3Error("invalid Haar depth for series length")
    L = require_int("levels",raw_levels)
    if v.size % (2**L):
        raise ScienceBatch3Error("length must be divisible by 2**levels")
    a = v.copy()
    details = []
    for _ in range(L):
        ev,od = a[0::2],a[1::2]
        details.append(_haar_pair(ev,od,-1))
        a = _haar_pair(ev,od,1)
    return {"approximation": a, "details": details,
            "energy_per_level": np.asarray([_haar_energy(d) for d in details]),
            "energy_approx": _haar_energy(a)}


def haar_wavelet_reconstruct(approximation: ArrayLike, details: list) -> NDArray[np.floating]:
    a = _haar_vector(approximation,"approximation")
    if type(details) not in (list,tuple):
        raise ScienceBatch3Error("Haar details must be ordered subbands")
    for item in reversed(details):
        d = _haar_vector(item,"detail")
        if d.shape != a.shape:
            raise ScienceBatch3Error("Haar subband length must match reconstructed scale")
        out = np.empty(2*a.size)
        out[0::2] = _haar_pair(a,d,1)
        out[1::2] = _haar_pair(a,d,-1)
        a = out
    return a
