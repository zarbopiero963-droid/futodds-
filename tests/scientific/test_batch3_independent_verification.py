"""Independent mathematical verification of Batch 3 slots marked VERIFIED_INDEPENDENT.

Each check compares the FUTODDS code with a reference that does not call the
code under test: SciPy, closed forms, brute-force enumeration, finite
differences or an independent recode. Slots without such a reference stay
SPEC_DOCUMENTED in futodds.science.batch3_registry. Mathematical agreement
is not predictive validation.
"""

from __future__ import annotations

import json

import itertools
import math

import numpy as np
import pytest
from pathlib import Path
from scipy import linalg, optimize, stats
from scipy.cluster.hierarchy import linkage
from scipy.cluster.vq import kmeans2
from scipy.sparse.csgraph import laplacian

from futodds.science import batch3_registry as reg
from futodds.science import market_engines_b3 as mk
from futodds.science import ml_models as ml
from futodds.science import model_selection as ms
from futodds.science import monte_carlo_ext as mc
from futodds.science import player_models as pm
from futodds.science.distributions import dixon_coles_tau, independent_poisson_score_matrix
from tests.science.batch3_fixtures import binary_data, ordinal_data, three_model_probs

pytestmark = pytest.mark.fast
CHECKS: dict[str, callable] = {}


def check(sid):
    def deco(f):
        CHECKS[sid] = f
        return f
    return deco


def _exact_home_win(lh, la, G=60):
    k = np.arange(G)
    ph, pa = stats.poisson.pmf(k, lh), stats.poisson.pmf(k, la)
    return float(sum(ph[i] * pa[j] for i in range(G) for j in range(i)))


@check("151")
def _151():
    X, y = binary_data()
    m = ml.logistic_regression_fit(X, y, l2=0.5)
    ref = optimize.minimize(lambda b: ml.logistic_penalised_nll(b, X, y, 0.5), np.zeros(3), method="BFGS", options={"gtol": 1e-10})
    np.testing.assert_allclose(np.r_[m["intercept"], m["coef"]], ref.x, atol=1e-5)


@check("152")
def _152():
    X, y = ordinal_data(120)
    Z = np.hstack([np.ones((120, 1)), X])
    Y = np.eye(3)[y]
    th = np.random.default_rng(0).normal(size=8)
    f, g = ml.multinomial_logistic_loss_grad(th, Z, Y, np.ones(120), 0.3, 3)
    num = optimize.approx_fprime(th, lambda t: ml.multinomial_logistic_loss_grad(t, Z, Y, np.ones(120), 0.3, 3)[0], 1e-6)
    np.testing.assert_allclose(g, num, rtol=1e-4, atol=1e-4)
    m = ml.multinomial_logistic_fit(X, y, 3)
    W = m["W"]
    S = Z @ W
    ref = np.exp(S) / np.exp(S).sum(axis=1, keepdims=True)
    np.testing.assert_allclose(ml.multinomial_logistic_predict_proba(m, X), ref, atol=1e-12)


@check("153")
def _153():
    cuts, beta = np.array([-0.5, 0.7]), np.array([0.8, -0.3])
    X = np.random.default_rng(1).normal(size=(50, 2))
    P = ml.ordinal_logit_proba_from_params(cuts, beta, X)
    eta = X @ beta
    F = lambda c: 1 / (1 + np.exp(-(c - eta)))
    ref = np.column_stack([F(cuts[0]), F(cuts[1]) - F(cuts[0]), 1 - F(cuts[1])])
    np.testing.assert_allclose(P, ref, atol=1e-14)


@check("156")
def _156():
    rng = np.random.default_rng(2)
    g, h, lam = rng.normal(size=30), rng.random(30) + 0.1, 1.3
    G, H = g.sum(), h.sum()
    obj = lambda w: G * w + 0.5 * (H + lam) * w * w
    wref = optimize.minimize_scalar(obj).x
    assert abs(ml.second_order_leaf_weight(G, H, lam) - wref) < 1e-8
    GL, HL = g[:12].sum(), h[:12].sum()
    best = lambda G_, H_: -optimize.minimize_scalar(lambda w: G_ * w + 0.5 * (H_ + lam) * w * w).fun
    gain_ref = best(GL, HL) + best(G - GL, H - HL) - best(G, H)
    assert abs(ml.second_order_split_gain(GL, HL, G - GL, H - HL, lam) - gain_ref) < 1e-8


