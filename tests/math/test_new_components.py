"""Unit tests for the PL-10 scientific expansions."""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science.calibration import (
    isotonic_regression_apply,
    isotonic_regression_fit,
    platt_scale_apply,
    platt_scale_fit,
    temperature_scale_apply,
    temperature_scale_fit,
)
from futodds.science.descriptive import (
    coefficient_of_variation,
    home_advantage_goals,
    overdispersion_index,
    pearson_correlation,
    sample_mean,
    sample_variance,
    spearman_correlation,
)
from futodds.science.distributions import (
    CS_LABELS,
    correct_score_grid_from_matrix,
    correct_score_outcome_index,
    independent_negative_binomial_score_matrix,
    skellam_pmf,
    zero_inflated_poisson_pmf,
)
from futodds.science.engines_prematch import (
    expected_points,
    kelly_fraction,
    correct_score_engine,
    empirical_baseline_probs,
    extreme_event_engine,
    goal_probability_engine,
    market_probability_book,
    prematch_score_matrix,
    team_goal_engine,
)
from futodds.science.indicators_prematch import (
    attack_defence_mismatch,
    data_confidence_score,
    form_acceleration,
    pace_index,
    scoring_consistency,
    upset_probability_index,
)
from futodds.science.ratings import elo_three_way, elo_to_expected_goals
from futodds.science.scoring import (
    bootstrap_metric_ci,
    crps_integer,
    devig_power,
    mean_log_loss,
    top_k_accuracy,
)
from futodds.science.shrinkage import (
    empirical_bayes_k,
    gamma_poisson_posterior,
    shrink_toward_prior,
)


def test_skellam_known_and_sums():
    # When mu2=0, Skellam(k; mu, 0) = Poisson(k; mu) for k>=0
    ks = np.arange(-5, 8)
    p = skellam_pmf(ks, 1.5, 0.0)
    from futodds.science.distributions import poisson_pmf

    for k, v in zip(ks, p):
        if k < 0:
            assert v == pytest.approx(0.0, abs=1e-12)
        else:
            assert v == pytest.approx(float(poisson_pmf(int(k), 1.5)), rel=1e-8, abs=1e-10)
    # mass on a wide grid close to 1
    ks = np.arange(-20, 21)
    assert float(skellam_pmf(ks, 1.2, 0.9).sum()) == pytest.approx(1.0, abs=1e-6)


def test_zip_and_negbin_matrix():
    p0 = float(zero_inflated_poisson_pmf(0, 2.0, 0.3))
    from futodds.science.distributions import poisson_pmf

    expected = 0.3 + 0.7 * float(poisson_pmf(0, 2.0))
    assert p0 == pytest.approx(expected)
    mat, tail = independent_negative_binomial_score_matrix(1.2, 1.0, 0.2, 0.2, max_goals=8)
    assert mat.shape == (9, 9)
    assert float(mat.sum()) == pytest.approx(1.0)
    assert tail >= 0


def test_correct_score_grid_partition():
    mat = np.ones((8, 8), dtype=float)
    mat = mat / mat.sum()
    grid = correct_score_grid_from_matrix(mat)
    assert grid.shape == (28,)
    assert len(CS_LABELS) == 28
    assert float(grid.sum()) == pytest.approx(1.0)
    assert correct_score_outcome_index(1, 0) == 5  # 1*5+0 = 5? wait 1*(4+1)+0=5 yes
    assert correct_score_outcome_index(5, 1) == 25  # AOH
    assert correct_score_outcome_index(1, 5) == 26  # AOA
    assert correct_score_outcome_index(5, 5) == 27  # AOD


def test_descriptive_and_shrinkage():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert sample_mean(x) == pytest.approx(2.5)
    assert sample_variance(x) == pytest.approx(x.var(ddof=1))
    assert coefficient_of_variation([2, 2, 2]) == pytest.approx(0.0)
    assert overdispersion_index(np.array([0, 1, 2, 3.0])) > 0
    y = 2 * x
    assert pearson_correlation(x, y) == pytest.approx(1.0)
    assert spearman_correlation(x, y) == pytest.approx(1.0)
    assert home_advantage_goals([2, 1, 0], [0, 1, 2]) == pytest.approx(0.0)
    shrunk = shrink_toward_prior([2.0], [0.0], [1.0], [8.0])
    assert shrunk[0] == pytest.approx(1.0)
    mid = shrink_toward_prior([2.0], [8.0], [1.0], [8.0])
    assert mid[0] == pytest.approx(1.5)
    post = gamma_poisson_posterior(6, 4, 4, 4)
    assert post["posterior_mean"] == pytest.approx(10 / 8)
    assert post["credible_low"] < post["posterior_mean"] < post["credible_high"]


