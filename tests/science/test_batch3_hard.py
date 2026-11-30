"""HARD tier for Batch 3: fail-closed inputs, numerical stress, invariances.

One distinct node per slot. HARD_TESTED is test evidence only; it is not
training, calibration or scientific validation.
"""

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
from futodds.science.b3_common import ScienceBatch3Error
from tests.science.batch3_fixtures import binary_data, ordinal_data, simplex_ok, three_model_probs

pytestmark = pytest.mark.hard
HARD: dict[str, callable] = {}
E = ScienceBatch3Error


def hard(sid):
    def deco(f):
        HARD[sid] = f
        return f
    return deco


def raises(fn, *a, **k):
    with pytest.raises((E, ValueError)):
        fn(*a, **k)


@hard("151")
def _151():
    X, y = binary_data()
    raises(ml.logistic_regression_fit, X, y[:-1])
    raises(ml.logistic_regression_fit, np.where(np.eye(len(y), 2) > 0, np.nan, X), y)
    # perfectly separable data stays finite thanks to the ridge term
    m = ml.logistic_regression_fit(X, (X[:, 0] > 0).astype(int), l2=1e-3)
    assert np.all(np.isfinite(m["coef"]))
    big = ml.logistic_regression_predict_proba(m, X * 1e6)
    assert simplex_ok(big)


@hard("152")
def _152():
    X, y = ordinal_data()
    raises(ml.multinomial_logistic_fit, X, y, 2)
    P = ml.multinomial_logistic_predict_proba(ml.multinomial_logistic_fit(X, y, 3), X * 1e8)
    assert simplex_ok(P)


@hard("153")
def _153():
    raises(ml.ordinal_logit_proba_from_params, [0.5, 0.1], [1.0], np.zeros((3, 1)))
    P = ml.ordinal_logit_proba_from_params([-1, 1], [1.0], np.array([[1e9], [-1e9]]))
    assert simplex_ok(P)


@hard("154")
def _154():
    X = np.zeros((50, 2)); y = np.r_[np.zeros(25), np.ones(25)].astype(int)
    P = ml.random_forest_predict_proba(ml.random_forest_fit(X, y, 2, n_trees=3), X)
    np.testing.assert_allclose(P, 0.5, atol=0.2)  # constant features: no split possible
    raises(ml.random_forest_fit, X, y, 2, n_trees=0)


def _boost_monotone(fit):
    X, y = ordinal_data(300)
    from futodds.science.b3_common import multiclass_log_loss
    l5 = multiclass_log_loss(ml.boosted_predict_proba(fit(X, y, 5), X), y)
    l20 = multiclass_log_loss(ml.boosted_predict_proba(fit(X, y, 20), X), y)
    assert l20 < l5 < math.log(3)


@hard("155")
def _155():
    _boost_monotone(lambda X, y, n: ml.gradient_boosting_fit(X, y, 3, n_rounds=n))


@hard("156")
def _156():
    _boost_monotone(lambda X, y, n: ml.xgboost_fit(X, y, 3, n_rounds=n, learning_rate=0.1))
    assert ml.second_order_split_gain(1, 1, -1, 1, lam=1.0, gamma=10.0) < 0


@hard("157")
def _157():
    _boost_monotone(lambda X, y, n: ml.lightgbm_fit(X, y, 3, n_rounds=n))
    X, y = ordinal_data(300)
    m = ml.lightgbm_fit(X, y, 3, n_rounds=2, num_leaves=4)
    for rt in m["rounds"]:
        for t in rt:
            assert sum(1 for nd in t.nodes if nd.feature < 0) <= 4


@hard("158")
def _158():
    _boost_monotone(lambda X, y, n: ml.catboost_fit(X, y, 3, n_rounds=n, depth=2))
    raises(ml.catboost_ordered_target_statistic, ["a"], [1.0, 2.0], prior=0.5)
    raises(ml.catboost_ordered_target_statistic, ["a", "b"], [1.0, 2.0], prior=0.5, permutation=[0, 0])


@hard("159")
def _159():
    X, y = ordinal_data()
    raises(ml.gaussian_naive_bayes_fit, X, y, 4)  # empty class
    m = ml.gaussian_naive_bayes_fit(X, y, 3)
    assert simplex_ok(ml.gaussian_naive_bayes_predict_proba(m, X * 1e4))


@hard("160")
def _160():
    X, y = binary_data()
    raises(ml.sgd_logistic_fit, X, y, eta0=0.0)
    a = ml.sgd_logistic_fit(X, y, seed=1)
    b = ml.sgd_logistic_fit(X, y, seed=1)
    np.testing.assert_array_equal(a["coef"], b["coef"])


@hard("161")
def _161():
    X, y = ordinal_data(100)
    raises(ml.mlp_fit, X, y, 3, hidden=0)
    m = ml.mlp_fit(X, y, 3, hidden=3)
    assert simplex_ok(ml.mlp_predict_proba(m, X * 1e6))


