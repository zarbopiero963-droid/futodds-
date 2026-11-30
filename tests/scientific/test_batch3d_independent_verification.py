"""Independent mathematical verification of Batch 3D (LIVE_ONLY) slots marked VERIFIED_INDEPENDENT.

References never call the code under test: SciPy quadrature/distributions, mpmath
series, brute-force enumeration, finite differences, Monte Carlo of the defining
process or an independent loop recode. Mathematical agreement only; not
predictive validation, and nothing here is wired to a live feed.
"""

from __future__ import annotations

import itertools
import math

import mpmath
import numpy as np
import pytest
from scipy import integrate, linalg, stats

from futodds.science import batch3_registry as reg
from futodds.science.live_only import goal_events as ge
from futodds.science.live_only import indicators as li
from futodds.science.live_only import state_models as sm

pytestmark = pytest.mark.fast
CHECKS: dict[str, callable] = {}
Q3 = np.array([[-0.2, 0.15, 0.05], [0.1, -0.3, 0.2], [0.05, 0.25, -0.3]])
P_ABS = np.array([[0.5, 0.3, 0.15, 0.05], [0.2, 0.5, 0.2, 0.1], [0, 0, 1, 0], [0, 0, 0, 1.0]])


def check(sid):
    def deco(f):
        CHECKS[sid] = f
        return f
    return deco


def _rate(lam, kappa):
    return lambda t: lam / 90.0 * (1 + kappa * (t - 45.0) / 45.0)


def _Lam(lam, a, b, kappa):
    return integrate.quad(_rate(lam, kappa), a, b, epsabs=1e-13)[0]


def _mc_next_goal(lh, la, minute, n=400000, seed=0):
    """Competing exponential clocks (κ = 0) truncated at FT."""
    rng = np.random.default_rng(seed)
    th = rng.exponential(90 / lh, n) if lh > 0 else np.full(n, np.inf)
    ta = rng.exponential(90 / la, n) if la > 0 else np.full(n, np.inf)
    rem = 90 - minute
    home = (th < ta) & (th < rem)
    away = (ta < th) & (ta < rem)
    return home.mean(), away.mean(), 1 - home.mean() - away.mean()


def _close(est, ref, n):
    assert abs(est - ref) < 4.5 * math.sqrt(max(ref * (1 - ref), 1e-6) / n) + 1e-9


@check("69")
def _69():
    prior = np.array([0.2, 0.3, 0.5])
    L = np.array([[0.9, 0.5, 0.1], [0.4, 0.6, 0.7], [0.3, 0.3, 0.9]])
    one_shot = prior * L.prod(axis=0)
    log_post = np.log(prior) + np.log(L).sum(axis=0)
    r = ge.bayesian_live_update(prior, L)
    assert np.allclose(r["posterior"], one_shot / one_shot.sum())
    assert np.allclose(r["posterior"], np.exp(log_post - np.logaddexp.reduce(log_post)))
    assert r["log_evidence"] == pytest.approx(math.log(one_shot.sum()))


@check("78")
def _78():
    for k in (0.0, 0.35):
        lam = 2.6
        S = lambda u: math.exp(-_Lam(lam, 20, 20 + u, k))
        ref = integrate.quad(S, 0, 70)[0]
        r = ge.time_to_next_goal(1.5, 1.1, 20, kappa=k, grid=4000)
        assert r["expected_truncated_minutes"] == pytest.approx(ref, rel=1e-5)
        assert r["p_no_further_goal"] == pytest.approx(S(70), rel=1e-10)
    rng = np.random.default_rng(3)
    T = np.minimum(rng.exponential(90 / 2.6, 400000), 70)
    assert ge.time_to_next_goal(1.5, 1.1, 20)["expected_truncated_minutes"] == pytest.approx(T.mean(), rel=5e-3)