@check("158")
def _158():
    rng = np.random.default_rng(3)
    cats = rng.choice(list("abcd"), 60).tolist()
    yv = rng.random(60)
    perm = rng.permutation(60)
    out = ml.catboost_ordered_target_statistic(cats, yv, prior=0.4, a=2.0, permutation=perm)
    pos = {i: r for r, i in enumerate(perm)}
    for i in range(60):
        prev = [j for j in range(60) if pos[j] < pos[i] and cats[j] == cats[i]]
        ref = (sum(yv[j] for j in prev) + 2.0 * 0.4) / (len(prev) + 2.0)
        assert abs(out[i] - ref) < 1e-12


@check("159")
def _159():
    X, y = ordinal_data(200)
    m = ml.gaussian_naive_bayes_fit(X, y, 3, var_smoothing=0.0)
    ll = np.column_stack([stats.norm.logpdf(X, m["mu"][k], np.sqrt(m["var"][k])).sum(axis=1) + np.log(m["prior"][k]) for k in range(3)])
    ref = np.exp(ll - ll.max(axis=1, keepdims=True))
    ref /= ref.sum(axis=1, keepdims=True)
    np.testing.assert_allclose(ml.gaussian_naive_bayes_predict_proba(m, X), ref, atol=1e-12)


@check("161")
def _161():
    X, y = ordinal_data(40)
    Y = np.eye(3)[y]
    th = np.random.default_rng(4).normal(0, 0.5, 3 * 4 + 4 + 4 * 3 + 3)
    _, g = ml.mlp_loss_and_grad(th, X, Y, 4, 0.01)
    num = optimize.approx_fprime(th, lambda t: ml.mlp_loss_and_grad(t, X, Y, 4, 0.01)[0], 1e-7)
    np.testing.assert_allclose(g, num, rtol=1e-4, atol=1e-6)


@check("162")
def _162():
    X = np.random.default_rng(5).normal(size=(25, 3))
    np.testing.assert_allclose(ml.ward_hierarchical_clustering(X)[:, 2], linkage(X, "ward")[:, 2], atol=1e-10)


@check("163")
def _163():
    rng = np.random.default_rng(6)
    X = np.vstack([rng.normal(0, 1, (30, 2)), rng.normal(6, 1, (30, 2)), rng.normal([0, 8], 1, (30, 2))])
    init = X[[0, 30, 60]]
    r = ml.kmeans_fit(X, 3, init=init)
    C, lab = kmeans2(X, init.copy(), minit="matrix", iter=300)
    np.testing.assert_allclose(r["centers"], C, atol=1e-10)
    assert np.array_equal(r["labels"], lab)


@check("164")
def _164():
    n, n_classes, n_splits = 120, 3, 3
    X = np.arange(n, dtype=float)[:, None]
    y = np.tile(np.array([0, 1, 2, 0, 1]), 24)

    def prior_fit(X_train, y_train, classes):
        counts = np.bincount(y_train, minlength=classes).astype(float) + 1.0
        return counts / counts.sum()

    def reverse_fit(X_train, y_train, classes):
        return prior_fit(X_train, y_train, classes)[::-1]

    def uniform_fit(X_train, y_train, classes):
        return np.full(classes, 1.0 / classes)

    def constant_predict(model, X_test):
        return np.repeat(model[None, :], len(X_test), axis=0)

    candidates = {
        "prior": (prior_fit, constant_predict),
        "reverse": (reverse_fit, constant_predict),
        "uniform": (uniform_fit, constant_predict),
    }
    min_train = n // (n_splits + 1)
    horizon = (n - min_train) // n_splits
    expected = {}
    for name, (fit, predict) in candidates.items():
        fold_losses = []
        for split in range(n_splits):
            train_end = min_train + split * horizon
            test_end = train_end + horizon if split < n_splits - 1 else n
            train = np.arange(train_end)
            test = np.arange(train_end, test_end)
            probabilities = predict(fit(X[train], y[train], n_classes), X[test])
            fold_losses.append(-np.log(probabilities[np.arange(test.size), y[test]]).mean())
        expected[name] = float(np.mean(fold_losses))

    result = ml.automl_select(X, y, n_classes, candidates, n_splits=n_splits)
    expected_best = min(expected, key=lambda name: (expected[name], name))
    assert result["best"] == expected_best
    assert list(result["leaderboard"]) == sorted(expected, key=expected.get)
    for name, loss in expected.items():
        assert result["leaderboard"][name] == pytest.approx(loss, abs=1e-15)

    tied = {
        "z_uniform": (uniform_fit, constant_predict),
        "a_uniform": (uniform_fit, constant_predict),
    }
    assert ml.automl_select(X, y, n_classes, tied, n_splits=n_splits)["best"] == "a_uniform"


