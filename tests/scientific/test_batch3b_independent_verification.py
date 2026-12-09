"""Independent mathematical verification of Batch 3B slots marked VERIFIED_INDEPENDENT.

References never call the code under test: SciPy, mpmath, closed forms,
brute-force enumeration, finite differences, Monte Carlo of the defining
process or an independent recode. Agreement is mathematical only; it is
not predictive validation.
"""

from __future__ import annotations

import itertools
import hashlib
import json
import math

import mpmath
import numpy as np
import pytest
from pathlib import Path
from scipy import integrate, linalg, optimize, signal, special, stats
from scipy.spatial.distance import jensenshannon, mahalanobis

from futodds.science import analytics_engines as an
from futodds.science import batch3_registry as reg
from futodds.science import odds_pricing_b3 as op
from futodds.science import quant_research as qr
from futodds.science import scientific_discovery as sd
from futodds.science import stat_physics as sp

pytestmark = pytest.mark.fast
CHECKS: dict[str, callable] = {}


def check(sid):
    def deco(f):
        CHECKS[sid] = f
        return f
    return deco


# ---- independent reference helpers (no FUTODDS code) --------------------
def _ref_markets(lh, la, rho=0.0, G=25):
    k = np.arange(G + 1)
    M = np.outer(stats.poisson.pmf(k, lh), stats.poisson.pmf(k, la))
    if rho:
        M[0, 0] *= 1 - lh * la * rho
        M[0, 1] *= 1 + lh * rho
        M[1, 0] *= 1 + la * rho
        M[1, 1] *= 1 - rho
    i, j = np.meshgrid(k, k, indexing="ij")
    return {"home": M[i > j].sum(), "draw": M[i == j].sum(), "away": M[i < j].sum(),
            "over_2_5": M[i + j > 2].sum(), "btts": M[(i > 0) & (j > 0)].sum()}


# ---------------------------------------------------------------- QR
@check("QR01")
def _qr01():
    rate = lambda s: 0.02 + 0.0004 * np.asarray(s)  # noqa: E731
    counts = np.array([qr.nonhomogeneous_poisson_thinning(rate, 0.06, 90.0, seed=s).size for s in range(400)])
    mean_true = integrate.quad(lambda s: 0.02 + 0.0004 * s, 0, 90)[0]
    assert abs(counts.mean() - mean_true) < 4 * math.sqrt(mean_true / counts.size)
    assert abs(counts.var() - mean_true) < 0.25 * mean_true  # Poisson: var = mean


@check("QR02")
def _qr02():
    lam = qr.lyapunov_exponent_1d(lambda x: 4 * x * (1 - x), lambda x: 4 - 8 * x, 0.1234, n=200000)
    assert lam == pytest.approx(math.log(2), abs=0.01)
    tent = qr.lyapunov_exponent_1d(lambda x: 1.7 * min(x, 1 - x), lambda x: 1.7, 0.3, n=2000)
    assert tent == pytest.approx(math.log(1.7), abs=1e-12)


@check("QR03")
def _qr03():
    p, q = np.array([0.5, 0.3, 0.2]), np.array([0.4, 0.4, 0.2])
    m = qr.information_measures(p, q)
    assert m["entropy"] == pytest.approx(stats.entropy(p), abs=1e-12)
    assert m["kl"] == pytest.approx(stats.entropy(p, q), abs=1e-12)
    assert m["js"] == pytest.approx(jensenshannon(p, q) ** 2, abs=1e-12)
    J = np.array([[0.2, 0.1], [0.05, 0.65]])
    ref = stats.entropy(J.sum(1)) + stats.entropy(J.sum(0)) - stats.entropy(J.ravel())
    assert qr.mutual_information(J) == pytest.approx(ref, abs=1e-12)


@check("QR04")
def _qr04():
    m = 1.4
    r = qr.max_entropy_count_distribution(m, 200)
    k = np.arange(201)
    np.testing.assert_allclose(r["pmf"], (1 / (1 + m)) * (m / (1 + m)) ** k, atol=1e-10)


@check("QR05")
def _qr05():
    times = np.array([2.0, 3.5, 3.7, 10.0, 22.0, 22.3, 22.4, 40.0])
    T, mu, al, be = 50.0, 0.1, 0.6, 1.3

    def lam(t):
        return mu + sum(al * math.exp(-be * (t - s)) for s in times if s < t)
    pts = np.r_[0.0, times, T]
    comp = sum(integrate.quad(lam, a, b)[0] for a, b in zip(pts[:-1], pts[1:]))
    ref = sum(math.log(lam(t)) for t in times) - comp
    assert qr.hawkes_exp_loglik(times, T, mu, al, be) == pytest.approx(ref, rel=1e-9)


@check("QR06")
def _qr06():
    a, b, t = 2.5, 1.7, 1.3
    k = np.arange(15)
    ref_nb = stats.nbinom.pmf(k, a, b / (b + t))
    np.testing.assert_allclose(qr.cox_gamma_poisson_pmf(k, a, b, t), ref_nb, rtol=1e-10)
    for kk in (0, 3, 7):
        v = integrate.quad(lambda x: stats.poisson.pmf(kk, x * t) * stats.gamma.pdf(x, a, scale=1 / b), 0, np.inf)[0]
        assert qr.cox_gamma_poisson_pmf([kk], a, b, t)[0] == pytest.approx(v, rel=1e-7)