@hard("162")
def _162():
    raises(ml.ward_hierarchical_clustering, np.zeros((1, 2)))
    Z = ml.ward_hierarchical_clustering(np.zeros((6, 2)))
    assert np.all(Z[:, 2] == 0)


@hard("163")
def _163():
    raises(ml.kmeans_fit, np.zeros((3, 2)), 4)
    r = ml.kmeans_fit(np.zeros((10, 2)), 3)
    assert r["inertia"] == 0.0


@hard("164")
def _164():
    raises(ml.automl_select, *ordinal_data(50), 3, {})
    raises(ml.chronological_folds, 5, 10)


@hard("165")
def _165():
    raises(ml.tpe_minimize, lambda x: 0.0, [(1, 0)])
    r1 = ml.tpe_minimize(lambda x: float(x[0] ** 2), [(-1, 1)], n_trials=20, seed=4)
    r2 = ml.tpe_minimize(lambda x: float(x[0] ** 2), [(-1, 1)], n_trials=20, seed=4)
    assert r1["best_value"] == r2["best_value"]


@hard("166")
def _166():
    raises(ml.time_decay_weights, [1.0, -1.0], 0.1)
    raises(ml.time_decay_weights, [1.0], -0.1)
    assert np.all(ml.time_decay_weights([1e6], 1.0) == 0.0)


@hard("171")
def _171():
    probs, y = three_model_probs(400)
    r1 = ms.chronological_stacking(probs, y, n_folds=3)["oos_probs"]
    y2 = y.copy()
    y2[300:] = (y2[300:] + 1) % 3  # alter the future only
    r2 = ms.chronological_stacking(probs, y2, n_folds=3)["oos_probs"]
    first_affected = ml.chronological_folds(400, 3)
    for tr, te in first_affected:
        if tr.max() < 300:
            np.testing.assert_allclose(r1[te], r2[te])


@hard("172")
def _172():
    probs, y = three_model_probs()
    raises(ms.meta_learner_weights, [probs[0], probs[1][:10]], y)
    w = ms.meta_learner_weights([probs[0], probs[0]], y)["weights"]
    assert abs(w.sum() - 1) < 1e-12


@hard("175")
def _175():
    probs, y = three_model_probs(300)
    lg = ["A"] * 300
    r0 = ms.league_specific_ensemble_weights(probs, y, lg, shrinkage_k=0)
    np.testing.assert_allclose(r0["leagues"]["A"]["weights"], r0["global_weights"], atol=1e-6)
    raises(ms.league_specific_ensemble_weights, probs, y, lg, shrinkage_k=-1)


@hard("178")
def _178():
    raises(ms.automatic_model_selection, np.ones((10, 2)), ["a", "a"])
    raises(ms.holm_adjust, [1.2])


@hard("179")
def _179():
    raises(ms.diebold_mariano_test, [1, 2], [1, 2])
    r = ms.diebold_mariano_test(np.ones(50), np.ones(50))
    assert r["p_value"] == 1.0
    r2 = ms.diebold_mariano_test(np.random.default_rng(0).normal(size=300), np.zeros(300), h=3)
    assert 0 <= r2["p_value"] <= 1


@hard("180")
def _180():
    base = np.random.default_rng(1).normal(1, 0.1, 100)
    r = ms.model_promotion_gate(base, base - 0.1, ece_champion=0.01, ece_challenger=0.01, min_n=500)
    assert not r["promote"] and any("min_n" in x for x in r["reasons"])


@hard("182")
def _182():
    raises(mc.antithetic_control_variate_home_win, -1.0, 1.0)
    r = mc.antithetic_control_variate_home_win(0.0, 1.0, n_pairs=100)
    assert r["estimate"] == pytest.approx(0.0, abs=1e-12)


@hard("183")
def _183():
    raises(mc.simulate_match_outcomes, np.zeros((3, 3)))
    raises(mc.simulate_match_outcomes, -np.ones((2, 2)))
    M = np.zeros((3, 3)); M[2, 0] = 1
    r = mc.simulate_match_outcomes(M, n_sims=1000)
    assert r["markets"]["home"]["p"] == 1.0 and r["markets"]["home"]["mc_se"] == 0.0


@hard("186")
def _186():
    raises(mc.conditional_mc_home_win, 1.0, float("nan"))
    r = mc.conditional_mc_home_win(1e-12, 3.0, n_sims=100)
    assert r["estimate"] < 1e-10


@hard("204")
def _204():
    with pytest.raises(Exception):
        mk.clean_sheet_engine(-1.0, 1.0)
    r = mk.clean_sheet_engine(1e-9, 1e-9, model="independent_poisson")
    assert r["p_both_clean_sheet"] == pytest.approx(1.0, abs=1e-8)


@hard("205")
def _205():
    r = mk.win_to_nil_engine(0.0, 1.0, model="independent_poisson")
    assert r["p_home_win_to_nil"] == 0.0 and math.isinf(r["fair_odds_home_win_to_nil"])