@check("166")
def _166():
    X, y = binary_data(120)
    ages = np.random.default_rng(7).integers(0, 4, 120)
    w = np.exp(-np.log(2) * ages)  # weights 1, 1/2, 1/4, 1/8
    np.testing.assert_allclose(ml.time_decay_weights(ages, math.log(2)), w, atol=1e-15)
    m = ml.time_decay_logistic_fit(X, y, ages, xi=math.log(2), l2=0.0)
    reps = (8 * w).round().astype(int)
    Xr, yr = np.repeat(X, reps, axis=0), np.repeat(y, reps)
    ref = ml.logistic_regression_fit(Xr, yr, l2=0.0)
    np.testing.assert_allclose(m["coef"], ref["coef"], atol=1e-7)


@check("172")
def _172():
    probs, y = three_model_probs(300)
    w = ms.meta_learner_weights(probs, y)["weights"]
    py = np.stack([p[np.arange(len(y)), y] for p in probs])
    f = lambda v: -np.sum(np.log(np.clip(v @ py, 1e-300, None)))
    ref = optimize.minimize(f, np.full(3, 1 / 3), method="SLSQP", bounds=[(0, 1)] * 3,
                            constraints=[{"type": "eq", "fun": lambda v: v.sum() - 1}], options={"ftol": 1e-14})
    assert f(w) <= ref.fun * (1 + 1e-7)
    np.testing.assert_allclose(w, ref.x, atol=2e-3)


@check("175")
def _175():
    probs, y = three_model_probs(360)
    leagues = np.repeat(np.array(["A", "B", "C"], dtype=object), [60, 120, 180])
    k = 75.0

    def simplex_opt(indices):
        py = np.stack([p[indices, y[indices]] for p in probs])

        def objective(weights):
            return -np.log(np.clip(weights @ py, 1e-300, None)).sum()

        result = optimize.minimize(
            objective,
            np.full(len(probs), 1 / len(probs)),
            method="SLSQP",
            bounds=[(0.0, 1.0)] * len(probs),
            constraints=[{"type": "eq", "fun": lambda weights: weights.sum() - 1.0}],
            options={"ftol": 1e-14, "maxiter": 2000},
        )
        assert result.success
        return result.x

    result = ms.league_specific_ensemble_weights(probs, y, leagues, shrinkage_k=k)
    global_ref = simplex_opt(np.arange(y.size))
    np.testing.assert_allclose(result["global_weights"], global_ref, atol=2e-3)

    for league in ("A", "B", "C"):
        indices = np.flatnonzero(leagues == league)
        alpha = indices.size / (indices.size + k)
        league_ref = simplex_opt(indices)
        shrunk_ref = alpha * league_ref + (1.0 - alpha) * global_ref
        actual = result["leagues"][league]
        assert actual["n"] == indices.size
        assert actual["alpha"] == pytest.approx(alpha, abs=0.0)
        np.testing.assert_allclose(actual["weights"], shrunk_ref, atol=2e-3)
        assert actual["weights"].sum() == pytest.approx(1.0, abs=1e-12)
        assert np.all(actual["weights"] >= 0.0)


@check("178")
def _178():
    rng = np.random.default_rng(178)
    n = 600
    best_loss = rng.normal(0.65, 0.06, n)

    def centred_difference(mean, scale):
        noise = rng.normal(0.0, scale, n)
        return noise - noise.mean() + mean

    losses = np.column_stack([
        best_loss,
        best_loss + centred_difference(0.0003, 0.020),
        best_loss + centred_difference(0.0400, 0.015),
        best_loss + centred_difference(0.0800, 0.020),
    ])
    names = ["baseline", "near_tie", "weaker", "weakest"]
    alpha = 0.05

    means = losses.mean(axis=0)
    best = int(np.argmin(means))
    assert best == 0
    others = [j for j in range(losses.shape[1]) if j != best]
    raw_p = [float(stats.ttest_1samp(losses[:, j] - losses[:, best], 0.0).pvalue)
             for j in others]
    order = np.argsort(raw_p, kind="mergesort")
    adjusted = np.empty(len(raw_p))
    running = 0.0
    for rank, position in enumerate(order):
        running = max(running, (len(raw_p) - rank) * raw_p[position])
        adjusted[position] = min(1.0, running)
    expected_keep = [names[best]] + [
        names[j] for j, p_value in zip(others, adjusted) if p_value >= alpha
    ]

    result = ms.automatic_model_selection(losses, names, alpha=alpha)
    assert result["best"] == names[best]
    for name, mean in zip(names, means):
        assert result["mean_loss"][name] == pytest.approx(mean, abs=1e-15)
    assert result["not_significantly_worse"] == expected_keep
    np.testing.assert_allclose(
        [result["holm_p_vs_best"][names[j]] for j in others],
        adjusted,
        rtol=0,
        atol=1e-12,
    )