def test_scoring_and_calibration_helpers():
    p = np.array([[0.6, 0.3, 0.1], [0.2, 0.2, 0.6]])
    y = np.array([0, 2])
    assert mean_log_loss(p, y) == pytest.approx(-0.5 * (math.log(0.6) + math.log(0.6)))
    assert top_k_accuracy(p, y, k=1) == pytest.approx(1.0)
    # CRPS of a point mass at 2 on support 0..4
    pmf = np.array([0, 0, 1, 0, 0], dtype=float)
    assert crps_integer(pmf, 2) == pytest.approx(0.0)
    odds = np.array([1.80, 3.60, 4.50])
    pw = devig_power(odds)
    assert pw["probabilities"].sum() == pytest.approx(1.0)
    ci = bootstrap_metric_ci(np.array([0.9, 1.0, 1.1, 0.95, 1.05]), n_boot=200, seed=1)
    assert ci["low"] <= ci["estimate"] <= ci["high"]

    rng = np.random.default_rng(1)
    s = rng.normal(0, 1, size=200)
    yy = (s + rng.normal(0, 0.5, size=200) > 0).astype(float)
    fit = platt_scale_fit(s, yy)
    pr = platt_scale_apply(s, fit["intercept"], fit["slope"])
    assert np.all((pr > 0) & (pr < 1))
    iso = isotonic_regression_fit(pr, yy)
    out = isotonic_regression_apply(pr, iso["x"], iso["fitted"])
    assert np.all(np.diff(iso["fitted"]) >= -1e-12)
    logits = rng.normal(size=(80, 3))
    y3 = rng.integers(0, 3, size=80)
    ts = temperature_scale_fit(logits, y3)
    assert ts["temperature"] > 0
    sm = temperature_scale_apply(logits, ts["temperature"])
    assert sm.shape == (80, 3)
    assert np.allclose(sm.sum(axis=1), 1.0)


def test_elo_three_way_and_engines():
    p = elo_three_way(1600, 1500)
    assert p["home"] > p["away"]
    assert abs(p["home"] + p["draw"] + p["away"] - 1) < 1e-12
    eg = elo_to_expected_goals(1600, 1500)
    assert eg["lambda_home"] > eg["lambda_away"]
    gp = goal_probability_engine(1.4, 1.1, model="dixon_coles", rho=-0.05)
    assert abs(gp["1x2_home"] + gp["1x2_draw"] + gp["1x2_away"] - 1) < 1e-12
    assert gp["over_2.5"] + gp["under_2.5"] == pytest.approx(1.0, abs=1e-12)
    cs = correct_score_engine(1.2, 0.9)
    assert abs(sum(cs.values()) - 1) < 1e-12
    assert "0-0" in cs and "AOH" in cs
    tg = team_goal_engine(1.3)
    assert tg["0"] > 0
    sm = prematch_score_matrix(1.5, 1.2, model="independent_poisson")
    ext = extreme_event_engine(sm, threshold=5)
    assert 0 <= ext["total_ge_threshold"] <= 1
    book = market_probability_book(np.array([2.1, 3.4, 3.6]))
    assert abs(book["shin"]["probabilities"].sum() - 1) < 1e-12
    emp = empirical_baseline_probs([10, 8, 5], alpha=1.0)
    assert emp.sum() == pytest.approx(1.0)


def test_prematch_indicators():
    assert pace_index(3.0, 2.5) == pytest.approx(1.2)
    assert math.isnan(pace_index(3.0, 0.0))
    assert scoring_consistency([1, 1, 1, 1]) == pytest.approx(1.0)
    assert attack_defence_mismatch(1.8, 1.0, 1.0, 1.8) > 0
    assert form_acceleration(1.5, 1.0) == pytest.approx(0.5)
    assert upset_probability_index(0.6, 0.2) == pytest.approx(0.25)
    assert 0 < data_confidence_score(10, 10) < 1


def test_kelly_and_xpts():
    assert kelly_fraction(0.5, 2.2) > 0
    assert kelly_fraction(0.4, 2.0) == 0.0
    xp = expected_points(0.5, 0.25, 0.25)
    assert xp["home_xpts"] == pytest.approx(1.75)
    assert xp["away_xpts"] == pytest.approx(1.0)
