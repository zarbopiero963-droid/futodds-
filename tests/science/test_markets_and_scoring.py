import math

import numpy as np
import pytest

from futodds.engines.prematch import forecast_from_lambdas
from futodds.science.markets import (
    MarketError,
    ScoreMatrix,
    conditional_probability,
    normalize_distribution,
)
from futodds.science.scoring import (
    ScoringError,
    brier_score,
    devig_multiplicative,
    devig_shin,
    expected_calibration_error,
    fair_odds,
    log_loss,
    multiclass_brier_score,
    multiclass_log_loss,
    overround,
    ranked_probability_score,
)


@pytest.fixture
def matrix() -> ScoreMatrix:
    return ScoreMatrix.from_lambdas(1.6, 1.1, model="dixon_coles", rho=-0.05, max_goals=8)


def test_one_x_two_and_double_chance_identities(matrix: ScoreMatrix):
    o = matrix.one_x_two()
    assert o["home"] + o["draw"] + o["away"] == pytest.approx(1.0)
    dc = matrix.double_chance()
    assert dc["1X"] == pytest.approx(o["home"] + o["draw"])
    assert dc["X2"] == pytest.approx(o["draw"] + o["away"])
    assert dc["12"] == pytest.approx(o["home"] + o["away"])
    dnb = matrix.draw_no_bet()
    assert dnb["home"] + dnb["away"] == pytest.approx(1.0)
    assert dnb["push"] == pytest.approx(o["draw"])


def test_btts_and_clean_sheet_consistency(matrix: ScoreMatrix):
    btts = matrix.btts()
    assert btts["yes"] + btts["no"] == pytest.approx(1.0)
    cs = matrix.clean_sheet()
    # If away keeps a CS, BTTS cannot be yes on those outcomes
    assert cs["home"] <= btts["no"] + 1e-12
    wtn = matrix.win_to_nil()
    assert wtn["home"] <= cs["home"] + 1e-12


def test_over_under_complements_and_monotonicity(matrix: ScoreMatrix):
    lines = [0.5, 1.5, 2.5, 3.5, 4.5]
    for line in lines:
        ou = matrix.over_under(line)
        assert ou["over"] + ou["under"] + ou["push"] == pytest.approx(1.0)
        # half-lines have no push
        if line != int(line):
            assert ou["push"] == pytest.approx(0.0)
    assert matrix.over_under_monotonicity(lines)
    # integer line 2 has a push mass
    assert matrix.over_under(2.0)["push"] >= 0.0


def test_team_totals_and_correct_score(matrix: ScoreMatrix):
    tot = matrix.team_totals("home", 0.5)
    assert tot["over"] + tot["under"] + tot["push"] == pytest.approx(1.0)
    p00 = matrix.correct_score(0, 0)["probability"]
    assert 0 < p00 < 1
    # All correct scores plus (renormalized) grid sum to 1
    full = matrix.correct_score()
    grid = sum(v for k, v in full.items() if k != "other")
    assert grid == pytest.approx(1.0)
    assert matrix.goal_count_distribution()[0] == pytest.approx(p00)


def test_asian_handicap_zero_matches_dnb_win_mass(matrix: ScoreMatrix):
    # AH 0: win iff side wins, push on draw (same events as DNB, different normalisation)
    ah = matrix.asian_handicap(0.0, side="home")
    o = matrix.one_x_two()
    assert ah["win"] == pytest.approx(o["home"])
    assert ah["push"] == pytest.approx(o["draw"])
    assert ah["loss"] == pytest.approx(o["away"])
    # AH -0.5: no push, win only if home wins
    half = matrix.asian_handicap(-0.5, side="home")
    assert half["push"] == pytest.approx(0.0)
    assert half["win"] == pytest.approx(o["home"])
    # quarter line is the average of 0 and -0.5
    q = matrix.asian_handicap(-0.25, side="home")
    assert q["split_of"] == [-0.5, 0.0] or q["split_of"] == [0.0, -0.5]
    assert q["win"] + q["half_win"] + q["push"] + q["half_loss"] + q["loss"] == pytest.approx(1.0)