@check("179")
def _179():
    rng = np.random.default_rng(8)
    a, b = rng.normal(1, 0.3, 200), rng.normal(1.05, 0.3, 200)
    d = a - b
    z = d.mean() / math.sqrt(np.var(d) / d.size)
    r = ms.diebold_mariano_test(a, b, hln_correction=False)
    assert abs(r["statistic"] - z) < 1e-12 and abs(r["p_value"] - 2 * stats.norm.sf(abs(z))) < 1e-12
    # h=1: HLN factor sqrt((T-1)/T) turns the population-variance z into the
    # one-sample Student t statistic exactly.
    t = stats.ttest_1samp(d, 0.0)
    r2 = ms.diebold_mariano_test(a, b)
    assert abs(r2["statistic"] - t.statistic) < 1e-10 and abs(r2["p_value"] - t.pvalue) < 1e-10


@check("180")
def _180():
    rng = np.random.default_rng(180)
    champion = rng.normal(0.72, 0.08, 800)
    loss_difference = rng.normal(-0.025, 0.015, champion.size)
    challenger = champion + loss_difference

    alpha = 0.01
    tolerance = 0.004
    t_ref = stats.ttest_1samp(loss_difference, 0.0)
    expected_win = bool(loss_difference.mean() < 0 and t_ref.pvalue < alpha)
    expected_promote = (
        champion.size >= 500
        and expected_win
        and 0.023 <= 0.020 + tolerance
    )
    result = ms.model_promotion_gate(
        champion,
        challenger,
        ece_champion=0.020,
        ece_challenger=0.023,
        alpha=alpha,
        ece_tolerance=tolerance,
        min_n=500,
    )
    assert result["n"] == champion.size
    assert result["mean_diff"] == pytest.approx(loss_difference.mean(), abs=1e-15)
    assert result["statistic"] == pytest.approx(t_ref.statistic, abs=1e-12)
    assert result["p_value"] == pytest.approx(t_ref.pvalue, abs=1e-12)
    assert result["challenger_wins"] is expected_win
    assert result["promote"] is expected_promote
    assert result["reasons"] == []

    short_champion = champion[:300]
    short_challenger = short_champion + 0.001
    blocked = ms.model_promotion_gate(
        short_champion,
        short_challenger,
        ece_champion=0.020,
        ece_challenger=0.031,
        alpha=alpha,
        ece_tolerance=tolerance,
        min_n=500,
    )
    assert blocked["promote"] is False
    assert blocked["reasons"] == [
        "n=300 < min_n=500",
        "no significant loss improvement",
        "calibration (ECE) degraded beyond tolerance",
    ]


@check("182")
def _182():
    r = mc.antithetic_control_variate_home_win(1.5, 1.1, n_pairs=40000, seed=1)
    assert abs(r["estimate"] - _exact_home_win(1.5, 1.1)) < 4 * r["std_error"]


@check("183")
def _183():
    M, _ = independent_poisson_score_matrix(1.4, 1.0, 12)
    r = mc.simulate_match_outcomes(M, n_sims=100_000, seed=2)
    g = np.arange(13)
    H, A = np.meshgrid(g, g, indexing="ij")
    Mn = M / M.sum()
    exact = {"home": Mn[H > A].sum(), "draw": Mn[H == A].sum(), "over_2_5": Mn[H + A > 2].sum(), "btts": Mn[(H > 0) & (A > 0)].sum()}
    for k, v in exact.items():
        assert abs(r["markets"][k]["p"] - v) < 4 * r["markets"][k]["mc_se"]


@check("186")
def _186():
    r = mc.conditional_mc_home_win(1.5, 1.1, n_sims=40000, seed=3)
    assert abs(r["estimate"] - _exact_home_win(1.5, 1.1)) < 4 * r["std_error"]