@check("79")
def _79():
    h, a, n = _mc_next_goal(1.6, 1.0, 35)
    _close(h, ge.next_goal_home_probability(1.6, 1.0, 35), 400000)


@check("80")
def _80():
    h, a, n = _mc_next_goal(1.6, 1.0, 35, seed=1)
    _close(a, ge.next_goal_away_probability(1.6, 1.0, 35), 400000)


@check("81")
def _81():
    for k in (0.0, -0.3, 0.6):
        ref = stats.poisson.pmf(0, _Lam(2.9, 55, 90, k))
        assert ge.no_more_goals_probability(1.7, 1.2, 55, kappa=k) == pytest.approx(ref, rel=1e-10)


def _window_ref(m, x, k):
    return 1 - math.exp(-_Lam(2.7, m, min(m + x, 90), k))


@check("82")
def _82():
    assert ge.goal_next_5_minutes(1.6, 1.1, 41, kappa=0.3) == pytest.approx(_window_ref(41, 5, 0.3), rel=1e-10)


@check("83")
def _83():
    assert ge.goal_next_10_minutes(1.6, 1.1, 84, kappa=0.3) == pytest.approx(_window_ref(84, 10, 0.3), rel=1e-10)


@check("84")
def _84():
    assert ge.goal_next_15_minutes(1.6, 1.1, 12, kappa=-0.2) == pytest.approx(_window_ref(12, 15, -0.2), rel=1e-10)


@check("85")
def _85():
    assert ge.goal_before_half_time(1.6, 1.1, 17, kappa=0.5) == pytest.approx(_window_ref(17, 28, 0.5), rel=1e-10)


@check("86")
def _86():
    ref = stats.poisson.sf(0, _Lam(2.7, 33, 90, 0.2))
    assert ge.goal_before_full_time(1.6, 1.1, 33, kappa=0.2) == pytest.approx(ref, rel=1e-10)


@check("88")
def _88():
    rng = np.random.default_rng(4)
    n = 300000
    mh, ma = 1.4 * 35 / 90, 1.1 * 35 / 90
    fh, fa = 1 + rng.poisson(mh, n), 1 + rng.poisson(ma, n)
    r = sm.live_markov_model(1, 1, 55, 1.4, 1.1)
    _close(np.mean(fh > fa), r["p_home"], n)
    _close(np.mean(fh == fa), r["p_draw"], n)


@check("92")
def _92():
    pi0, rates, d = np.array([0.6, 0.3, 0.1]), np.array([0.01, 0.03, 0.06]), 12.0
    ref_goals = integrate.quad(lambda s: pi0 @ linalg.expm(Q3 * s) @ rates, 0, d, epsabs=1e-12)[0]
    # uniformisation series for π(d)
    q = np.max(-np.diag(Q3))
    Pu = np.eye(3) + Q3 / q
    ref_pi = sum(stats.poisson.pmf(k, q * d) * pi0 @ np.linalg.matrix_power(Pu, k) for k in range(80))
    r = sm.pressure_state_model(Q3, pi0, d, rates)
    assert r["expected_goals"] == pytest.approx(ref_goals, rel=1e-8)
    assert np.allclose(r["pi"], ref_pi, atol=1e-10)


@check("101")
def _101():
    P = np.array([[0.1, 0.3, 0.2], [0.5, 0.05, 0.0]])
    w = np.array([0.4, 0.6])
    ref = 0.0
    for s in range(2):
        for outcome in itertools.product([0, 1], repeat=3):
            pr = np.prod([P[s, j] if o else 1 - P[s, j] for j, o in enumerate(outcome)])
            ref += w[s] * pr * (1 if any(outcome) else 0)
    assert li.dangerous_attack_proxy(P, w) == pytest.approx(ref)


def _simulate_absorb(P, start, n, rng, max_steps=None):
    hits = np.zeros(P.shape[0])
    steps = []
    for _ in range(n):
        s, k = start, 0
        while P[s, s] != 1.0 and (max_steps is None or k < max_steps):
            s = rng.choice(P.shape[0], p=P[s]); k += 1
        if P[s, s] == 1.0:
            hits[s] += 1
        steps.append(k)
    return hits / n, np.mean(steps)


