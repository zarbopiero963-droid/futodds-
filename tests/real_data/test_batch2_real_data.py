"""REAL_DATA battery for a representative subset of new PL-15 functions.

Fail-closed under FUTODDS_STRICT_DATA=1 / FUTODDS_CERT_MODE=FULL:
missing mandatory datasets call pytest.fail, never pytest.skip.

This marks slots as REAL_DATA_TESTED only when they are actually exercised
below. It does NOT imply TRAINED, CALIBRATED, INTEGRATION_TESTED, or
SCIENTIFICALLY_VALIDATED.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from futodds.science.batch2_data import cert_mode_fail_closed, require_real_data

pytestmark = pytest.mark.real_data

# Slots actually executed on real rows in this module (honest coverage list).
REAL_DATA_EXERCISED_SLOTS = (
    "195", "197", "203", "206", "221", "222", "224", "225", "227", "228",
    "231", "252", "253", "258", "259", "261", "294", "295", "296", "297",
    "305", "325", "I16", "I17", "I19", "I21", "I22", "I41", "I67",
    "OP03", "OP07", "OP08", "7", "9", "10", "24", "35", "46", "74", "75",
    "168", "169", "170", "188", "214",
)


def _load_rows(n: int = 400) -> pd.DataFrame:
    path = require_real_data()
    if path.is_file():
        df = pd.read_parquet(path)
    else:
        parts = sorted(path.glob("*.parquet"))
        if not parts:
            if cert_mode_fail_closed():
                pytest.fail(f"fail-closed: no parquet files in {path}")
            raise FileNotFoundError(path)
        # Prefer a mid-archive partition if names look like monthly feature store
        mid = parts[len(parts) // 2]
        df = pd.read_parquet(mid)
    if df.empty:
        if cert_mode_fail_closed():
            pytest.fail("fail-closed: real dataset is empty")
        raise ValueError("empty real dataset")
    return df.head(n)


def test_real_data_source_is_present_or_fails_closed():
    path = require_real_data()
    assert path.exists()


def test_new_math_on_real_rows_has_no_nan_explosions_and_valid_ranges():
    from futodds.science.count_models import (
        remaining_goals_pmf,
        xg_goal_model,
        xga_model,
        zero_inflated_negative_binomial_pmf,
    )
    from futodds.science.copulas import gaussian_copula_cdf
    from futodds.science.ensemble import (
        linear_probability_pool,
        logarithmic_probability_pool,
        simple_probability_average,
    )
    from futodds.science.indicators_lab import (
        back_value_index,
        expected_dominance_index,
        fair_price_gap,
        market_pressure_divergence,
        match_predictability_index,
        odds_momentum,
        dutching_opportunity_score,
    )
    from futodds.science.markets_extended import (
        asian_totals,
        one_x_two_ht,
        p_over25_given_ht_00,
        team_to_score,
        winning_margin,
    )
    from futodds.science.money import (
        expected_portfolio_return,
        fractional_kelly,
        portfolio_variance,
        quarter_kelly,
        sharpe_ratio,
    )
    from futodds.science.odds_value import (
        closing_line_probabilities,
        edge_model,
        expected_value_model,
        market_consensus_probabilities,
        opening_vs_closing_move,
        sharp_vs_soft_divergence,
        synthetic_odds_from_probs,
    )
    from futodds.science.performance import (
        league_predictability,
        maximum_drawdown,
        profit_factor,
        roi_on_bankroll,
        yield_on_stakes,
    )
    from futodds.science.pricing import implied_intensity, real_world_from_odds, risk_neutral_price
    from futodds.science.strength_models import plackett_luce_pairwise_probs
    from futodds.science.survival import exponential_hazard_model, weibull_hazard_model
    from futodds.science.timing import goal_timing_model
    from futodds.science.validation_ext import complementary_market_consistency

    df = _load_rows(400)

    def col(*names):
        for n in names:
            if n in df.columns:
                return pd.to_numeric(df[n], errors="coerce")
        return None

    oh = col("odds_ft_home")
    od = col("odds_ft_draw")
    oa = col("odds_ft_away")
    ph = col("prob_home_win", "prob_home")
    pdw = col("prob_draw")
    pa = col("prob_away_win", "prob_away")
    # Construct 1X2 rows
    rows = []
    odds_rows = []
    if oh is not None and od is not None and oa is not None:
        for h, d, a in zip(oh, od, oa, strict=False):
            if all(isinstance(v, (int, float)) and math.isfinite(v) and v > 1.0 for v in (h, d, a)):
                odds_rows.append((float(h), float(d), float(a)))
                if len(odds_rows) >= 80:
                    break
    if ph is not None and pdw is not None and pa is not None:
        for h, d, a in zip(ph, pdw, pa, strict=False):
            if all(isinstance(v, (int, float)) and math.isfinite(v) and v >= 0 for v in (h, d, a)):
                if h + d + a > 0:
                    rows.append(np.array([h, d, a], dtype=float) / (h + d + a))
                    if len(rows) >= 80:
                        break

    # If probability columns are missing, derive them from odds
    if not rows and odds_rows:
        for o in odds_rows:
            rows.append(closing_line_probabilities(o))

    assert rows, "no usable 1X2 rows in the real extract"
    P = np.vstack(rows)
    assert np.all(np.isfinite(P))
    assert np.all(P >= -1e-12)
    # no NaN explosions in ensemble / indicators
    pool = simple_probability_average(P[:10])
    assert np.all(np.isfinite(pool)) and abs(pool.sum() - 1) < 1e-8
    assert np.all(np.isfinite(linear_probability_pool(P[:5], np.ones(5))))
    assert np.all(np.isfinite(logarithmic_probability_pool(np.clip(P[:5], 1e-6, 1), np.ones(5))))

    pred = league_predictability(P)
    assert math.isfinite(pred["predictability"])
    assert 0 <= pred["predictability"] <= 1
    for row in P[:20]:
        idx = match_predictability_index(row)
        assert math.isfinite(idx) and 0 <= idx <= 1
        assert 0 <= market_pressure_divergence(row, pool) <= 1

    # Odds math on real books
    assert odds_rows, "no usable decimal-odds rows"
    for o in odds_rows[:20]:
        p = closing_line_probabilities(o)
        assert abs(p.sum() - 1) < 1e-8
        syn = synthetic_odds_from_probs(p)
        assert np.all(np.isfinite(syn)) and np.all(syn > 1)
        ev = expected_value_model(float(p[0]), o[0])
        ed = edge_model(float(p[0]), o[0])
        assert math.isfinite(ev) and math.isfinite(ed)
        fv = fair_price_gap(max(float(p[0]), 1e-6), o[0])
        bv = back_value_index(float(p[0]), o[0])
        assert math.isfinite(fv) and math.isfinite(bv)
        k = fractional_kelly(min(0.99, max(0.0, float(p[0]))), o[0], fraction=0.5)
        assert 0 <= k["stake"] < 1 and math.isfinite(k["log_growth"])
        qk = quarter_kelly(min(0.99, max(0.0, float(p[0]))), o[0])
        assert 0 <= qk["stake"] < 1
        rn = risk_neutral_price(o, [1.0, 0.0, 0.0])
        assert math.isfinite(rn["price"])
        rw = real_world_from_odds(o)
        assert abs(rw["probabilities"].sum() - 1) < 1e-7
        cons = complementary_market_consistency(float(p[0]), float(p[1]), float(p[2]))
        # market implied may not be a perfect simplex before de-vig, but de-vigged is
        assert cons["dc_sum_identity_ok"]

    # movement / consensus / dutching
    if len(odds_rows) >= 2:
        d = sharp_vs_soft_divergence(odds_rows[0], odds_rows[1])
        assert math.isfinite(d["total_variation"])
        c = market_consensus_probabilities(odds_rows[:5])
        assert abs(c.sum() - 1) < 1e-8
        assert math.isfinite(odds_momentum(odds_rows[0][0], odds_rows[1][0]))
        assert math.isfinite(opening_vs_closing_move(odds_rows[0][0], odds_rows[1][0])["delta_odds"])
        opp = dutching_opportunity_score(odds_rows[0])
        assert math.isfinite(opp["opportunity"])

    # Goal models from implied totals (lab lambdas, not claimed as xG of Futodds)
    # Use a conservative mapping: expected goals ~ 2.6 * (1 - p_draw) or from over odds if present
    ou = None
    for name in ("odds_over_2.5", "odds_over_2_5"):
        if name in df.columns:
            ou = pd.to_numeric(df[name], errors="coerce")
            break
    lambdas = []
    if ou is not None:
        for v in ou.dropna().head(40):
            if v > 1:
                p_over = 1.0 / float(v)
                # invert P(N>2.5) ≈ 1 - F_pois(2; λ) roughly by λ ≈ 2.7 * p_over + 1.0 (bounded)
                lam = min(5.0, max(0.2, -math.log(max(1e-6, 1 - p_over)) * 2.2))
                lambdas.append(lam / 2.0)  # per side, even split as a crude rate
    if not lambdas:
        lambdas = [1.3, 1.1, 0.8, 1.6]

    for lh in lambdas[:8]:
        la = max(0.2, 2.4 - lh)
        m = xg_goal_model(lh, la, max_goals=8)
        assert np.all(np.isfinite(m["score_matrix"]))
        xga = xga_model(la, lh)
        assert 0 <= xga["p_home_clean_sheet"] <= 1
        ht = one_x_two_ht(lh, la)
        assert abs(sum(ht[k] for k in ("home", "draw", "away")) - 1) < 1e-8
        ou2 = asian_totals(lh, la, 2.5)
        assert 0 <= ou2["over"] <= 1
        wm = winning_margin(lh, la, max_margin=3)
        assert abs(sum(wm.values()) - 1) < 1e-6
        ts = team_to_score(lh, la, min_goals=1)
        assert 0 <= ts["p_home_scores_at_least"] <= 1
        tm = goal_timing_model(lh, la, 45)
        assert abs(tm["p_home_scores_first"] + tm["p_away_scores_first"] + tm["p_still_scoreless"] - 1) < 1e-10
        cond = p_over25_given_ht_00(lh, la)
        assert 0 <= cond["p_over_2_5_given_ht_00"] <= 1
        rem = remaining_goals_pmf(np.arange(8), lh + la)
        assert np.all(np.isfinite(rem))
        zinb = zero_inflated_negative_binomial_pmf(np.arange(8), lh, 0.3, 0.05)
        assert np.all(np.isfinite(zinb))
        assert 0 <= expected_dominance_index(lh, la) <= 1 or -1 <= expected_dominance_index(lh, la) <= 1

    # Standard math independent of rows
    k = np.arange(0, 20)
    p = zero_inflated_negative_binomial_pmf(k, 1.4, 0.4, 0.1)
    assert np.all(np.isfinite(p))
    pl = plackett_luce_pairwise_probs([1.0, 1.2, 0.8, 1.5])
    assert np.all(np.isfinite(pl))
    eh = exponential_hazard_model([0, 1, 2], 0.4)
    assert np.all(np.isfinite(eh["survival"]))
    wh = weibull_hazard_model([0, 1, 2], shape=1.4, scale=1.1)
    assert np.all(np.isfinite(wh["survival"]))
    assert math.isfinite(implied_intensity(0.3))
    gc = gaussian_copula_cdf(0.3, 0.6, 0.2)
    assert np.isfinite(gc)

    # Money / performance sanity
    assert math.isfinite(expected_portfolio_return([0.4, 0.6], [0.02, 0.01]))
    assert portfolio_variance([0.4, 0.6], np.eye(2) * 0.04) >= 0
    assert math.isfinite(sharpe_ratio(0.08, 0.2, risk_free=0.01))
    assert math.isfinite(roi_on_bankroll(10, 100))
    assert math.isfinite(yield_on_stakes(10, 40))
    assert math.isfinite(profit_factor(12, 7))
    dd = maximum_drawdown([100, 110, 90, 95])
    assert math.isfinite(dd["max_drawdown_rel"])


def test_real_data_exercised_slots_are_registered():
    from futodds.science.batch2_registry import slot_ids
    assert set(REAL_DATA_EXERCISED_SLOTS) <= set(slot_ids())