@check("QR07")
def _qr07():
    pi, A, B = np.array([0.6, 0.4]), np.array([[0.85, 0.15], [0.25, 0.75]]), np.array([[0.7, 0.2, 0.1], [0.1, 0.3, 0.6]])
    obs = [0, 2, 1, 2, 2, 0]
    T = len(obs)
    tot, post = 0.0, np.zeros((T, 2))
    best, best_p = None, -1.0
    for path in itertools.product(range(2), repeat=T):
        pr = pi[path[0]] * B[path[0], obs[0]]
        for t in range(1, T):
            pr *= A[path[t - 1], path[t]] * B[path[t], obs[t]]
        tot += pr
        for t in range(T):
            post[t, path[t]] += pr
        if pr > best_p:
            best, best_p = path, pr
    r = qr.hmm_forward_backward(pi, A, B, obs)
    assert r["loglik"] == pytest.approx(math.log(tot), abs=1e-12)
    np.testing.assert_allclose(r["posterior"], post / tot, atol=1e-12)
    v = qr.hmm_viterbi(pi, A, B, obs)
    assert tuple(v["path"]) == best and v["log_prob"] == pytest.approx(math.log(best_p), abs=1e-12)


@check("QR08")
def _qr08():
    rng = np.random.default_rng(5)
    a, q, r, m0, p0 = 0.9, 0.2, 0.3, 0.0, 1.0
    x, ys = 0.0, []
    for _ in range(30):
        x = a * x + rng.normal(0, math.sqrt(q))
        ys.append(x + rng.normal(0, math.sqrt(r)))
    m, P, ll, means = m0, p0, 0.0, []  # independent Kalman recode (initial prior on x_0)
    for y in ys:
        mp, Pp = a * m, a * a * P + q
        S = Pp + r
        ll += stats.norm.logpdf(y, mp, math.sqrt(S))
        K = Pp / S
        m, P = mp + K * (y - mp), (1 - K) * Pp
        means.append(m)
    pf = qr.bootstrap_particle_filter(ys, a=a, q=q, r=r, m0=m0, p0=p0, n_particles=20000, seed=1)
    np.testing.assert_allclose(pf["mean"], means, atol=0.05)
    assert pf["loglik"] == pytest.approx(ll, abs=0.3)


def _gamma_post(counts, a0=2.0, b0=1.0):
    a, b = a0 + sum(counts), b0 + len(counts)
    return a / b, math.sqrt(a) / b


@check("QR09")
def _qr09():
    c = [1, 2, 0, 3, 1, 2, 2, 0, 1, 4]
    mean, sdv = _gamma_post(c)
    r = qr.smc_tempered_poisson_rate(c, n_particles=6000, n_temps=25, seed=3)
    assert r["posterior_mean"] == pytest.approx(mean, abs=0.04)
    assert r["posterior_sd"] == pytest.approx(sdv, rel=0.1)


@check("QR10")
def _qr10():
    c = [1, 2, 0, 3, 1, 2, 2, 0, 1, 4]
    mean, sdv = _gamma_post(c)
    r = qr.metropolis_poisson_rate(c, n_iter=60000, burn=5000, seed=4)
    assert r["posterior_mean"] == pytest.approx(mean, abs=0.04)
    assert r["posterior_sd"] == pytest.approx(sdv, rel=0.1)


@check("QR11")
def _qr11():
    x = np.random.default_rng(7).normal(0.8, 1.3, 40)
    mu0, l0, a0, b0 = 0.0, 1.0, 1.0, 1.0
    N, xb = x.size, x.mean()
    muN = (l0 * mu0 + N * xb) / (l0 + N)
    aN = a0 + (N + 1) / 2

    def g(Et):  # self-consistency: Et = aN / bN(Et)
        Emu2 = muN**2 + 1 / ((l0 + N) * Et)
        bN = b0 + 0.5 * (np.sum(x**2) - 2 * muN * x.sum() + N * Emu2 + l0 * (Emu2 - 2 * mu0 * muN + mu0**2))
        return Et - aN / bN
    Et = optimize.brentq(g, 1e-6, 1e3, xtol=1e-14)
    r = qr.cavi_normal_gamma(x, mu0=mu0, lambda0=l0, a0=a0, b0=b0)
    assert r["mu_mean"] == pytest.approx(muN, abs=1e-12) and r["tau_mean"] == pytest.approx(Et, rel=1e-9)