@hard("209")
def _209():
    raises(mk.goal_threshold_engine, np.ones((2, 3)))
    r = mk.goal_threshold_engine(np.eye(3) / 3, max_threshold=8)
    assert r["total"][8]["p"] == 0.0


@hard("213")
def _213():
    M = np.zeros((3, 3)); M[0, 0] = 1
    r = mk.conditional_event_engine(M, "home_win", "btts")
    assert math.isnan(r["p_a_given_b"])
    raises(mk.conditional_event_engine, M, "nope", "btts")


@hard("260")
def _260():
    raises(mk.portfolio_standard_deviation, [1, 1], [[1, 2], [2, 1]])  # not PSD
    raises(mk.portfolio_standard_deviation, [1, 1], [[1, 0.5], [0.4, 1]])  # asymmetric
    assert mk.portfolio_standard_deviation([0, 0], np.eye(2)) == 0.0


@hard("301")
def _301():
    raises(ms.tree_feature_importance, {"trees": []})


@hard("303")
def _303():
    probs, y = three_model_probs(100)
    raises(ms.model_contribution_shapley, probs * 5, y)
    r = ms.model_contribution_shapley([probs[0]] * 3, y)
    assert np.allclose(r["shapley"], r["shapley"][0])  # symmetry axiom


@hard("304")
def _304():
    X, y = binary_data(100)
    raises(ms.permutation_feature_importance, lambda Z: np.full((len(Z), 2), 0.5), X, y, n_repeats=0)


@hard("306")
def _306():
    probs, y = three_model_probs(100)
    raises(ms.market_predictability, probs[0], y, climatology=[0.5, 0.6, -0.1])


@hard("317")
def _317():
    probs, y = three_model_probs(100)
    raises(ms.champion_challenger_backtest, probs[0], probs[1][:, :2] / probs[1][:, :2].sum(axis=1, keepdims=True), y)


@hard("318")
def _318():
    raises(ms.model_version_comparison, np.ones((10, 2)), ["a"])


@hard("319")
def _319():
    raises(ms.probability_of_backtest_overfitting, np.ones((10, 3)), n_splits=3)
    raises(ms.overfit_rejection, 0.0, 1.0)
    raises(ms.overfit_rejection, 1.0, 1.0, pbo=1.5)


@hard("45")
def _45():
    raises(pm.gaussian_process_team_strength, [0, 1], [0.0], [2.0])
    raises(pm.gaussian_process_team_strength, [0, 1], [0.0, 1.0], [2.0], noise=0.0)
    far = pm.gaussian_process_team_strength([0.0], [5.0], [1e6], prior_mean=0.0)
    assert abs(far["mean"][0]) < 1e-9  # reverts to prior far from data


@hard("117")
def _117():
    raises(pm.suspension_impact, [1, 2], [0.5, 0.5], [1.2, 0], [1, 1])


@hard("118")
def _118():
    raises(pm.lineup_strength, [1, 2], [0, 0])
    raises(pm.lineup_strength, [1, 2], [91, 0])


@hard("119")
def _119():
    raises(pm.lineup_sniper_expected_strength, [1, 2], [1, 1])


@hard("120")
def _120():
    raises(pm.expected_vs_official_lineup, [1.0] * 12, [11 / 12] * 12, list(range(10)))


@hard("121")
def _121():
    raises(pm.player_xg_contribution, [1.0], [90], team_xg=0.0)
    raises(pm.player_xg_contribution, [-1.0], [90], team_xg=1.0)


@hard("122")
def _122():
    raises(pm.player_elo_contribution, [1, 2], np.eye(3))
    raises(pm.player_elo_contribution, [1, 2, 3], np.eye(3), ridge=0.0)


@hard("123")
def _123():
    raises(pm.missing_player_impact, [1, 2], [0.5, 0.6], [0], [1])
    raises(pm.missing_player_impact, [1, 2], [0.5, 0.5], [5], [1])


@hard("124")
def _124():
    raises(pm.player_pair_synergy, [1, 2, 3, 4], [1, 1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0])


@hard("125")
def _125():
    raises(pm.network_synergy, -np.ones((3, 3)))
    assert pm.network_synergy(np.zeros((3, 3)))["algebraic_connectivity"] == pytest.approx(0.0, abs=1e-12)


@hard("126")
def _126():
    raises(pm.graph_convolution_forward, np.zeros((2, 2)), np.ones((3, 1)), [np.ones((1, 1))])


@hard("127")
def _127():
    raises(pm.player_embeddings_ppmi_svd, np.zeros((3, 3)), 2)
    raises(pm.player_embeddings_ppmi_svd, np.ones((3, 3)), 5)


def test_every_batch3_slot_has_a_hard_test():
    assert set(HARD) == {s["slot_id"] for s in reg.SLOTS if s["batch"] == "3A"}


@pytest.mark.parametrize("sid", sorted(HARD, key=lambda s: (len(s), s)))
def test_slot_hard(sid):
    HARD[sid]()
