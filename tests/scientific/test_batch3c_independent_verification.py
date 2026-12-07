"""Independent mathematical verification of Batch 3C slots marked VERIFIED_INDEPENDENT.

References never call the code under test: SciPy, closed forms, brute-force
enumeration, finite differences, Monte Carlo of the defining process or an
independent loop recode. Mathematical agreement only; not predictive validation.
"""

from __future__ import annotations

import json

import itertools
import math

import numpy as np
import pytest
from pathlib import Path
from scipy import integrate, linalg, optimize, special, stats
from scipy.spatial.distance import cosine

from futodds.science import ai_models as ai
from futodds.science import batch3_registry as reg
from futodds.science import match_state_models as ms
from futodds.science import prematch_indicators_b3 as pi
from tests.science.batch3c_fixtures import poisson_matrix, tabular3

pytestmark = pytest.mark.fast
CHECKS: dict[str, callable] = {}


def check(sid):
    def deco(f):
        CHECKS[sid] = f
        return f
    return deco


def _sig(z):
    return 1 / (1 + math.exp(-z))


# ---------------------------------------------------------------- AI
@check("AI01")
def _ai01():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(5, 3))
    Wq, Wk, Wv = rng.normal(size=(3, 2)), rng.normal(size=(3, 2)), rng.normal(size=(3, 2))
    r = ai.causal_self_attention(X, Wq, Wk, Wv)
    for t in range(5):
        q = X[t] @ Wq
        sc = [float(q @ (X[s] @ Wk)) / math.sqrt(2) for s in range(t + 1)]
        w = np.exp(np.array(sc) - max(sc)); w /= w.sum()
        np.testing.assert_allclose(r["weights"][t, : t + 1], w, atol=1e-12)
        assert np.all(r["weights"][t, t + 1:] == 0)
        np.testing.assert_allclose(r["output"][t], sum(w[s] * (X[s] @ Wv) for s in range(t + 1)), atol=1e-12)
    pe = ai.sinusoidal_positional_encoding(6, 4)
    for p in range(6):
        for i in range(4):
            ang = p / 10000 ** (2 * (i // 2) / 4)
            assert pe[p, i] == pytest.approx(math.sin(ang) if i % 2 == 0 else math.cos(ang), abs=1e-14)


@check("AI02")
def _ai02():
    rng = np.random.default_rng(1)
    H, d, T = 2, 3, 4
    W, b = rng.normal(size=(H + d, 4 * H)), rng.normal(size=4 * H)
    X = rng.normal(size=(T, d))
    h, c = [0.0] * H, [0.0] * H
    for t in range(T):
        inp = list(h) + list(X[t])
        z = [sum(inp[r] * W[r, col] for r in range(H + d)) + b[col] for col in range(4 * H)]
        nh, nc = [], []
        for u in range(H):
            f, i, o, g = _sig(z[u]), _sig(z[H + u]), _sig(z[2 * H + u]), math.tanh(z[3 * H + u])
            nc.append(f * c[u] + i * g)
            nh.append(o * math.tanh(nc[-1]))
        h, c = nh, nc
    r = ai.lstm_forward(X, {"W": W, "b": b})
    np.testing.assert_allclose(r["h"][-1], h, atol=1e-12)
    np.testing.assert_allclose(r["c_last"], c, atol=1e-12)


@check("AI03")
def _ai03():
    rng = np.random.default_rng(2)
    x, w = rng.normal(size=20), rng.normal(size=3)
    for dil in (1, 2, 3):
        k = np.zeros(2 * dil + 1); k[::dil] = w
        ref = np.convolve(x, k)[:20]
        np.testing.assert_allclose(ai.dilated_causal_conv1d(x, w, dil, 0.5), ref + 0.5, atol=1e-12)
    x2 = x.copy(); x2[15:] += 100
    np.testing.assert_array_equal(ai.dilated_causal_conv1d(x, w, 2)[:15], ai.dilated_causal_conv1d(x2, w, 2)[:15])


@check("AI04")
def _ai04():
    rng = np.random.default_rng(3)
    X = rng.normal(size=(150, 2))
    y = (rng.random(150) < 1 / (1 + np.exp(-1.5 * X[:, 0]))).astype(int)
    m = ai.bayesian_nn_laplace_fit(X, y, hidden=5, prior_precision=2.0)
    Phi = ai.bayesian_nn_features(m, X)

    def logpost(w):
        z = Phi @ w
        return float(np.sum(y * z - np.logaddexp(0, z)) - 0.5 * 2.0 * w @ w)
    w0, h, n = m["w_map"], 1e-4, m["w_map"].size
    Hn = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            ei, ej = np.eye(n)[i] * h, np.eye(n)[j] * h
            Hn[i, j] = -(logpost(w0 + ei + ej) - logpost(w0 + ei - ej) - logpost(w0 - ei + ej) + logpost(w0 - ei - ej)) / (4 * h * h)
    np.testing.assert_allclose(m["hessian"], Hn, rtol=1e-4, atol=1e-6)
    pr = ai.bayesian_nn_predictive(m, X[:5])
    for mu, var, p in zip(pr["activation_mean"], pr["activation_var"], pr["p"]):
        s = math.sqrt(var)
        ref = integrate.quad(lambda a: special.expit(a) * stats.norm.pdf(a, mu, s), mu - 12 * s, mu + 12 * s)[0]
        assert abs(p - ref) < 0.02


@check("AI05")
def _ai05():
    rng = np.random.default_rng(4)
    X = rng.normal(size=(30, 2))
    d, K, E = 2, 3, 2
    th = rng.normal(size=(d + 1) * E + E * (d + 1) * K)
    G = th[: (d + 1) * E].reshape(d + 1, E)
    Wx = th[(d + 1) * E:].reshape(E, d + 1, K)
    out = ai.mixture_of_experts_proba(th, X, K, E)["p"]
    for n in range(30):
        xt = np.r_[1.0, X[n]]
        g = np.exp(xt @ G); g /= g.sum()
        p = sum(g[e] * np.exp(xt @ Wx[e]) / np.exp(xt @ Wx[e]).sum() for e in range(E))
        np.testing.assert_allclose(out[n], p, atol=1e-12)
    # one expert ≡ multinomial logit: same optimum as an independently coded NLL
    X3, y3 = tabular3(300)
    m = ai.mixture_of_experts_fit(X3, y3, n_experts=1, l2=0.0, max_iter=3000)
    Z = (X3 - X3.mean(0)) / X3.std(0)
    Zt = np.column_stack([np.ones(300), Z])

    def nll(w):
        L = Zt @ w.reshape(4, 3)
        return float(np.mean(special.logsumexp(L, axis=1) - L[np.arange(300), y3]))
    ref = optimize.minimize(nll, np.zeros(12), method="BFGS", options={"gtol": 1e-9})
    assert m["loss"] == pytest.approx(ref.fun, abs=1e-5)


@check("AI06")
def _ai06():
    t = np.array([3.0, 10.0, 11.5, 40.0, 70.0])
    a, b, be = -2.0, 0.8, 0.3
    lam = lambda s: math.log1p(math.exp(a + b * sum(math.exp(-be * (s - ti)) for ti in t if ti < s)))  # noqa: E731
    pts = np.r_[0.0, t, 90.0]
    comp = sum(integrate.quad(lam, lo, hi)[0] for lo, hi in zip(pts[:-1], pts[1:]))
    ref = sum(math.log(lam(ti)) for ti in t) - comp
    assert ai.neural_point_process_loglik(t, 90.0, (a, b, be)) == pytest.approx(ref, rel=1e-9)


@check("AI07")
def _ai07():
    rng = np.random.default_rng(5)
    W, b, h0 = rng.normal(size=(3, 3)), rng.normal(size=3), rng.normal(size=3)
    tg = np.array([0.0, 0.5, 1.0, 2.0])
    sol = integrate.solve_ivp(lambda t, h: np.tanh(W @ h + b), (0, 2), h0, t_eval=tg, rtol=1e-11, atol=1e-12)
    np.testing.assert_allclose(ai.neural_ode_forward(h0, W, b, tg, substeps=50), sol.y.T, atol=1e-8)


@check("AI08")
def _ai08():
    rng = np.random.default_rng(6)
    A, B, tau = rng.normal(size=(4, 3)), rng.normal(size=(4, 3)), 0.7
    Z = [v / np.linalg.norm(v) for v in list(A) + list(B)]
    N = 4
    tot = 0.0
    for i in range(2 * N):
        j = (i + N) % (2 * N)
        den = sum(math.exp(float(Z[i] @ Z[k]) / tau) for k in range(2 * N) if k != i)
        tot += -math.log(math.exp(float(Z[i] @ Z[j]) / tau) / den)
    assert ai.nt_xent_loss(A, B, tau) == pytest.approx(tot / (2 * N), rel=1e-12)


@check("AI09")
def _ai09():
    X, y = tabular3(200, seed=7)
    Xt = np.column_stack([np.ones(200), X])
    w_src = np.random.default_rng(8).normal(size=12) * 0.3
    lam = 0.05

    def obj(w):
        L = Xt @ w.reshape(4, 3)
        return float(np.mean(special.logsumexp(L, axis=1) - L[np.arange(200), y])) + 0.5 * lam * float((w - w_src) @ (w - w_src))
    ref = optimize.minimize(obj, np.zeros(12), method="BFGS", options={"gtol": 1e-10})
    r = ai.l2sp_finetune(X, y, w_src, lam=lam)
    np.testing.assert_allclose(r["weights"], ref.x, atol=1e-5)


# ---------------------------------------------------------------- indicators
def _chronological_decay(n, half_life):
    """Independent literal recode of d_i = 2^(-age_i / h), oldest first."""
    return [2 ** (-(n - 1 - i) / half_life) for i in range(n)]


@check("I01")
def _i01():
    features = [[7.0, 3.0, 12.0], [9.0, 4.0, 10.0], [5.0, 6.0, 14.0], [11.0, 5.0, 13.0]]
    mean, sd, weights, half_life = [8.0, 4.0, 11.0], [2.0, 1.5, 2.5], [0.5, 1.5, 2.0], 3.25
    per_match = []
    for row in features:
        z = [(value - mu) / sigma for value, mu, sigma in zip(row, mean, sd)]
        per_match.append(sum(w * value for w, value in zip(weights, z)) / sum(weights))
    decay = _chronological_decay(len(features), half_life)
    expected = sum(w * value for w, value in zip(decay, per_match)) / sum(decay)
    assert pi.pressure_index(features, mean, sd, weights=weights, half_life=half_life) == pytest.approx(expected, abs=1e-14)


@check("I02")
def _i02():
    lam, phi = 2.6, 0.44
    rate = lambda t: lam * (phi if t < 45 else 1 - phi) / 45  # noqa: E731
    for s, H in [(0, 90), (30, 30), (40, 20), (60, 15)]:
        m = integrate.quad(rate, s, s + H, points=[45])[0]
        assert pi.goal_pressure(lam, H, start_minute=s, first_half_share=phi) == pytest.approx(stats.poisson.sf(0, m), abs=1e-12)


@check("I05")
def _i05():
    s, w = np.array([0.3, 0.2, 0.6, 0.1]), np.array([0.9, 0.5, 0.7, 1.0])
    q = w * s
    p_none = sum(np.prod([qq if b else 1 - qq for qq, b in zip(q, bits)]) for bits in itertools.product([0, 1], repeat=4) if not any(bits))
    p_any = sum(np.prod([qq if b else 1 - qq for qq, b in zip(q, bits)]) for bits in itertools.product([0, 1], repeat=4) if any(bits))
    assert pi.vulnerable_score(s, w) == pytest.approx(p_any, abs=1e-12) and p_any + p_none == pytest.approx(1)


@check("I07")
def _i07():
    for_hist, against_hist, half_life, prior = [3, 8, 4, 7, 6], [6, 2, 5, 3, 4], 4.5, 1.75
    decay = _chronological_decay(len(for_hist), half_life)
    attack = sum(w * value for w, value in zip(decay, for_hist))
    defence = sum(w * value for w, value in zip(decay, against_hist))
    expected = (attack - defence) / (attack + defence + 2 * prior)
    assert pi.territorial_dominance(for_hist, against_hist, half_life=half_life, prior=prior) == pytest.approx(expected, abs=1e-14)


@check("I10")
def _i10():
    goals, corners = [1, 0, 2, 1, 3], [4, 7, 3, 6, 8]
    league_goals, league_corners, weights, half_life = 1.35, 5.2, (0.65, 0.35), 5.5
    decay = _chronological_decay(len(goals), half_life)
    mean_goals = sum(w * value for w, value in zip(decay, goals)) / sum(decay)
    mean_corners = sum(w * value for w, value in zip(decay, corners)) / sum(decay)
    expected = (weights[0] * mean_goals / league_goals + weights[1] * mean_corners / league_corners) / sum(weights)
    assert pi.defensive_stress_index(
        goals, corners, league_goals, league_corners, weights=weights, half_life=half_life
    ) == pytest.approx(expected, abs=1e-14)


@check("I28")
def _i28():
    team, opponent, mu, prior, line = [6, 7, 4, 8], [5, 3, 7], 5.4, 4.25, 4.5
    attack = (sum(team) + prior * mu) / ((len(team) + prior) * mu)
    concede = (sum(opponent) + prior * mu) / ((len(opponent) + prior) * mu)
    lam = mu * attack * concede
    cutoff = math.floor(line)
    p_over = 1 - sum(math.exp(-lam) * lam**k / math.factorial(k) for k in range(cutoff + 1))
    result = pi.corner_pressure_index(team, opponent, mu, prior_matches=prior, line=line)
    assert result == pytest.approx({
        "cpi": attack * concede,
        "attack_ratio": attack,
        "opp_concede_ratio": concede,
        "expected_corners": lam,
        "p_over": p_over,
    }, abs=1e-13)


@check("I11")
def _i11():
    for d, lt, ll in [(1, 0.8, 0.6), (2, 1.1, 0.4), (1, 0.3, 0.9)]:
        r = pi.comeback_pressure(d, lt, ll)
        assert r["p_avoid_defeat"] == pytest.approx(stats.skellam.sf(d - 1, lt, ll), abs=1e-10)
        assert r["p_win"] == pytest.approx(stats.skellam.sf(d, lt, ll), abs=1e-10)


@check("I12")
def _i12():
    for ld, ll, lt in [(1, 0.6, 0.8), (2, 0.5, 1.2)]:
        r = pi.lead_protection_index(ld, ll, lt)
        assert r["p_win"] == pytest.approx(stats.skellam.sf(-ld, ll, lt), abs=1e-10)
        assert r["p_not_lose"] == pytest.approx(stats.skellam.sf(-ld - 1, ll, lt), abs=1e-10)


@check("I13")
def _i13():
    rng = np.random.default_rng(9)
    lead, lt, ll, mins = 1, 1.3, 1.0, 60
    tau, n, hits = mins / 90, 40000, 0
    for _ in range(n):
        t, l = 0.0, lead
        while True:
            t += rng.exponential(1 / (lt + ll))
            if t > tau:
                break
            l += -1 if rng.random() < lt / (lt + ll) else 1
            if l == 0:
                hits += 1
                break
    p = hits / n
    assert abs(pi.equalizer_risk(lead, lt, ll, mins) - p) < 4 * math.sqrt(p * (1 - p) / n)


@check("I14")
def _i14():
    rng = np.random.default_rng(10)
    lh, la, mins, n = 1.5, 1.0, 60, 200000
    th, ta = rng.exponential(1 / lh, n), rng.exponential(1 / la, n)
    tau = mins / 90
    p_home = np.mean((th < ta) & (th < tau))
    r = pi.next_goal_bias(lh, la, mins)
    assert abs(r["p_home_next"] - p_home) < 4 * math.sqrt(p_home * (1 - p_home) / n)


@check("I27")
def _i27():
    p_own, p_opp, f_own, f_opp = 0.13, 0.09, 0.61, 1.24

    # Integrate total match intensity over an independently modelled uniform
    # card time u. Before u the relative rate is 1; afterwards it is f.
    def average_relative_intensity(factor):
        return integrate.quad(lambda u: u + factor * (1 - u), 0.0, 1.0)[0]

    own = average_relative_intensity(f_own)
    opponent = average_relative_intensity(f_opp)
    expected = (1 - p_own - p_opp) + p_own * own + p_opp * opponent - 1
    assert pi.red_card_impact_index(
        p_own, p_opp, own_attack_factor=f_own, opp_attack_factor=f_opp
    ) == pytest.approx(expected, abs=1e-14)


@check("I29")
def _i29():
    c, mu, k = [3, 1, 4, 2, 5], 2.2, 4.0
    a, b = k * mu + sum(c), k + len(c)
    ref = 1 - sum(integrate.quad(lambda x: stats.poisson.pmf(j, x) * stats.gamma.pdf(x, a, scale=1 / b), 0, np.inf)[0] for j in range(3))
    assert pi.card_pressure_index(c, mu, prior_matches=k, line=2.5)["p_over"] == pytest.approx(ref, abs=1e-8)


@check("I30")
def _i30():
    r = pi.game_state_volatility(poisson_matrix(1.4, 1.1, 30))
    assert r["sd_goal_difference"] == pytest.approx(stats.skellam.std(1.4, 1.1), rel=1e-9)
    assert r["sd_total_goals"] == pytest.approx(math.sqrt(2.5), rel=1e-9)


@check("I32")
def _i32():
    M = poisson_matrix(1.3, 0.9, 10)
    assert pi.chaos_index(M) == pytest.approx(stats.entropy(M.ravel()) / math.log(M.size), abs=1e-12)


@check("I33")
def _i33():
    for k in (0, 1, 2):
        assert pi.dead_match_index(poisson_matrix(1.3, 0.9, 30), max_total=k) == pytest.approx(stats.poisson.cdf(k, 2.2), abs=1e-10)


@check("I34")
def _i34():
    corners, goals = [7, 4, 9, 5, 6], [1, 2, 1, 0, 2]
    league_ratio, prior_matches, prior_goals = 4.2, 3.5, 1.25
    pseudo_goals = prior_matches * prior_goals
    augmented_corners = sum(corners) + pseudo_goals * league_ratio
    augmented_goals = sum(goals) + pseudo_goals
    expected = math.log((augmented_corners / augmented_goals) / league_ratio)
    assert pi.false_pressure_index(
        corners,
        goals,
        league_ratio,
        prior_matches=prior_matches,
        prior_goals_per_match=prior_goals,
    ) == pytest.approx(expected, abs=1e-14)


def _beta_quad(s, n, a, b):
    lik = lambda p: p ** (a - 1 + s) * (1 - p) ** (b - 1 + n - s)  # noqa: E731
    Z = integrate.quad(lik, 0, 1)[0]
    return integrate.quad(lambda p: p * lik(p), 0, 1)[0] / Z


@check("I48")
def _i48():
    ht = [-1, -1, -2, 0, -1, 1, -1]
    ft = [0, -1, -1, 0, 1, 2, -2]
    r = pi.comeback_ability_rating(ht, ft, prior_a=2, prior_b=6)
    assert r["rating"] == pytest.approx(_beta_quad(2, 5, 2, 6), abs=1e-9)


@check("I49")
def _i49():
    ht = [1, 2, 1, 0, 1]
    ft = [1, 0, 2, 0, 0]
    r = pi.lead_retention_rating(ht, ft, prior_a=7, prior_b=3)
    assert r["rating"] == pytest.approx(_beta_quad(2, 4, 7, 3), abs=1e-9)


@check("I50")
def _i50():
    a, b, s = np.array([1.5, 1.2, 5.1, 4.0]), np.array([1.1, 1.6, 4.0, 5.5]), np.array([0.4, 0.4, 1.5, 1.5])
    assert pi.tactical_compatibility(a, b, scale=s) == pytest.approx(1 - cosine(a / s, b / s), abs=1e-12)


@check("I62")
def _i62():
    ht, ft = [1, 0, 2, 1], [2, 1, 3, 1]
    r = pi.goal_timing_profile(ht, ft, prior_a=4.5, prior_b=5.5)
    assert r["first_half_share"] == pytest.approx(_beta_quad(4, 7, 4.5, 5.5), abs=1e-9)


@check("I66")
def _i66():
    rng = np.random.default_rng(11)
    H, y, q, h = rng.normal(size=(40, 3)), rng.integers(0, 3, 40), rng.normal(size=3), 0.8
    mu, sd = H.mean(0), H.std(0)
    w = [math.exp(-sum(((H[i, j] - q[j]) / sd[j]) ** 2 for j in range(3)) / (2 * h * h)) for i in range(40)]
    ref = [sum(wi for wi, yi in zip(w, y) if yi == c) / sum(w) for c in range(3)]
    np.testing.assert_allclose(pi.historical_similarity_score(H, y, q, bandwidth=h)["probs"], ref, atol=1e-12)


# ---------------------------------------------------------------- match-state
@check("87")
def _87():
    rng = np.random.default_rng(12)
    T = rng.random((4, 4)); T /= T.sum(1, keepdims=True)
    p0 = np.array([0.1, 0.2, 0.3, 0.4])
    r = ms.markov_chain_match_state(p0, T, 7)
    np.testing.assert_allclose(r["distribution"], p0 @ np.linalg.matrix_power(T, 7), atol=1e-14)
    ns = linalg.null_space(T.T - np.eye(4))[:, 0]
    np.testing.assert_allclose(r["stationary"], ns / ns.sum(), atol=1e-10)


@check("89")
def _89():
    r = ms.score_state_ctmc(1.5, 1.1, max_goals=14)
    k = np.arange(14)
    ref = np.outer(stats.poisson.pmf(k, 1.5), stats.poisson.pmf(k, 1.1))
    np.testing.assert_allclose(r["score_matrix"][:14, :14], ref, atol=1e-10)


@check("90")
def _90():
    rng = np.random.default_rng(13)
    lh, la, rh, ra, fs, fo, n = 1.5, 1.1, 0.4, 0.3, 0.75, 1.35, 60000
    hw = np.zeros(n, bool); red_h = np.zeros(n, bool)
    for s in range(n):
        tc = rng.exponential(1 / (rh + ra))
        if tc < 1:
            home_red = rng.random() < rh / (rh + ra)
            red_h[s] = home_red
            m1h, m1a = lh * tc, la * tc
            if home_red:
                m2h, m2a = lh * fs * (1 - tc), la * fo * (1 - tc)
            else:
                m2h, m2a = lh * fo * (1 - tc), la * fs * (1 - tc)
            gh, ga = rng.poisson(m1h) + rng.poisson(m2h), rng.poisson(m1a) + rng.poisson(m2a)
        else:
            gh, ga = rng.poisson(lh), rng.poisson(la)
        hw[s] = gh > ga
    r = ms.red_card_state_model(lh, la, rh, ra, short_attack_factor=fs, opp_attack_factor=fo, max_goals=10)
    for est, mc in [(r["home"], hw.mean()), (r["p_home_red"], red_h.mean())]:
        assert abs(est - mc) < 4 * math.sqrt(mc * (1 - mc) / n)


@check("91")
def _91():
    a, b, p0, t = 3.0, 2.0, 0.8, 1.0
    Q = np.array([[-a, a], [b, -b]])
    occ = integrate.quad(lambda s: (np.array([p0, 1 - p0]) @ linalg.expm(Q * s))[0], 0, t)[0]
    r = ms.possession_state_model(a, b, 2.0, 1.5, p_home_start=p0, duration=t)
    assert r["expected_home_possession_time"] == pytest.approx(occ, abs=1e-10)
    assert r["expected_home_goals"] == pytest.approx(2.0 * occ, abs=1e-10)


@check("93")
def _93():
    l = (0.6, 0.5, 0.8, 0.6)
    G = 8
    pm = [stats.poisson.pmf(np.arange(G + 1), v) for v in l]
    res = lambda d: 0 if d > 0 else (1 if d == 0 else 2)  # noqa: E731
    ref = np.zeros((3, 3))
    for a, b, c, d in itertools.product(range(G + 1), repeat=4):
        ref[res(a - b), res(a + c - b - d)] += pm[0][a] * pm[1][b] * pm[2][c] * pm[3][d]
    r = ms.conditional_match_state(*l, max_goals=G)
    np.testing.assert_allclose(r["ht_ft"], ref / ref.sum(), atol=1e-12)


@check("99")
def _99():
    rng = np.random.default_rng(14)
    n = 200000
    shots = rng.poisson(13.0, n)
    goals = rng.binomial(shots, 0.11)
    r = ms.shot_intensity_model(13.0, 10.0, 0.11, 0.1, max_goals=12)
    marg = r["score_matrix"].sum(1)
    for k in range(4):
        p = np.mean(goals == k)
        assert abs(marg[k] - p) < 4 * math.sqrt(p * (1 - p) / n)
    sh = rng.poisson(rng.gamma(1 / 0.2, 13.0 * 0.2, n))  # Gamma-mixed shots, α = 0.2
    g2 = rng.binomial(sh, 0.11)
    m2 = ms.shot_intensity_model(13.0, 10.0, 0.11, 0.1, shot_dispersion=0.2, max_goals=12)["score_matrix"].sum(1)
    for k in range(3):
        p = np.mean(g2 == k)
        assert abs(m2[k] - p) < 4 * math.sqrt(p * (1 - p) / n) + 1e-4


@check("100")
def _100():
    rng = np.random.default_rng(15)
    n = 200000
    shots = rng.poisson(12.0, n)
    sot = rng.binomial(shots, 0.35)
    goals = rng.binomial(sot, 0.3)
    saved = sot - goals
    r = ms.shots_on_target_intensity(12.0, 0.35, 0.3)
    assert abs(sot.mean() - r["sot_rate"]) < 4 * math.sqrt(r["sot_rate"] / n)
    assert abs(goals.mean() - r["goal_rate"]) < 4 * math.sqrt(r["goal_rate"] / n)
    p1 = np.mean(goals >= 1)
    assert abs(p1 - r["p_at_least_one_goal"]) < 4 * math.sqrt(p1 * (1 - p1) / n)
    assert abs(np.corrcoef(goals, saved)[0, 1]) < 0.01  # independence of the colours


@check("104")
def _104():
    lh, la, rh, ra, short, opponent, G = 1.45, 1.05, 0.32, 0.21, 0.72, 1.28, 8

    def clipped_poisson(mean):
        values = stats.poisson.pmf(np.arange(G + 1), mean)
        values[-1] = stats.poisson.sf(G - 1, mean)
        return values

    def score_matrix(home_mean, away_mean):
        return np.outer(clipped_poisson(home_mean), clipped_poisson(away_mean))

    total_red = rh + ra
    baseline_matrix = score_matrix(lh, la)
    no_card = math.exp(-total_red) * baseline_matrix

    def home_red_at(t):
        return rh * math.exp(-total_red * t) * score_matrix(
            lh * (t + short * (1 - t)), la * (t + opponent * (1 - t))
        )

    def away_red_at(t):
        return ra * math.exp(-total_red * t) * score_matrix(
            lh * (t + opponent * (1 - t)), la * (t + short * (1 - t))
        )

    with_cards_matrix = no_card + integrate.quad_vec(home_red_at, 0.0, 1.0, epsabs=1e-12)[0]
    with_cards_matrix += integrate.quad_vec(away_red_at, 0.0, 1.0, epsabs=1e-12)[0]

    def markets(matrix):
        home, away = np.indices(matrix.shape)
        return {
            "home": float(matrix[home > away].sum()),
            "draw": float(matrix[home == away].sum()),
            "away": float(matrix[home < away].sum()),
            "over_2_5": float(matrix[home + away > 2].sum()),
            "btts": float(matrix[(home > 0) & (away > 0)].sum()),
        }

    expected_with, expected_base = markets(with_cards_matrix), markets(baseline_matrix)
    expected_delta = {key: expected_with[key] - expected_base[key] for key in expected_with}
    result = ms.card_impact_model(
        lh, la, rh, ra, short_attack_factor=short, opp_attack_factor=opponent, max_goals=G
    )
    assert result["with_cards"] == pytest.approx(expected_with, abs=2e-11)
    assert result["baseline"] == pytest.approx(expected_base, abs=2e-11)
    assert result["delta"] == pytest.approx(expected_delta, abs=2e-11)


def test_verified_set_matches_registry_3c():
    recorded = {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3C" and s["math_state"] == reg.VI}
    manifest = Path(__file__).resolve().parents[2] / "docs/science/verification/E01_SYNTHETIC_EVIDENCE.json"
    synthetic = set(json.loads(manifest.read_text(encoding="utf-8"))["batches"]["3C"])
    assert recorded.isdisjoint(synthetic)
    assert set(CHECKS) == recorded | synthetic


@pytest.mark.parametrize("sid", sorted(CHECKS))
def test_independent_reference_3c(sid):
    CHECKS[sid]()