@check("QR12")
def _qr12():
    t = np.linspace(0.0, 4.0, 9)
    y = np.sin(t) + np.array([0.03, -0.02, 0.01, 0.0, -0.01, 0.02, -0.03, 0.01, 0.0])
    result = qr.gp_fit_hyperparameters(t, y, init=(0.8, 1.2, 0.15))
    centred = y - y.mean()
    distance2 = (t[:, None] - t[None, :]) ** 2

    def reference_lml(log_parameters):
        variance, length_scale, noise = np.exp(log_parameters)
        covariance = variance * np.exp(-0.5 * distance2 / length_scale**2) + noise**2 * np.eye(t.size)
        sign, logdet = np.linalg.slogdet(covariance)
        if sign <= 0:
            return -np.inf
        return float(-0.5 * centred @ np.linalg.solve(covariance, centred)
                     - 0.5 * logdet - 0.5 * t.size * math.log(2 * math.pi))

    fitted = np.log([result["variance"], result["length_scale"], result["noise"]])
    assert result["log_marginal_likelihood"] == pytest.approx(reference_lml(fitted), rel=1e-9, abs=1e-9)
    independent = optimize.differential_evolution(
        lambda z: -reference_lml(z), [(-8.0, 8.0)] * 3, seed=1212, tol=1e-8, polish=True,
    )
    assert result["log_marginal_likelihood"] >= -independent.fun - 1e-5


@check("QR13")
def _qr13():
    x = stats.genpareto.rvs(0.2, scale=1.5, size=4000, random_state=3) + 2.0
    r = qr.gpd_peaks_over_threshold_fit(x, 2.0)
    y = x[x > 2.0] - 2.0
    c, _, s = stats.genpareto.fit(y, floc=0)
    ll_ref = stats.genpareto.logpdf(y, c, 0, s).sum()
    assert r["loglik"] >= ll_ref - 1e-6
    assert r["xi"] == pytest.approx(c, abs=0.01) and r["sigma"] == pytest.approx(s, rel=0.01)
    assert r["loglik"] == pytest.approx(stats.genpareto.logpdf(y, r["xi"], 0, r["sigma"]).sum(), abs=1e-8)


@check("QR14")
def _qr14():
    rng = np.random.default_rng(11)
    n = 20000
    z = rng.normal(size=n)
    e = 1 / (1 + np.exp(-0.8 * z))
    t = (rng.random(n) < e).astype(int)
    y = 1.0 + 2.0 * t + 1.5 * z + rng.normal(size=n)
    mu1, mu0 = 3.0 + 1.5 * z, 1.0 + 1.5 * z
    r = qr.ipw_average_treatment_effect(y, t, e, mu1=mu1, mu0=mu0)
    num1 = sum(ti * yi / ei for ti, yi, ei in zip(t, y, e)); den1 = sum(ti / ei for ti, ei in zip(t, e))
    num0 = sum((1 - ti) * yi / (1 - ei) for ti, yi, ei in zip(t, y, e)); den0 = sum((1 - ti) / (1 - ei) for ti, ei in zip(t, e))
    assert r["ate_ipw"] == pytest.approx(num1 / den1 - num0 / den0, rel=1e-10)
    psi = mu1 - mu0 + t * (y - mu1) / e - (1 - t) * (y - mu0) / (1 - e)
    assert r["ate_aipw"] == pytest.approx(psi.mean(), rel=1e-10)
    assert abs(r["ate_aipw"] - 2.0) < 4 * r["se_aipw"]


@check("QR15")
def _qr15():
    rng = np.random.default_rng(2)
    for _ in range(5):
        v = rng.normal(size=6) * 2
        res = optimize.minimize(lambda w: np.sum((w - v) ** 2), np.full(6, 1 / 6), method="SLSQP",
                                bounds=[(0, None)] * 6, constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}],
                                options={"ftol": 1e-14, "maxiter": 500})
        np.testing.assert_allclose(qr.project_to_simplex(v), res.x, atol=1e-6)


# ---------------------------------------------------------------- OP
@check("OP02")
def _op02():
    p = np.array([0.48, 0.27, 0.25])
    prop = op.apply_margin(p, 0.07, method="proportional")["implied"]
    np.testing.assert_allclose(prop / prop.sum(), p, atol=1e-12)
    add = op.apply_margin(p, 0.07, method="additive")["implied"]
    np.testing.assert_allclose(add - 0.07 / 3, p, atol=1e-12)
    pw = op.apply_margin(p, 0.07, method="power")["implied"]
    assert pw.sum() == pytest.approx(1.07, abs=1e-10)
    k = optimize.brentq(lambda kk: np.sum(pw**kk) - 1, 0.5, 3)  # independent power de-vig
    np.testing.assert_allclose(pw**k, p, atol=1e-9)


@check("OP05")
def _op05():
    r = op.piecewise_constant_intensity([1, 2, 3, 50, 60, 61, 62, 63, 80], [12.0, 15.0], [0, 45, 90])
    for b, (N, E) in enumerate([(3, 12.0), (6, 15.0)]):
        lo = optimize.brentq(lambda m: stats.poisson.sf(N - 1, m) - 0.025, 1e-9, 100) / E
        hi = optimize.brentq(lambda m: stats.poisson.cdf(N, m) - 0.025, 1e-9, 100) / E
        assert r["ci_low"][b] == pytest.approx(lo, rel=1e-7) and r["ci_high"][b] == pytest.approx(hi, rel=1e-7)