@check("102")
def _102():
    r = sm.possession_pressure_model(P_ABS, 2)
    lim = np.linalg.matrix_power(P_ABS, 500)[:2, 2:]
    assert np.allclose(r["absorption"], lim, atol=1e-12)
    rng = np.random.default_rng(5)
    hits, mean_steps = _simulate_absorb(P_ABS, 0, 20000, rng)
    _close(hits[2], r["absorption"][0, 0], 20000)
    assert mean_steps == pytest.approx(r["expected_steps"][0], rel=0.04)


@check("103")
def _103():
    for n in (1, 3, 7):
        ref = np.linalg.matrix_power(P_ABS, n)[:2, 2:]
        assert np.allclose(sm.corner_pressure_model(P_ABS, 2, n)["within_steps"], ref, atol=1e-12)


@check("106")
def _106():
    pi0 = np.array([0.2, 0.5, 0.3])
    q = np.max(-np.diag(Q3)); Pu = np.eye(3) + Q3 / q
    for t in (0.5, 7.0, 25.0):
        ref = sum(stats.poisson.pmf(k, q * t) * pi0 @ np.linalg.matrix_power(Pu, k) for k in range(150))
        assert np.allclose(sm.live_momentum_model(Q3, pi0, [t])["pi_t"][0], ref, atol=1e-10)
    s = sm.live_momentum_model(Q3, pi0, [1.0])["stationary"]
    assert np.allclose(s @ Q3, 0, atol=1e-12)


@check("210")
def _210():
    h, a, n = _mc_next_goal(1.3, 1.3, 70, seed=6)
    r = ge.next_goal_market_engine(1.3, 1.3, 70, margin=0.07)
    _close(n, r["probs"][2], 400000)
    assert np.sum(1 / r["decimal_odds"]) == pytest.approx(1.07)


@check("211")
def _211():
    r = ge.no_more_goals_market(2, 1, 1.5, 1.0, 75)
    assert r["p_no_more"] == pytest.approx(stats.poisson.pmf(0, 2.5 * 15 / 90))


@check("212")
def _212():
    assert ge.goal_in_next_x_minutes(1.6, 1.1, 50, 23, kappa=0.25) == pytest.approx(_window_ref(50, 23, 0.25), rel=1e-10)
    assert ge.goal_in_next_x_minutes(1.6, 1.1, 50, 23) == pytest.approx(stats.poisson.sf(0, 2.7 * 23 / 90))


@check("217")
def _217():
    h, a, n = _mc_next_goal(1.4 * 1.15, 1.1 * 0.9, 60, seed=7)  # home trails 0–1
    _close(h, ge.next_goal_home_given_state(0, 1, 1.4, 1.1, 60), 400000)


@check("218")
def _218():
    ref = stats.poisson.pmf(0, (1.4 * 0.9 + 1.1 * 1.15) * 30 / 90)
    assert ge.no_more_goals_given_state(2, 1, 1.4, 1.1, 60) == pytest.approx(ref)


@check("271")
def _271():
    rng = np.random.default_rng(8)
    t = rng.exponential(20, 400)
    c = rng.exponential(40, 400)
    obs, ev = np.minimum(t, c), (t <= c).astype(float)
    km = ge.kaplan_meier(obs, ev)
    # independent product-limit recode, event by event in sorted order
    order = np.lexsort((-ev, obs))
    s, ref = 1.0, {}
    n_at_risk = len(obs)
    for i in order:
        if ev[i] == 1:
            s *= 1 - 1 / n_at_risk
            ref[obs[i]] = s
        n_at_risk -= 1
    assert np.allclose(km["survival"], [ref[x] for x in km["times"]])
    km2 = ge.kaplan_meier(t, np.ones_like(t))  # no censoring ⇒ 1 − ECDF
    assert np.allclose(km2["survival"], 1 - np.searchsorted(np.sort(t), km2["times"], side="right") / t.size)


