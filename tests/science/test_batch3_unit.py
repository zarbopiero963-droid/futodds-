"""FAST unit tests: one distinct pytest node per Batch 3 slot (synthetic data)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import batch3_registry as reg
from futodds.science import market_engines_b3 as mk
from futodds.science import ml_models as ml
from futodds.science import model_selection as ms
from futodds.science import monte_carlo_ext as mc
from futodds.science import player_models as pm
from futodds.science.b3_common import multiclass_log_loss
from tests.science.batch3_fixtures import binary_data, ordinal_data, simplex_ok, three_model_probs

pytestmark = pytest.mark.fast
UNIT: dict[str, callable] = {}


def unit(sid):
    def deco(f):
        UNIT[sid] = f
        return f
    return deco


@unit("151")
def _151():
    X, y = binary_data()
    m = ml.logistic_regression_fit(X, y)
    assert m["converged"] and m["coef"][0] > 1.0 and m["coef"][1] < -0.4
    assert simplex_ok(ml.logistic_regression_predict_proba(m, X))


@unit("152")
def _152():
    X, y = ordinal_data()
    m = ml.multinomial_logistic_fit(X[:400], y[:400], 3)
    P = ml.multinomial_logistic_predict_proba(m, X[400:])
    assert simplex_ok(P) and multiclass_log_loss(P, y[400:]) < math.log(3)


@unit("153")
def _153():
    X, y = ordinal_data()
    m = ml.ordinal_logit_fit(X, y, 3)
    assert np.all(np.diff(m["cuts"]) > 0) and m["beta"][0] > 0.5 and m["beta"][1] < 0
    assert simplex_ok(ml.ordinal_logit_predict_proba(m, X))


def _boost_check(fit):
    X, y = ordinal_data()
    m = fit(X[:400], y[:400], 3)
    P = ml.boosted_predict_proba(m, X[400:])
    assert simplex_ok(P) and multiclass_log_loss(P, y[400:]) < math.log(3)


@unit("154")
def _154():
    X, y = ordinal_data()
    m = ml.random_forest_fit(X[:400], y[:400], 3, n_trees=15, seed=3)
    P = ml.random_forest_predict_proba(m, X[400:])
    assert simplex_ok(P) and multiclass_log_loss(P, y[400:]) < math.log(3)
    np.testing.assert_allclose(P, ml.random_forest_predict_proba(ml.random_forest_fit(X[:400], y[:400], 3, n_trees=15, seed=3), X[400:]))


@unit("155")
def _155():
    _boost_check(lambda X, y, K: ml.gradient_boosting_fit(X, y, K, n_rounds=15))


@unit("156")
def _156():
    _boost_check(lambda X, y, K: ml.xgboost_fit(X, y, K, n_rounds=10, learning_rate=0.1))


@unit("157")
def _157():
    _boost_check(lambda X, y, K: ml.lightgbm_fit(X, y, K, n_rounds=10, num_leaves=6))


@unit("158")
def _158():
    _boost_check(lambda X, y, K: ml.catboost_fit(X, y, K, n_rounds=10, depth=2))
    ts = ml.catboost_ordered_target_statistic(["a", "b", "a", "a"], [1, 0, 0, 1], prior=0.5, a=1.0)
    np.testing.assert_allclose(ts, [0.5, 0.5, 0.75, 0.5])


@unit("159")
def _159():
    X, y = ordinal_data()
    m = ml.gaussian_naive_bayes_fit(X, y, 3)
    assert simplex_ok(ml.gaussian_naive_bayes_predict_proba(m, X)) and abs(m["prior"].sum() - 1) < 1e-12


@unit("160")
def _160():
    X, y = binary_data()
    s = ml.sgd_logistic_fit(X, y, alpha=1e-6, n_epochs=20)
    assert s["coef"][0] > 1.0 and s["coef"][1] < -0.4 and s["n_updates"] == 20 * len(y)


@unit("161")
def _161():
    X, y = ordinal_data()
    m = ml.mlp_fit(X[:400], y[:400], 3, hidden=4, l2=1e-2)
    P = ml.mlp_predict_proba(m, X[400:])
    assert simplex_ok(P) and multiclass_log_loss(P, y[400:]) < math.log(3)


@unit("162")
def _162():
    X = np.vstack([np.zeros((5, 2)), np.full((5, 2), 10.0)]) + np.random.default_rng(0).normal(0, 0.1, (10, 2))
    lab = ml.cut_linkage(ml.ward_hierarchical_clustering(X), 2)
    assert len(set(lab[:5])) == 1 and len(set(lab[5:])) == 1 and lab[0] != lab[5]


@unit("163")
def _163():
    X = np.vstack([np.zeros((20, 2)), np.full((20, 2), 5.0)]) + np.random.default_rng(1).normal(0, 0.2, (40, 2))
    r = ml.kmeans_fit(X, 2, seed=0)
    assert len(set(r["labels"][:20])) == 1 and r["labels"][0] != r["labels"][-1]


@unit("164")
def _164():
    X, y = ordinal_data(300)
    c = {"mnl": (ml.multinomial_logistic_fit, ml.multinomial_logistic_predict_proba),
         "nb": (ml.gaussian_naive_bayes_fit, ml.gaussian_naive_bayes_predict_proba)}
    r = ms_res = ml.automl_select(X, y, 3, c, n_splits=3)
    assert r["best"] in c and list(ms_res["leaderboard"].values()) == sorted(r["leaderboard"].values())
    for tr, te in ml.chronological_folds(300, 3):
        assert tr.max() < te.min()


@unit("165")
def _165():
    r = ml.tpe_minimize(lambda x: (x[0] - 0.3) ** 2 + (x[1] + 1) ** 2, [(-2, 2), (-2, 2)], n_trials=60, seed=0)
    assert r["best_value"] < 0.2 and np.all(np.abs(r["history_x"]) <= 2)


@unit("166")
def _166():
    w = ml.time_decay_weights([0, 10, 100], 0.01)
    np.testing.assert_allclose(w, np.exp(-0.01 * np.array([0, 10, 100])))
    X, y = binary_data()
    a = ml.time_decay_logistic_fit(X, y, np.zeros(len(y)), xi=0.5)
    b = ml.logistic_regression_fit(X, y)
    np.testing.assert_allclose(a["coef"], b["coef"], atol=1e-10)


@unit("171")
def _171():
    probs, y = three_model_probs()
    r = ms.chronological_stacking(probs, y, n_folds=3)
    sc = r["first_scored_row"]
    assert sc > 0 and np.all(np.isnan(r["oos_probs"][:sc])) and simplex_ok(r["oos_probs"][sc:])


@unit("172")
def _172():
    probs, y = three_model_probs()
    w = ms.meta_learner_weights(probs, y)["weights"]
    assert abs(w.sum() - 1) < 1e-9 and w[0] > w[2]


@unit("175")
def _175():
    probs, y = three_model_probs()
    lg = np.where(np.arange(len(y)) % 2 == 0, "A", "B")
    r = ms.league_specific_ensemble_weights(probs, y, lg, shrinkage_k=100)
    for v in r["leagues"].values():
        assert abs(v["weights"].sum() - 1) < 1e-9 and 0 < v["alpha"] < 1


@unit("178")
def _178():
    rng = np.random.default_rng(0)
    L = np.column_stack([rng.normal(1.0, 0.1, 300), rng.normal(1.2, 0.1, 300), rng.normal(1.0005, 0.1, 300)])
    r = ms.automatic_model_selection(L, ["a", "b", "c"])
    assert r["best"] in {"a", "c"} and "b" not in r["not_significantly_worse"]


@unit("179")
def _179():
    rng = np.random.default_rng(1)
    a = rng.normal(1.0, 0.2, 500)
    r = ms.diebold_mariano_test(a - 0.1, a + rng.normal(0, 0.05, 500))
    assert r["statistic"] < 0 and r["p_value"] < 1e-6


@unit("180")
def _180():
    rng = np.random.default_rng(2)
    base = rng.normal(1.0, 0.2, 800)
    ok = ms.model_promotion_gate(base, base - 0.05 + rng.normal(0, 0.01, 800), ece_champion=0.02, ece_challenger=0.021)
    bad = ms.model_promotion_gate(base, base - 0.05, ece_champion=0.02, ece_challenger=0.05)
    assert ok["promote"] and not bad["promote"] and bad["reasons"]


@unit("182")
def _182():
    r = mc.antithetic_control_variate_home_win(1.5, 1.1, n_pairs=5000)
    assert 0 < r["estimate"] < 1 and r["std_error"] < r["plain_std_error"]


@unit("183")
def _183():
    from futodds.science.distributions import independent_poisson_score_matrix
    M, _ = independent_poisson_score_matrix(1.4, 1.0, 10)
    r = mc.simulate_match_outcomes(M, n_sims=100_000, seed=1)
    s = sum(r["markets"][k]["p"] for k in ("home", "draw", "away"))
    assert r["n_sims"] == 100_000 and abs(s - 1) < 1e-12


@unit("186")
def _186():
    r = mc.conditional_mc_home_win(1.5, 1.1, n_sims=5000)
    assert r["std_error"] < r["crude_std_error"]


@unit("204")
def _204():
    r = mk.clean_sheet_engine(1.5, 1.1, model="independent_poisson", max_goals=15)
    assert abs(r["p_home_clean_sheet"] - math.exp(-1.1)) < 1e-10
    assert abs(r["fair_odds_home_clean_sheet"] * r["p_home_clean_sheet"] - 1) < 1e-12


@unit("205")
def _205():
    r = mk.win_to_nil_engine(1.5, 1.1, model="independent_poisson", max_goals=15)
    assert abs(r["p_home_win_to_nil"] - math.exp(-1.1) * (1 - math.exp(-1.5))) < 1e-10


@unit("209")
def _209():
    from futodds.science.distributions import independent_poisson_score_matrix
    M, _ = independent_poisson_score_matrix(1.5, 1.1, 15)
    r = mk.goal_threshold_engine(M, max_threshold=3)
    assert abs(r["total"][1]["p"] - (1 - math.exp(-2.6))) < 1e-9
    assert r["home"][1]["p"] > r["home"][2]["p"] > r["home"][3]["p"]


@unit("213")
def _213():
    from futodds.science.distributions import independent_poisson_score_matrix
    M, _ = independent_poisson_score_matrix(1.5, 1.1, 12)
    r = mk.conditional_event_engine(M, "home_scores", "away_scores")
    assert abs(r["p_a_given_b"] - r["p_a"]) < 1e-9  # independence
    r2 = mk.conditional_event_engine(M, "over_2_5", "btts")
    assert r2["lift"] > 1


@unit("260")
def _260():
    assert abs(mk.portfolio_standard_deviation([0.5, 0.5], [[0.04, 0.0], [0.0, 0.09]]) - math.sqrt(0.25 * 0.13)) < 1e-15


@unit("301")
def _301():
    rng = np.random.default_rng(4)
    X = rng.normal(size=(400, 3))
    y = (X[:, 0] > 0).astype(int)
    imp = ms.tree_feature_importance(ml.random_forest_fit(X, y, 2, n_trees=10, max_features=None))
    assert abs(imp.sum() - 1) < 1e-12 and imp[0] > imp[1] and imp[0] > imp[2]


@unit("303")
def _303():
    probs, y = three_model_probs(300)
    r = ms.model_contribution_shapley(probs, y)
    assert abs(r["shapley"].sum() - r["grand_value"]) < 1e-12 and r["shapley"][0] > r["shapley"][2]


@unit("304")
def _304():
    X, y = binary_data()
    m = ml.logistic_regression_fit(X, y)
    Xn = np.column_stack([X, np.random.default_rng(0).normal(size=len(y))])
    def f(Z):
        return ml.logistic_regression_predict_proba(m, Z[:, :2])
    r = ms.permutation_feature_importance(f, Xn, y, n_repeats=3)
    assert r["mean"][0] > 0.05 and abs(r["mean"][2]) < 1e-12


@unit("306")
def _306():
    probs, y = three_model_probs()
    r = ms.market_predictability(probs[0], y)
    assert r["skill_score"] > 0 and 0 < r["normalised_entropy"] <= 1


@unit("317")
def _317():
    probs, y = three_model_probs()
    r = ms.champion_challenger_backtest(probs[1], probs[0], y)
    lo, hi = r["mean_diff_ci95"]
    assert r["log_loss_challenger"] < r["log_loss_champion"] and lo <= hi < 0


@unit("318")
def _318():
    rng = np.random.default_rng(5)
    L = rng.normal(1, 0.1, (200, 3))
    r = ms.model_version_comparison(L, ["v1", "v2", "v3"])
    assert len(r["pairs"]) == 3 and all(p["p_holm"] >= p["p_value"] for p in r["pairs"])


@unit("319")
def _319():
    rng = np.random.default_rng(6)
    noise = ms.probability_of_backtest_overfitting(rng.normal(size=(240, 20)), n_splits=8)
    strong = rng.normal(size=(240, 20)); strong[:, 3] += 1.0
    good = ms.probability_of_backtest_overfitting(strong, n_splits=8)
    assert 0.2 < noise["pbo"] < 0.8 and good["pbo"] == 0.0 and noise["n_combinations"] == 70
    assert ms.overfit_rejection(0.9, 1.0, max_gap=0.05)["reject"]


@unit("45")
def _45():
    t = np.arange(0, 300, 10.0)
    yv = np.sin(t / 60.0)
    r = pm.gaussian_process_team_strength(t, yv, [305.0], variance=1.0, length_scale=60.0, noise=0.05)
    assert abs(r["mean"][0] - math.sin(305 / 60)) < 0.15 and r["std"][0] > 0


@unit("117")
def _117():
    r = pm.suspension_impact([80, 70], [0.6, 0.4], [0.5, 0.0], [60, 60])
    assert abs(r["expected_delta_strength"] - 0.5 * 0.6 * (-20)) < 1e-12


@unit("118")
def _118():
    assert pm.lineup_strength([80, 60], [90, 30]) == pytest.approx(75.0)


@unit("119")
def _119():
    r = pm.lineup_sniper_expected_strength([70] * 11 + [50], [1.0] * 10 + [0.5, 0.5])
    assert r["expected_strength"] == pytest.approx((700 + 35 + 25) / 11)


@unit("120")
def _120():
    r = pm.expected_vs_official_lineup([70] * 11 + [50], [1.0] * 10 + [0.5, 0.5], list(range(10)) + [11])
    assert r["delta"] < 0 and r["surprise_absentees"] == [10]


@unit("121")
def _121():
    r = pm.player_xg_contribution([3.0, 1.0], [900, 0], team_xg=10.0, prior_minutes=450)
    assert r["xg_per90"][0] == pytest.approx(0.3) and np.isnan(r["xg_per90"][1])


@unit("122")
def _122():
    X = np.eye(3)
    c = pm.player_elo_contribution([3.0, 0.0, -3.0], X, ridge=1.0)
    np.testing.assert_allclose(c, [1.5, 0.0, -1.5])


@unit("123")
def _123():
    r = pm.missing_player_impact([80, 70], [0.6, 0.4], [0], [60])
    assert r["delta_strength"] == pytest.approx(-12.0) and r["lambda_multiplier"] < 1


@unit("124")
def _124():
    y = np.array([3, 1, 1, 0.0])
    r = pm.player_pair_synergy(y, [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0])
    assert r["synergy"] == pytest.approx(1.0)


@unit("125")
def _125():
    n = 5
    A = np.zeros((n, n))
    for i in range(n - 1):
        A[i, i + 1] = A[i + 1, i] = 1
    r = pm.network_synergy(A)
    assert r["algebraic_connectivity"] == pytest.approx(2 - 2 * math.cos(math.pi / n))


@unit("126")
def _126():
    A = np.array([[0, 1], [1, 0.0]])
    H = pm.graph_convolution_forward(A, np.eye(2), [np.eye(2)])
    np.testing.assert_allclose(H, np.full((2, 2), 0.5))


@unit("127")
def _127():
    C = np.array([[10, 0, 1], [0, 10, 1], [10, 0, 1.0]])
    E = pm.player_embeddings_ppmi_svd(C, 2)
    assert E.shape == (3, 2) and np.allclose(E[0], E[2])


def test_every_batch3_slot_has_a_unit_test():
    assert set(UNIT) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3A"}


@pytest.mark.parametrize("sid", sorted(UNIT, key=lambda s: (len(s), s)))
def test_slot_unit(sid):
    UNIT[sid]()