@check("204")
def _204():
    r = mk.clean_sheet_engine(1.3, 0.9, model="independent_poisson", max_goals=20)
    assert abs(r["p_home_clean_sheet"] - math.exp(-0.9)) < 1e-12 and abs(r["p_away_clean_sheet"] - math.exp(-1.3)) < 1e-12
    rho = -0.1
    rd = mk.clean_sheet_engine(1.3, 0.9, model="dixon_coles", rho=rho, max_goals=20)
    k = np.arange(21)
    ph, pa = stats.poisson.pmf(k, 1.3), stats.poisson.pmf(k, 0.9)
    tau = lambda i, j: {(0, 0): 1 - 1.3 * 0.9 * rho, (1, 0): 1 + 0.9 * rho, (0, 1): 1 + 1.3 * rho, (1, 1): 1 - rho}.get((i, j), 1.0)
    full = np.array([[tau(i, j) * ph[i] * pa[j] for j in k] for i in k])
    full /= full.sum()
    assert abs(rd["p_home_clean_sheet"] - full[:, 0].sum()) < 1e-12


@check("205")
def _205():
    r = mk.win_to_nil_engine(1.3, 0.9, model="independent_poisson", max_goals=25)
    assert abs(r["p_away_win_to_nil"] - math.exp(-1.3) * (1 - math.exp(-0.9))) < 1e-12


@check("209")
def _209():
    M, _ = independent_poisson_score_matrix(1.3, 0.9, 25)
    r = mk.goal_threshold_engine(M, max_threshold=5)
    for k in range(1, 6):
        assert abs(r["home"][k]["p"] - stats.poisson.sf(k - 1, 1.3)) < 1e-12
        assert abs(r["total"][k]["p"] - stats.poisson.sf(k - 1, 2.2)) < 1e-12


@check("213")
def _213():
    M, _ = independent_poisson_score_matrix(1.6, 1.0, 10)
    M = M / M.sum()
    pab = sum(M[i, j] for i in range(11) for j in range(11) if i > j and i > 0 and j > 0)
    pb = sum(M[i, j] for i in range(11) for j in range(11) if i > 0 and j > 0)
    r = mk.conditional_event_engine(M, "home_win", "btts")
    assert abs(r["p_a_given_b"] - pab / pb) < 1e-14


@check("260")
def _260():
    from futodds.science.money import portfolio_variance
    S = np.array([[0.04, 0.01, 0.0], [0.01, 0.09, -0.02], [0.0, -0.02, 0.16]])
    w = np.array([0.2, 0.5, 0.3])
    assert abs(mk.portfolio_standard_deviation(w, S) - math.sqrt(portfolio_variance(w, S))) < 1e-15
    R = np.random.default_rng(9).multivariate_normal(np.zeros(3), S, size=400_000)
    assert abs(mk.portfolio_standard_deviation(w, S) - (R @ w).std()) < 2e-3


@check("301")
def _301():
    class Tree:
        def __init__(self, importances):
            self.importances = np.asarray(importances, dtype=float)

    rows = np.array([[0.3, 0.1, 0.0], [0.2, 0.4, 0.1], [0.5, 0.2, 0.2]])
    result = ms.tree_feature_importance({"trees": [Tree(row) for row in rows]})
    reference = np.array([sum(row[j] for row in rows) / len(rows) for j in range(rows.shape[1])])
    reference /= sum(reference)
    np.testing.assert_allclose(result, reference, rtol=0, atol=1e-15)


@check("303")
def _303():
    probs, y = three_model_probs(200)
    r = ms.model_contribution_shapley(probs, y)
    M = 3
    from futodds.science.b3_common import multiclass_log_loss
    v = lambda S: 0.0 if not S else math.log(3) - multiclass_log_loss(np.mean([probs[i] for i in S], axis=0), y)
    ref = np.zeros(M)
    perms = list(itertools.permutations(range(M)))
    for p in perms:
        for pos, i in enumerate(p):
            ref[i] += v(sorted(p[: pos + 1])) - v(sorted(p[:pos]))
    np.testing.assert_allclose(r["shapley"], ref / len(perms), atol=1e-12)


@check("304")
def _304():
    rng = np.random.default_rng(304)
    X = rng.normal(size=(80, 3))
    y = (X[:, 0] - 0.4 * X[:, 1] > 0).astype(int)

    def predictor(values):
        score = 1.3 * values[:, 0] - 0.6 * values[:, 1]
        p1 = 1 / (1 + np.exp(-score))
        return np.column_stack([1 - p1, p1])

    repeats, seed = 4, 91
    result = ms.permutation_feature_importance(predictor, X, y, n_repeats=repeats, seed=seed)
    baseline_probs = predictor(X)
    baseline = float(-np.mean(np.log(np.clip(baseline_probs[np.arange(y.size), y], 1e-15, 1))))
    ref_rng = np.random.default_rng(seed)
    deltas = np.empty((X.shape[1], repeats))
    for feature in range(X.shape[1]):
        for repeat in range(repeats):
            permuted = X.copy()
            order = ref_rng.permutation(X.shape[0])
            permuted[:, feature] = X[order, feature]
            probabilities = predictor(permuted)
            loss = float(-np.mean(np.log(np.clip(probabilities[np.arange(y.size), y], 1e-15, 1))))
            deltas[feature, repeat] = loss - baseline
    assert result["baseline_log_loss"] == pytest.approx(baseline, abs=1e-15)
    np.testing.assert_allclose(result["mean"], deltas.mean(axis=1), rtol=0, atol=1e-15)
    np.testing.assert_allclose(result["std"], deltas.std(axis=1, ddof=1), rtol=0, atol=1e-15)