def test_consistency_report_and_engine_book(matrix: ScoreMatrix):
    report = matrix.consistency_report()
    assert report["ok"] is True
    book = forecast_from_lambdas(1.3, 0.9, model="independent_poisson", max_goals=7)
    assert book["status"]["validation"] == "NOT_VALIDATED"
    assert book["status"]["training"] == "NOT_TRAINED"
    assert book["consistency"]["ok"] is True
    assert book["1X2_FT"]["home"] > book["1X2_FT"]["away"]


def test_conditional_probability_and_normalize_guards():
    assert conditional_probability(0.2, 0.5) == pytest.approx(0.4)
    assert math.isnan(conditional_probability(0.0, 0.0))
    with pytest.raises(MarketError):
        conditional_probability(0.6, 0.5)
    pmf, discarded = normalize_distribution(np.array([0.2, 0.3, 0.5]))
    assert pmf.sum() == pytest.approx(1.0)
    assert discarded == 0
    with pytest.raises(MarketError):
        normalize_distribution(np.array([0.0, 0.0]))


def test_proper_scoring_rules():
    assert float(brier_score(1.0, 1)) == pytest.approx(0.0)
    assert float(brier_score(0.0, 0)) == pytest.approx(0.0)
    assert float(brier_score(0.7, 1)) == pytest.approx(0.09)
    assert multiclass_brier_score([0, 1, 0], 1) == pytest.approx(0.0)
    assert float(log_loss(1.0, 1)) == pytest.approx(0.0)
    # log(0) is guarded
    assert math.isfinite(float(log_loss(0.0, 1)))
    assert multiclass_log_loss([0.1, 0.9], 1) == pytest.approx(-math.log(0.9))
    # RPS: deterministic correct forecast is 0; reversed is 1 for 2-class
    assert ranked_probability_score([1, 0], 0) == pytest.approx(0.0)
    assert ranked_probability_score([0, 1], 0) == pytest.approx(1.0)
    # 1X2 ordered home/draw/away, home realised, all mass on away → large RPS
    rps_bad = ranked_probability_score([0.0, 0.0, 1.0], 0)
    rps_good = ranked_probability_score([1.0, 0.0, 0.0], 0)
    assert rps_bad > rps_good


def test_ece_perfect_and_empty():
    p = np.array([0.0, 0.0, 1.0, 1.0])
    y = np.array([0, 0, 1, 1], dtype=float)
    assert expected_calibration_error(p, y, n_bins=4) == pytest.approx(0.0)
    assert math.isnan(
        expected_calibration_error(np.array([np.nan]), np.array([np.nan]), n_bins=2)
    )
    # quantile strategy with constant p
    assert expected_calibration_error(
        np.array([0.4, 0.4, 0.4]), np.array([1, 0, 1], dtype=float), n_bins=5, strategy="quantile"
    ) == pytest.approx(abs(2 / 3 - 0.4))


def test_devig_and_fair_odds():
    odds = [2.0, 3.5, 3.5]  # overround 1/2+1/3.5+1/3.5 - 1 > 0
    ov = overround(odds)
    assert ov > 0
    multi = devig_multiplicative(odds)
    assert multi["probabilities"].sum() == pytest.approx(1.0)
    assert multi["overround"] == pytest.approx(ov)
    shin = devig_shin(odds)
    assert shin["probabilities"].sum() == pytest.approx(1.0)
    assert shin["method"].startswith("shin")
    # already-fair book: overround 0
    fair = devig_shin([2.0, 2.0])
    np.testing.assert_allclose(fair["probabilities"], [0.5, 0.5])
    assert fair_odds(0.5) == pytest.approx(2.0)
    with pytest.raises(ScoringError, match="1/p"):
        fair_odds(0.5, settlement="push_allowed")
    with pytest.raises(ScoringError):
        fair_odds(0.0)