@check("I68")
def _I68():
    t = np.array([0.0, 0.7, 2.0, 2.5, 4.0, 6.5])
    p = 3 * t ** 2 - t + 1
    g = li.pressure_acceleration(p, t)
    assert np.allclose(g[1:-1], 6 * t[1:-1] - 1)
    # independent 3-point Lagrange derivative at interior nodes
    for i in range(1, t.size - 1):
        x0, x1, x2 = t[i - 1 : i + 2]
        y0, y1, y2 = p[i - 1 : i + 2]
        d = y0 * (x1 - x2) / ((x0 - x1) * (x0 - x2)) + y1 * (2 * x1 - x0 - x2) / ((x1 - x0) * (x1 - x2)) + y2 * (x1 - x0) / ((x2 - x0) * (x2 - x1))
        assert g[i] == pytest.approx(d)


@check("I69")
def _I69():
    rng = np.random.default_rng(9)
    x = np.zeros(500)
    for i in range(1, 500):
        x[i] = 0.6 * x[i - 1] + rng.normal()
    d = x - x.mean()
    full = np.correlate(d, d, "full")[d.size - 1 :]
    for k in (1, 2, 5):
        assert li.pressure_persistence(x, k) == pytest.approx(full[k] / full[0])


@check("I70")
def _I70():
    t, w = [3.0, 17.0, 29.5], [0.05, 0.2, 0.11]
    ref = 0.0
    for ti, wi in zip(t, w):
        ref += wi * math.exp(-(30 - ti) / 8)
    assert li.threat_accumulation(t, w, 30, tau=8) == pytest.approx(ref)


@check("I71")
def _I71():
    ev, h = [12.0, 30.0, 33.0], 4.0
    f = lambda t: li.goal_hazard_acceleration(ev, t, bandwidth=h)["hazard"]
    r = li.goal_hazard_acceleration(ev, 28.0, bandwidth=h)
    e = 1e-3
    assert r["d1"] == pytest.approx((f(28 + e) - f(28 - e)) / (2 * e), rel=1e-5)
    assert r["d2"] == pytest.approx((f(28 + e) - 2 * f(28) + f(28 - e)) / e ** 2, rel=1e-4)
    assert integrate.quad(f, -100, 200, limit=200)[0] == pytest.approx(3.0, rel=1e-8)


@check("I72")
def _I72():
    r = li.offensive_burst_detector([70, 72, 73, 74, 75], 75, 6, 12.0)
    mu = mpmath.mpf(12) * 6 / 90
    ref = 1 - sum(mpmath.e ** (-mu) * mu ** k / mpmath.factorial(k) for k in range(5))
    assert r["p_value"] == pytest.approx(float(ref), rel=1e-10)


@check("I74")
def _I74():
    x = np.array([0.4, 1.9])
    M = np.array([[0.0, 1.0], [1.0, 2.0], [0.5, 0.0]])
    S = np.array([[1.0, 0.5], [0.7, 1.2], [2.0, 1.0]])
    pri = np.array([0.5, 0.3, 0.2])
    un = np.array([pri[k] * stats.multivariate_normal(M[k], np.diag(S[k] ** 2)).pdf(x) for k in range(3)])
    r = sm.match_regime_detector(x, M, S, pri)
    assert np.allclose(r["posterior"], un / un.sum()) and r["regime"] == int(np.argmax(un))


@check("I75")
def _I75():
    s = [0, 1, 1, 2, 2, 2, 0, 1]
    changes = 0
    for i in range(1, len(s)):
        if s[i] != s[i - 1]:
            changes += 1
    assert sm.regime_transition_index(s) == pytest.approx(changes / (len(s) - 1))