@check("OP06")
def _op06():
    mu, a = 2.7, 0.15
    rr = 1 / a
    pmf = [math.exp(math.lgamma(k + rr) - math.lgamma(rr) - math.lgamma(k + 1)) * (rr / (rr + mu)) ** rr * (mu / (rr + mu)) ** k
           for k in range(3)]
    assert op.stochastic_intensity_total_goals(mu, a, 2.5)["p_under"] == pytest.approx(sum(pmf), abs=1e-12)
    assert op.stochastic_intensity_total_goals(mu, 0.0, 2.5)["p_over"] == pytest.approx(stats.poisson.sf(2, mu), abs=1e-12)


@check("OP09")
def _op09():
    mpmath.mp.dps = 30
    lam = 2.6
    f = lambda L: 1 - sum(mpmath.e ** (-L) * L**k / mpmath.factorial(k) for k in range(3))  # noqa: E731
    r = op.poisson_over_sensitivity(lam, 2.5)
    assert r["dp_dlambda"] == pytest.approx(float(mpmath.diff(f, lam)), rel=1e-12)
    assert r["dodds_dlambda"] == pytest.approx(float(mpmath.diff(lambda L: 1 / f(L), lam)), rel=1e-10)


@check("OP10")
def _op10():
    for lh, la in [(1.5, 1.1), (2.3, 0.7), (0.9, 1.4)]:
        m = _ref_markets(lh, la)
        r = op.cross_market_consistency([m["home"], m["draw"], m["away"]], m["over_2_5"])
        assert r["lambda_home"] == pytest.approx(lh, abs=1e-6) and r["lambda_away"] == pytest.approx(la, abs=1e-6)


@check("OP11")
def _op11():
    lh, la, rho = 1.4, 1.1, -0.08
    m = _ref_markets(lh, la, rho)
    r = op.market_implied_correlation([m["home"], m["draw"], m["away"]], m["over_2_5"], m["btts"])
    assert r["lambda_home"] == pytest.approx(lh, abs=1e-5) and r["lambda_away"] == pytest.approx(la, abs=1e-5)
    assert r["rho"] == pytest.approx(rho, abs=1e-5)


@check("OP12")
def _op12():
    lh, la = 1.5, 1.1
    S = np.array([[0.0004, 0.0001], [0.0001, 0.0003]])
    r = op.fair_odds_uncertainty(lh, la, S)
    draws = np.random.default_rng(0).multivariate_normal([lh, la], S, 4000)
    mc = np.array([[_ref_markets(a, b, G=15)[k] for k in ("home", "draw", "away", "over_2_5", "btts")] for a, b in draws])
    np.testing.assert_allclose(r["se_prob"], mc.std(axis=0), rtol=0.05)


# ---------------------------------------------------------------- SP
@check("SP01")
def _sp01():
    x = np.random.default_rng(20261202).normal(size=512)
    result = sp.hurst_rescaled_range(x, min_window=8)
    sizes, rs_values = [], []
    size = 8
    while size <= x.size // 2:
        segment_values = []
        for start in range(0, x.size - size + 1, size):
            segment = x[start:start + size]
            scale = np.std(segment, ddof=0)
            if scale > 0:
                profile = np.cumsum(segment - np.mean(segment))
                segment_values.append(np.ptp(profile) / scale)
        if segment_values:
            sizes.append(size)
            rs_values.append(np.mean(segment_values))
        size *= 2
    sizes = np.asarray(sizes)
    rs_values = np.asarray(rs_values)
    slope = stats.linregress(np.log(sizes), np.log(rs_values)).slope
    np.testing.assert_array_equal(result["window_sizes"], sizes)
    np.testing.assert_allclose(result["rs"], rs_values, rtol=1e-12, atol=1e-12)
    assert result["hurst"] == pytest.approx(slope, rel=1e-12, abs=1e-12)


@check("SP02")
def _sp02():
    A = np.array([[0.5, 0.4, 0.0], [-0.3, 0.6, 0.1], [0.0, 0.2, 0.9]])
    ev = linalg.eigvals(A)
    r = sp.linear_system_stability(A)
    assert r["spectral_radius"] == pytest.approx(np.max(np.abs(ev)), abs=1e-12)
    assert r["stable"] == bool(np.max(np.abs(ev)) < 1)
    rc = sp.linear_system_stability(A - np.eye(3), discrete=False)
    assert rc["max_real_part"] == pytest.approx(np.max(linalg.eigvals(A - np.eye(3)).real), abs=1e-12)