@check("306")
def _306():
    probs, y = three_model_probs(400)
    clim = np.array([0.4, 0.3, 0.3])
    r = ms.market_predictability(probs[0], y, climatology=clim)
    assert abs(r["normalised_entropy"] - stats.entropy(clim) / math.log(3)) < 1e-14
    ll = -np.mean(np.log(probs[0][np.arange(len(y)), y]))
    llc = -np.mean(np.log(clim[y]))
    assert abs(r["skill_score"] - (1 - ll / llc)) < 1e-12


@check("317")
def _317():
    rng = np.random.default_rng(317)
    y = rng.integers(0, 3, 60)
    champion = rng.dirichlet([2.0, 2.0, 2.0], size=y.size)
    challenger = champion.copy()
    challenger[np.arange(y.size), y] += 0.08
    challenger /= challenger.sum(axis=1, keepdims=True)
    block, seed = 7, 44
    result = ms.champion_challenger_backtest(champion, challenger, y, block=block, seed=seed)
    loss_c = -np.log(np.clip(champion[np.arange(y.size), y], 1e-15, 1))
    loss_d = -np.log(np.clip(challenger[np.arange(y.size), y], 1e-15, 1))
    difference = loss_d - loss_c
    centred = difference - difference.mean()
    variance = centred @ centred / difference.size
    statistic = difference.mean() / math.sqrt(variance / difference.size) * math.sqrt((difference.size - 1) / difference.size)
    p_value = 2 * stats.t.sf(abs(statistic), df=difference.size - 1)
    ref_rng = np.random.default_rng(seed)
    blocks_needed = math.ceil(difference.size / block)
    starts = ref_rng.integers(0, difference.size - block + 1, size=(2000, blocks_needed))
    indices = (starts[:, :, None] + np.arange(block)).reshape(2000, -1)[:, :difference.size]
    interval = np.quantile(difference[indices].mean(axis=1), [0.025, 0.975])
    assert result["log_loss_champion"] == pytest.approx(loss_c.mean(), abs=1e-15)
    assert result["log_loss_challenger"] == pytest.approx(loss_d.mean(), abs=1e-15)
    assert result["dm"]["statistic"] == pytest.approx(statistic, rel=1e-12)
    assert result["dm"]["p_value"] == pytest.approx(p_value, rel=1e-12)
    np.testing.assert_allclose(result["mean_diff_ci95"], interval, rtol=0, atol=1e-15)


@check("318")
def _318():
    p = np.array([0.01, 0.04, 0.03, 0.2])
    m = p.size
    order = np.argsort(p)
    ref = np.empty(m)
    for r_, i in enumerate(order):
        ref[i] = min(1, max((m - k) * p[order[k]] for k in range(r_ + 1)))
    np.testing.assert_allclose(ms.holm_adjust(p), ref)


@check("319")
def _319():
    performance = np.array([
        [0.9, 0.4, 0.7], [0.8, 0.5, 0.6], [0.2, 0.8, 0.5], [0.3, 0.9, 0.4],
        [0.7, 0.3, 0.8], [0.6, 0.2, 0.9], [0.1, 0.7, 0.3], [0.4, 0.6, 0.2],
    ])
    result = ms.probability_of_backtest_overfitting(performance, n_splits=4)
    blocks = np.array_split(np.arange(performance.shape[0]), 4)
    logits = []
    for selected in itertools.combinations(range(4), 2):
        inside = np.concatenate([blocks[i] for i in selected])
        outside = np.concatenate([blocks[i] for i in range(4) if i not in selected])
        best = int(np.argmax([sum(performance[row, col] for row in inside) / inside.size
                              for col in range(performance.shape[1])]))
        oos = np.array([sum(performance[row, col] for row in outside) / outside.size
                        for col in range(performance.shape[1])])
        rank = stats.rankdata(oos)[best]
        relative_rank = rank / (performance.shape[1] + 1)
        logits.append(math.log(relative_rank / (1 - relative_rank)))
    logits = np.asarray(logits)
    np.testing.assert_allclose(result["logits"], logits, rtol=0, atol=1e-15)
    assert result["pbo"] == pytest.approx(np.mean(logits <= 0), abs=0)
    assert result["n_combinations"] == len(logits)