@check("I84")
def _I84():
    r = li.prematch_expectation_deviation(3, 2.4, 60)
    mu = mpmath.mpf("2.4") * 60 / 90
    pmf = lambda k: mpmath.e ** (-mu) * mu ** k / mpmath.factorial(k)
    assert r["p_upper"] == pytest.approx(float(1 - sum(pmf(k) for k in range(3))), rel=1e-10)
    assert r["p_lower"] == pytest.approx(float(sum(pmf(k) for k in range(4))), rel=1e-10)


@check("I85")
def _I85():
    a, b = np.array([0.5, 0.3, 0.2]), np.array([0.2, 0.2, 0.6])
    assert sm.bayesian_belief_shift(a, b) == pytest.approx(stats.entropy(b, a))


@check("I86")
def _I86():
    mh, ma = 1.5 * 40 / 90, 1.2 * 40 / 90
    k = np.arange(60)
    ref = stats.entropy(stats.poisson.pmf(k, mh)) + stats.entropy(stats.poisson.pmf(k, ma))
    assert ge.remaining_goal_entropy(1.5, 1.2, 50, max_goals=40) == pytest.approx(ref, rel=1e-9)


@check("I87")
def _I87():
    r = ge.scoreline_transition_risk(1.5, 1.0, 20, 50, kappa=0.3)
    ref = 1 - math.exp(-_Lam(2.5, 20, 50, 0.3))
    assert r["p_change"] == pytest.approx(ref, rel=1e-10) and r["p_home_first"] == pytest.approx(0.6 * ref)


@check("I88")
def _I88():
    t, w = [1.0, 5.0, 9.0], [2.0, 1.0, 0.5]
    ref = 0.0
    for ti, wi in zip(t, w):
        ref += wi * math.exp(-(10 - ti) / 3)
    assert li.time_decay_pressure(t, w, 10, tau=3) == pytest.approx(ref)


@check("I90")
def _I90():
    mu = mpmath.mpf("2.7") * 20 / 90
    ref = 1 - sum(mpmath.e ** (-mu) * mu ** j / mpmath.factorial(j) for j in range(2))
    assert ge.goal_chain_probability(1.6, 1.1, 30, 20, 2) == pytest.approx(float(ref), rel=1e-10)


@check("I91")
def _I91():
    assert ge.corner_burst_probability(10, 18, 4) == pytest.approx(stats.poisson.sf(3, 2.0))
    rng = np.random.default_rng(10)
    n, eta, mean = 300000, 0.35, 10 * 18 / 90
    clusters = rng.poisson(mean * (1 - eta), n)
    tot = np.array([rng.geometric(1 - eta, c).sum() if c else 0 for c in clusters])
    assert tot.mean() == pytest.approx(mean, rel=0.01)
    _close(np.mean(tot >= 3), ge.corner_burst_probability(10, 18, 3, excitation=eta), n)


@check("I97")
def _I97():
    rng = np.random.default_rng(11)
    p = rng.uniform(size=500)
    y = (rng.uniform(size=500) < p).astype(float)
    ece = 0.0
    for b in range(10):
        lo, hi = b / 10, (b + 1) / 10
        m = [(pi, yi) for pi, yi in zip(p, y) if lo <= pi < hi or (b == 9 and pi == 1.0)]
        if m:
            ece += len(m) / 500 * abs(sum(v for _, v in m) / len(m) - sum(u for u, _ in m) / len(m))
    r = li.live_prediction_reliability(p, y)
    assert r["ece"] == pytest.approx(ece) and r["brier"] == pytest.approx(sum((a - b) ** 2 for a, b in zip(p, y)) / 500)


def test_verified_set_matches_registry_3d():
    assert set(CHECKS) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3D" and s["math_state"] == reg.VI}


@pytest.mark.parametrize("sid", sorted(CHECKS))
def test_independent_reference_3d(sid):
    CHECKS[sid]()