@check("SP03")
def _sp03():
    counts = np.array([0, 1, 0, 2, 1, 5, 6, 4], dtype=int)
    hazard, a0, b0 = 0.08, 1.3, 0.7
    result = sp.bocpd_poisson(counts, hazard=hazard, a0=a0, b0=b0)
    posterior = np.array([1.0])
    alpha = np.array([a0])
    beta = np.array([b0])
    rows = [np.pad(posterior, (0, counts.size))]
    changepoint = []
    for value in counts:
        predictive = stats.nbinom.pmf(value, alpha, beta / (beta + 1.0))
        next_posterior = np.empty(posterior.size + 1)
        next_posterior[0] = np.sum(posterior * predictive * hazard)
        next_posterior[1:] = posterior * predictive * (1.0 - hazard)
        next_posterior /= next_posterior.sum()
        changepoint.append(next_posterior[0])
        rows.append(np.pad(next_posterior, (0, counts.size - next_posterior.size + 1)))
        alpha = np.r_[a0, alpha + value]
        beta = np.r_[b0, beta + 1.0]
        posterior = next_posterior
    reference = np.vstack(rows)
    np.testing.assert_allclose(result["run_length_posterior"], reference, rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(result["p_changepoint"], changepoint, rtol=1e-12, atol=1e-12)
    np.testing.assert_array_equal(result["map_run_length"], np.argmax(reference, axis=1))


@check("SP04")
def _sp04():
    lab = np.random.default_rng(1).integers(0, 3, 80)
    h = sp.rolling_outcome_entropy(lab, 3, window=12)
    for t in range(12, 80):
        assert h[t] == pytest.approx(stats.entropy(np.bincount(lab[t - 12:t], minlength=3)), abs=1e-12)


@check("SP05")
def _sp05():
    E, T = np.array([0.3, 1.2, -0.4, 2.0]), 0.7
    r = sp.boltzmann_distribution(E, T)
    assert r["log_partition"] == pytest.approx(special.logsumexp(-E / T), abs=1e-12)
    lz = lambda beta: special.logsumexp(-beta * E)  # noqa: E731
    h = 1e-6
    assert -(lz(1 / T + h) - lz(1 / T - h)) / (2 * h) == pytest.approx(r["mean_energy"], abs=1e-7)
    rng = np.random.default_rng(0)
    Z = rng.normal(size=(500, 3)) * 2
    y = np.array([rng.choice(3, p=np.exp(z / 1.6) / np.exp(z / 1.6).sum()) for z in Z])
    nll = lambda t: -np.sum(Z[np.arange(500), y] / t - special.logsumexp(Z / t, axis=1))  # noqa: E731
    ref = optimize.minimize_scalar(nll, bounds=(0.05, 20), method="bounded", options={"xatol": 1e-10}).x
    assert sp.fit_temperature(Z, y) == pytest.approx(ref, rel=1e-5)


@check("SP06")
def _sp06():
    W = np.random.default_rng(3).integers(0, 3, (6, 6)).astype(float)
    np.fill_diagonal(W, 0)
    W[4] = 0  # dangling node
    n, d = 6, 0.85
    P = np.where(W.sum(1, keepdims=True) > 0, W / np.maximum(W.sum(1, keepdims=True), 1e-300), 1 / n)
    G = d * P + (1 - d) / n
    vals, vecs = linalg.eig(G.T)
    v = np.real(vecs[:, np.argmax(np.real(vals))])
    np.testing.assert_allclose(sp.pagerank(W), v / v.sum(), atol=1e-10)


@check("SP07")
def _sp07():
    x = np.random.default_rng(707).normal(size=512)
    scales = np.array([8, 16, 32, 64])
    result = sp.detrended_fluctuation_analysis(x, scales=scales)
    profile = np.cumsum(x - np.mean(x))
    fluctuations = []
    for scale in scales:
        windows = profile[: (profile.size // scale) * scale].reshape(-1, scale)
        residuals = signal.detrend(windows, axis=1, type="linear")
        fluctuations.append(np.sqrt(np.mean(residuals**2)))
    fluctuations = np.asarray(fluctuations)
    alpha = stats.linregress(np.log(scales), np.log(fluctuations)).slope
    np.testing.assert_array_equal(result["scales"], scales)
    np.testing.assert_allclose(result["fluctuation"], fluctuations, rtol=1e-12, atol=1e-12)
    assert result["alpha"] == pytest.approx(alpha, rel=1e-12, abs=1e-12)


@check("SP08")
def _sp08():
    mu, sig, t, lead = 0.4, 1.6, 0.6, -0.5
    r = sp.brownian_goal_difference(mu, sig, t=t, current_lead=lead)
    rng = np.random.default_rng(0)
    X = lead + np.sum(rng.normal(mu * t / 50, sig * math.sqrt(t / 50), (40000, 50)), axis=1)
    p = (X > 0).mean()
    assert abs(r["p_home_ahead"] - p) < 4 * math.sqrt(p * (1 - p) / 40000)


@check("SP09")
def _sp09():
    rng = np.random.default_rng(1)
    th, mu, sg, dt, n = 0.3, 1.5, 0.4, 1.0, 20000
    phi = math.exp(-th * dt)
    sd_eps = sg * math.sqrt((1 - phi**2) / (2 * th))
    x = np.empty(n); x[0] = mu
    for i in range(1, n):
        x[i] = mu + phi * (x[i - 1] - mu) + rng.normal(0, sd_eps)
    r = sp.ou_ar1_fit(x, dt=dt)
    b, c = np.polyfit(x[:-1], x[1:], 1)
    assert r["phi"] == pytest.approx(b, abs=1e-10) and r["mu"] == pytest.approx(c / (1 - b), abs=1e-8)
    assert r["theta"] == pytest.approx(th, rel=0.1) and r["sigma"] == pytest.approx(sg, rel=0.05)


@check("SP10")
def _sp10():
    x = np.random.default_rng(4).normal(size=32)
    r = sp.haar_wavelet_decomposition(x, 3)
    energy = np.sum(r["approximation"] ** 2) + sum(np.sum(d**2) for d in r["details"])
    assert energy == pytest.approx(np.sum(x**2), rel=1e-12)
    H = np.zeros((32, 32))
    for k in range(16):
        H[k, 2 * k] = H[k, 2 * k + 1] = 1 / math.sqrt(2)
        H[16 + k, 2 * k], H[16 + k, 2 * k + 1] = 1 / math.sqrt(2), -1 / math.sqrt(2)
    one = sp.haar_wavelet_decomposition(x, 1)
    np.testing.assert_allclose(np.r_[one["approximation"], one["details"][0]], H @ x, atol=1e-12)


# ---------------------------------------------------------------- SD
@check("SD01")
def _sd01():
    x = np.linspace(-1.0, 1.0, 31)
    y = 0.7 + 1.8 * x - 0.4 * x**3 + 0.01 * np.cos(7 * x)
    result = sd.symbolic_regression_search(x, y, max_terms=2)
    basis = {
        "x": x, "x^2": x**2, "x^3": x**3, "sqrt(x)": np.sqrt(np.abs(x)),
        "log(1+|x|)": np.log1p(np.abs(x)), "exp(x)": np.exp(x),
        "sin(x)": np.sin(x), "1/(1+x^2)": 1 / (1 + x**2),
    }
    candidates = []
    for count in range(3):
        for terms in itertools.combinations(basis, count):
            design = np.column_stack([np.ones(x.size)] + [basis[name] for name in terms])
            coefficients, *_ = linalg.lstsq(design, y)
            rss = float(np.sum((y - design @ coefficients) ** 2))
            bic = x.size * math.log(max(rss / x.size, 1e-300)) + design.shape[1] * math.log(x.size)
            candidates.append((bic, terms, coefficients, rss))
    reference = min(candidates, key=lambda row: row[0])
    assert result["best"]["terms"] == reference[1]
    np.testing.assert_allclose(result["best"]["coef"], reference[2], rtol=1e-10, atol=1e-10)
    assert result["best"]["rss"] == pytest.approx(reference[3], rel=1e-10, abs=1e-12)
    assert result["best"]["bic"] == pytest.approx(reference[0], rel=1e-10, abs=1e-12)


@check("SD03")
def _sd03():
    p = np.random.default_rng(0).uniform(size=40) ** 3
    np.testing.assert_allclose(sd.benjamini_hochberg(p)["p_adjusted"], stats.false_discovery_control(p, method="bh"), atol=1e-12)


@check("SD04")
def _sd04():
    grid = {"beta": [2, 4], "alpha": [0.1, 0.3]}

    def experiment(alpha, beta, seed):
        return {"value": alpha * beta, "seed": seed}

    result = sd.run_experiment_grid(experiment, grid, seed=17)
    expected = []
    for alpha, beta in itertools.product(grid["alpha"], grid["beta"]):
        config = {"alpha": alpha, "beta": beta}
        digest = hashlib.sha256(json.dumps({"cfg": config, "seed": 17}, sort_keys=True).encode()).hexdigest()
        expected.append({"config": config, "config_sha256": digest,
                         "result": {"value": alpha * beta, "seed": int(digest[:8], 16)}})
    assert result == expected


@check("SD05")
def _sd05():
    a = np.array([0.7, -1.3, 2.1])
    r = sd.local_elasticities(lambda z: 2.5 * np.prod(z**a), [1.3, 0.8, 1.1])
    np.testing.assert_allclose(r["elasticity"], a, atol=1e-7)


@check("SD06")
def _sd06():
    f = lambda X: np.sin(X[:, 0]) + 7 * np.sin(X[:, 1]) ** 2 + 0.1 * X[:, 2] ** 4 * np.sin(X[:, 0])  # noqa: E731
    a, b = 7.0, 0.1
    V = a**2 / 8 + b * math.pi**4 / 5 + b**2 * math.pi**8 / 18 + 0.5
    V1 = 0.5 * (1 + b * math.pi**4 / 5) ** 2
    V2 = a**2 / 8
    VT3 = b**2 * math.pi**8 * (1 / 18 - 1 / 50)
    r = sd.sobol_indices(f, [[-math.pi, math.pi]] * 3, n=100000, seed=1)
    np.testing.assert_allclose(r["first_order"], [V1 / V, V2 / V, 0.0], atol=0.02)
    np.testing.assert_allclose(r["total"], [(V1 + VT3) / V, V2 / V, VT3 / V], atol=0.02)


@check("SD07")
def _sd07():
    for mu, s, best, xi in [(0.2, 0.3, 0.4, 0.0), (1.0, 0.5, 0.2, 0.01), (-0.3, 2.0, 0.0, 0.1)]:
        ref = integrate.quad(lambda y: max(best - y - xi, 0) * stats.norm.pdf(y, mu, s), mu - 12 * s, mu + 12 * s, points=[best - xi], limit=200)[0]
        assert sd.expected_improvement([mu], [s], best, xi=xi)[0] == pytest.approx(ref, abs=1e-9)


@check("SD08")
def _sd08():
    rng = np.random.default_rng(0)
    X = np.c_[np.ones(30), rng.normal(size=(30, 2))]
    beta = np.array([0.2, 0.3, -0.4])
    y = rng.poisson(np.exp(X @ beta))
    ll = lambda b: np.sum(y * (X @ b) - np.exp(X @ b))  # noqa: E731
    h, H = 1e-4, np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            ei, ej = np.eye(3)[i] * h, np.eye(3)[j] * h
            H[i, j] = (ll(beta + ei + ej) - ll(beta + ei - ej) - ll(beta - ei + ej) + ll(beta - ei - ej)) / (4 * h * h)
    np.testing.assert_allclose(sd.poisson_glm_identifiability(X, beta)["fisher_information"], -H, rtol=1e-5)


@check("SD09")
def _sd09():
    X = np.array([[-1.0, 0.2], [-0.4, -0.3], [0.1, 0.5], [0.7, -0.2], [1.2, 0.4]])
    y = np.array([0, 0, 1, 1, 1])

    def predict_proba(values):
        score = 1.4 * values[:, 0] - 0.6 * values[:, 1]
        p1 = 1 / (1 + np.exp(-score))
        return np.column_stack([1 - p1, p1])

    levels, repeats, seed = (0.0, 0.2, 0.6), 4, 909
    result = sd.robustness_lab(predict_proba, X, y, noise_levels=levels, n_repeats=repeats, seed=seed)
    rng = np.random.default_rng(seed)
    column_sd = X.std(axis=0)
    reference = {}
    for level in levels:
        losses = []
        for _ in range(repeats):
            probabilities = predict_proba(X + rng.normal(size=X.shape) * column_sd * level)
            losses.append(float(-np.mean(np.log(np.clip(probabilities[np.arange(y.size), y], 1e-15, 1.0)))))
        reference[level] = float(np.mean(losses))
    np.testing.assert_allclose(list(result["log_loss"].values()), list(reference.values()), rtol=1e-12, atol=1e-12)
    base = reference[0.0]
    np.testing.assert_allclose(list(result["degradation"].values()), [v - base for v in reference.values()], rtol=1e-12, atol=1e-12)


@check("SD10")
def _sd10():
    rng = np.random.default_rng(3)
    probs = stats.poisson.pmf(np.arange(8), 1.4)
    probs = np.r_[probs, 1 - probs.sum()]
    # The earlier n=600 oracle asked for a p-value despite a positive
    # pooled expectation below five; keep that exact seeded fixture as a
    # negative regression and exercise the same PMF at supported n.
    old = rng.multinomial(600, probs)
    old_expected = 600 * probs
    assert 0 < old_expected[old_expected < 5].sum() < 5
    with pytest.raises(sd.ScienceBatch3Error, match="pooled expected count"):
        sd.score_distribution_gof(old, probs, n_fitted_params=1)
    obs = np.random.default_rng(3).multinomial(1700, probs)
    r = sd.score_distribution_gof(obs, probs, n_fitted_params=1)
    E = 1700 * probs
    keep = E >= 5
    assert E[~keep].sum() >= 5
    O2, E2 = np.r_[obs[keep], obs[~keep].sum()], np.r_[E[keep], E[~keep].sum()]
    if E2[-1] == 0:
        O2, E2 = O2[:-1], E2[:-1]
    ref = stats.chisquare(O2, E2 * O2.sum() / E2.sum(), ddof=1)
    assert r["chi2"] == pytest.approx(ref.statistic, rel=1e-10) and r["p_value"] == pytest.approx(ref.pvalue, rel=1e-8)


# ---------------------------------------------------------------- AN
@check("AN03")
def _an03():
    H = np.random.default_rng(2).normal(size=(60, 3)) @ np.array([[1, 0.3, 0], [0, 1, 0.5], [0, 0, 1]])
    q = np.array([0.1, -0.2, 0.3])
    VI = np.linalg.inv(np.cov(H, rowvar=False))
    ref = np.array([mahalanobis(h, q, VI) for h in H])
    r = an.match_similarity_knn(H, q, k=5)
    np.testing.assert_allclose(r["distances"], np.sort(ref)[:5], rtol=1e-6)
    assert list(r["indices"]) == list(np.argsort(ref)[:5])


@check("AN04")
def _an04():
    rows = an.scenario_simulation(1.4, 1.2, [0.9, 1.1], [0.8, 1.3])
    for r in rows:
        lh, la = 1.4 * r["shock_home"], 1.2 * r["shock_away"]
        assert r["over_2_5"] == pytest.approx(stats.poisson.sf(2, lh + la), abs=1e-6)
        assert r["btts"] == pytest.approx((1 - math.exp(-lh)) * (1 - math.exp(-la)), abs=1e-6)


@check("AN05")
def _an05():
    rng = np.random.default_rng(0)
    items = list("abcde")
    tx = [[i for i in items if rng.random() < 0.45] for _ in range(60)]
    r = an.frequent_patterns(tx, min_support=0.15, max_len=3)
    sets = [set(t) for t in tx]
    ref = {}
    for L in (1, 2, 3):
        for c in itertools.combinations(items, L):
            s = sum(set(c) <= t for t in sets) / len(sets)
            if s >= 0.15:
                ref[c] = s
    assert set(r["itemsets"]) == set(ref)
    for c, s in ref.items():
        assert r["itemsets"][c] == pytest.approx(s)


@check("AN06")
def _an06():
    x = np.random.default_rng(1).standard_t(3, 200)
    r = an.robust_anomaly_scores(x)
    mad = stats.median_abs_deviation(x)
    assert r["mad"] == pytest.approx(mad, rel=1e-12)
    np.testing.assert_allclose(r["modified_z"], 0.6745 * (x - np.median(x)) / mad, rtol=1e-12)


@check("AN07")
def _an07():
    rng = np.random.default_rng(4)
    X = rng.normal(size=(3000, 1))
    y = (X[:, 0] + rng.normal(size=3000) > 0).astype(int)
    r = an.mutual_information_ranking(X, y, n_bins=8, miller_madow=False)
    bins = np.searchsorted(np.quantile(X[:, 0], np.linspace(0, 1, 9)[1:-1]), X[:, 0], side="right")
    J = np.zeros((8, 2))
    np.add.at(J, (bins, y), 1)
    J /= J.sum()
    ref = stats.entropy(J.sum(1)) + stats.entropy(J.sum(0)) - stats.entropy(J.ravel())
    assert r["mutual_information"][0] == pytest.approx(ref, abs=1e-10)


@check("AN08")
def _an08():
    rng = np.random.default_rng(6)
    p = rng.uniform(0.05, 0.95, 3000)
    y = (rng.random(3000) < 1 / (1 + np.exp(-(0.2 + 0.8 * np.log(p / (1 - p)))))).astype(int)
    L = np.log(p / (1 - p))
    nll = lambda th: np.sum(np.logaddexp(0, th[0] + th[1] * L) - y * (th[0] + th[1] * L))  # noqa: E731
    ref = optimize.minimize(nll, [0, 1], method="BFGS", options={"gtol": 1e-10}).x
    r = an.calibration_slope_intercept(p, y)
    assert r["intercept"] == pytest.approx(ref[0], abs=1e-6) and r["slope"] == pytest.approx(ref[1], abs=1e-6)


@check("AN09")
def _an09():
    x = np.random.default_rng(5).normal(0.3, 1.0, 300)
    k = 0.5
    r = an.cusum_regime_detector(x, target_mean=0.0, sd=1.0, k=k, h=1e9)
    C = np.cumsum(x - k)  # Lindley: S_t = C_t − min(0, min_{s≤t} C_s)
    np.testing.assert_allclose(r["s_plus"], C - np.minimum(0, np.minimum.accumulate(C)), atol=1e-10)
    D = np.cumsum(-x - k)
    np.testing.assert_allclose(r["s_minus"], D - np.minimum(0, np.minimum.accumulate(D)), atol=1e-10)


@check("AN12")
def _an12():
    r = an.counterfactual_market_delta(1.3, 1.0, 1.7, 0.9)
    f, c = _ref_markets(1.3, 1.0), _ref_markets(1.7, 0.9)
    for key in ("home", "draw", "away", "over_2_5", "btts"):
        assert r["delta"][key] == pytest.approx(c[key] - f[key], abs=1e-9)


def test_verified_set_matches_registry_3b():
    recorded = {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3B" and s["math_state"] == reg.VI}
    manifest = Path(__file__).resolve().parents[2] / "docs/science/verification/E01_SYNTHETIC_EVIDENCE.json"
    synthetic = set(json.loads(manifest.read_text(encoding="utf-8"))["batches"]["3B"])
    assert recorded.isdisjoint(synthetic)
    assert set(CHECKS) == recorded | synthetic


@pytest.mark.parametrize("sid", sorted(CHECKS))
def test_independent_reference_3b(sid):
    CHECKS[sid]()


def test_sp03_rejects_invalid_gamma_priors_and_checks_constant_hazard():
    from futodds.science.b3_common import ScienceBatch3Error

    x = [0, 0, 1, 0, 7, 9, 8, 7]
    for name in ("a0", "b0"):
        for bad in (0.0, -0.1, float("nan"), float("inf")):
            with pytest.raises(ScienceBatch3Error, match=name):
                sp.bocpd_poisson(x, **{name: bad})
    result = sp.bocpd_poisson(x, hazard=0.17)
    posterior = result["run_length_posterior"]
    np.testing.assert_allclose(posterior.sum(axis=1), 1.0, atol=1e-14)
    np.testing.assert_allclose(result["p_changepoint"], 0.17, atol=1e-14)
    same_length_constant = sp.bocpd_poisson([0] * len(x), hazard=0.17)
    assert not np.allclose(posterior[-1], same_length_constant["run_length_posterior"][-1])