@check("45")
def _45():
    rng = np.random.default_rng(10)
    t = np.sort(rng.uniform(0, 200, 15))
    yv = rng.normal(size=15)
    q = np.array([50.0, 210.0])
    r = pm.gaussian_process_team_strength(t, yv, q, variance=0.8, length_scale=40, noise=0.3, prior_mean=0.1)
    k = lambda a, b: 0.8 * np.exp(-0.5 * ((a[:, None] - b[None, :]) / 40) ** 2)
    Kinv = np.linalg.inv(k(t, t) + 0.09 * np.eye(15))
    mu = 0.1 + k(t, q).T @ Kinv @ (yv - 0.1)
    cov = k(q, q) - k(t, q).T @ Kinv @ k(t, q)
    np.testing.assert_allclose(r["mean"], mu, atol=1e-10)
    np.testing.assert_allclose(r["cov"], cov, atol=1e-10)
    lml = stats.multivariate_normal(np.full(15, 0.1), k(t, t) + 0.09 * np.eye(15)).logpdf(yv)
    assert abs(r["log_marginal_likelihood"] - lml) < 1e-9


@check("117")
def _117():
    r_, s, q, rep = np.array([80, 70, 65.0]), np.array([0.5, 0.3, 0.2]), np.array([0.3, 0.6, 0.1]), np.array([60, 66, 64.0])
    ev = 0.0
    for pat in itertools.product([0, 1], repeat=3):
        pr = np.prod([q[i] if pat[i] else 1 - q[i] for i in range(3)])
        ev += pr * sum(s[i] * (rep[i] - r_[i]) for i in range(3) if pat[i])
    assert abs(pm.suspension_impact(r_, s, q, rep)["expected_delta_strength"] - ev) < 1e-12


@check("118")
def _118():
    r_, m = np.array([80, 70, 60.0]), np.array([90, 45, 10.0])
    assert abs(pm.lineup_strength(r_, m) - np.average(r_, weights=m)) < 1e-12


@check("119")
def _119():
    rng = np.random.default_rng(11)
    r_ = rng.uniform(50, 90, 14)
    p = np.r_[np.full(9, 1.0), np.full(5, 0.4)]
    sims = (rng.random((200_000, 14)) < p)
    S = (sims * r_).sum(axis=1) / 11
    e = pm.lineup_sniper_expected_strength(r_, p)
    assert abs(S.mean() - e["expected_strength"]) < 4 * S.std() / math.sqrt(S.size)
    assert abs(S.var() - e["variance"]) / e["variance"] < 0.02


@check("120")
def _120():
    ratings = [0.8, 1.1, -0.2, 0.5, 1.4, 0.1]
    probabilities = [0.9, 0.8, 0.65, 0.35, 0.2, 0.1]
    starters = [0, 3, 4]
    n_starters = 3

    expected_strength = sum(p * r for p, r in zip(probabilities, ratings)) / n_starters
    variance = sum(p * (1 - p) * r * r for p, r in zip(probabilities, ratings)) / n_starters**2
    official_strength = sum(ratings[i] for i in starters) / n_starters
    delta = official_strength - expected_strength
    result = pm.expected_vs_official_lineup(
        ratings, probabilities, starters, n_starters=n_starters
    )
    expected_scalars = {
        "official_strength": official_strength,
        "expected_strength": expected_strength,
        "delta": delta,
        "z": delta / math.sqrt(variance),
    }
    for key, value in expected_scalars.items():
        assert result[key] == pytest.approx(value, abs=1e-14)
    assert result["surprise_starters"] == [3, 4]
    assert result["surprise_absentees"] == [1, 2]


@check("121")
def _121():
    x, m = np.array([3.0, 1.0, 0.5]), np.array([900, 300, 50.0])
    r = pm.player_xg_contribution(x, m, team_xg=10.0, prior_minutes=450)
    w = m / (m + 450)
    np.testing.assert_allclose(r["xg_share_shrunk"], w * x / 10 + (1 - w) / 3, atol=1e-15)
    np.testing.assert_allclose(r["xg_per90"], 90 * x / m, atol=1e-15)


@check("122")
def _122():
    rng = np.random.default_rng(12)
    X = rng.random((40, 6))
    d = rng.normal(size=40)
    ref = linalg.lstsq(np.vstack([X, math.sqrt(2.0) * np.eye(6)]), np.r_[d, np.zeros(6)])[0]
    np.testing.assert_allclose(pm.player_elo_contribution(d, X, ridge=2.0), ref, atol=1e-10)


@check("123")
def _123():
    r = pm.missing_player_impact([80, 70, 60], [0.5, 0.3, 0.2], [0, 2], [65, 55], elasticity=0.01)
    d = 0.5 * (65 - 80) + 0.2 * (55 - 60)
    assert abs(r["delta_strength"] - d) < 1e-12 and abs(r["lambda_multiplier"] - math.exp(0.01 * d)) < 1e-15


@check("124")
def _124():
    rng = np.random.default_rng(13)
    A = np.repeat([1, 1, 0, 0], 10)
    B = np.repeat([1, 0, 1, 0], 10)
    y = 0.3 * A + 0.2 * B + 0.7 * A * B + rng.normal(0, 0.1, 40)
    D = np.column_stack([np.ones(40), A, B, A * B])
    coef = np.linalg.lstsq(D, y, rcond=None)[0]
    r = pm.player_pair_synergy(y, (A == 1) & (B == 1), (A == 1) & (B == 0), (A == 0) & (B == 1))
    assert abs(r["synergy"] - coef[3]) < 1e-12


@check("125")
def _125():
    rng = np.random.default_rng(14)
    W = rng.random((7, 7))
    W = W + W.T
    np.fill_diagonal(W, 0)
    ref = linalg.eigh(laplacian(W), eigvals_only=True)[1]
    assert abs(pm.network_synergy(W)["algebraic_connectivity"] - ref) < 1e-10


@check("126")
def _126():
    rng = np.random.default_rng(15)
    A = (rng.random((6, 6)) > 0.5).astype(float)
    A = np.triu(A, 1); A = A + A.T
    At = A + np.eye(6)
    d = At.sum(axis=1)
    ref = np.array([[At[i, j] / math.sqrt(d[i] * d[j]) for j in range(6)] for i in range(6)])
    np.testing.assert_allclose(pm.gcn_normalised_adjacency(A), ref, atol=1e-15)


@check("127")
def _127():
    rng = np.random.default_rng(16)
    C = rng.integers(0, 20, (8, 6)).astype(float)
    tot = C.sum()
    P = C / tot
    pr, pc = P.sum(axis=1), P.sum(axis=0)
    ref = np.zeros_like(C)
    for i in range(8):
        for j in range(6):
            if C[i, j] > 0:
                ref[i, j] = max(0.0, math.log(P[i, j] / (pr[i] * pc[j])))
    U, S, _ = linalg.svd(ref)
    E = pm.player_embeddings_ppmi_svd(C, 3)
    np.testing.assert_allclose(E @ E.T, (U[:, :3] * S[:3]) @ U[:, :3].T, atol=1e-10)


def test_verified_set_matches_registry():
    recorded = {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3A" and s["math_state"] == reg.VI}
    manifest = Path(__file__).resolve().parents[2] / "docs/science/verification/E01_SYNTHETIC_EVIDENCE.json"
    synthetic = set(json.loads(manifest.read_text(encoding="utf-8"))["batches"]["3A"])
    assert recorded.isdisjoint(synthetic)
    assert set(CHECKS) == recorded | synthetic


@pytest.mark.parametrize("sid", sorted(CHECKS, key=lambda s: (len(s), s)))
def test_independent_reference(sid):
    CHECKS[sid]()


def test_promotion_rejects_invalid_calibration_inputs():
    from futodds.science.b3_common import ScienceBatch3Error

    champion = np.full(12, 0.7)
    challenger = champion - np.linspace(0.01, 0.04, champion.size)
    valid = dict(ece_champion=0.02, ece_challenger=0.02, ece_tolerance=0.005, min_n=10)
    assert ms.model_promotion_gate(champion, challenger, **valid)["promote"]
    for field in ("ece_champion", "ece_challenger", "ece_tolerance"):
        for bad in (float("nan"), float("inf"), -0.01, 1.01):
            with pytest.raises(ScienceBatch3Error, match=field):
                ms.model_promotion_gate(champion, challenger, **{**valid, field: bad})
    with pytest.raises(ScienceBatch3Error, match="min_n"):
        ms.model_promotion_gate(champion, challenger, **{**valid, "min_n": 0})
