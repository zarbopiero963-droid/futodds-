"""REAL_DATA battery for Batch 3C slots on historical CSV rows (HT/FT goals, corners, odds).

Fail-closed under FUTODDS_STRICT_DATA=1 / FUTODDS_CERT_MODE=FULL. REAL_DATA_TESTED
means "executed on real rows with sane outputs"; not training, calibration or
scientific validation. Splits are chronological; histories strictly past.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import ai_models as ai
from futodds.science import batch3_registry as reg
from futodds.science import match_state_models as ms
from futodds.science import prematch_indicators_b3 as pi
from futodds.science.b3_common import multiclass_log_loss
from futodds.science.distributions import independent_poisson_score_matrix
from tests.real_data.batch3_real import load_htft_rows

pytestmark = pytest.mark.real_data
REAL_3C = {"93", "I62", "I48", "I49", "I11", "I12", "I28", "I30", "I32", "I33", "I66", "AI09", "AI05"}


@pytest.fixture(scope="module")
def rows():
    return load_htft_rows()


def _clim(y):
    p = np.bincount(y, minlength=3) / y.size
    return multiclass_log_loss(np.tile(p, (y.size, 1)), y)


def test_htft_rows_chronological(rows):
    assert rows.kickoff.is_monotonic_increasing and len(rows) >= 2000


def test_htft_market_on_real_rows(rows):  # 93, I62
    sub = rows.head(1500)
    share = pi.goal_timing_profile(rows.ht_home_goals + rows.ht_away_goals, rows.home_goals + rows.away_goals)
    phi = share["first_half_share"]
    assert 0.38 < phi < 0.5  # first halves carry fewer goals than second halves
    ll = []
    for _, r in sub.iterrows():
        lh, la = r.vendor_home_gf_avg, r.vendor_away_gf_avg
        P = ms.conditional_match_state(lh * phi, la * phi, lh * (1 - phi), la * (1 - phi))["ht_ft"]
        ll.append(-math.log(max(P[r.y_ht, r.y], 1e-12)))
    idx = sub.y_ht.to_numpy() * 3 + sub.y.to_numpy()
    freq = np.bincount(idx, minlength=9) / len(idx)
    assert np.mean(ll) < -np.sum(freq * np.log(np.where(freq > 0, freq, 1)))  + 0.25  # near/better than 9-cell climatology
    assert np.mean(ll) < math.log(9)


def test_lead_and_comeback_vs_empirical(rows):  # I11, I12
    phi = 0.45
    lead1 = rows[(rows.ht_home_goals - rows.ht_away_goals) == 1]
    pred = [pi.lead_protection_index(1, r.vendor_home_gf_avg * (1 - phi), r.vendor_away_gf_avg * (1 - phi))["p_win"]
            for _, r in lead1.iterrows()]
    emp = float((lead1.home_goals > lead1.away_goals).mean())
    assert len(lead1) > 300 and abs(np.mean(pred) - emp) < 0.08
    trail1 = rows[(rows.ht_home_goals - rows.ht_away_goals) == -1]
    pc = [pi.comeback_pressure(1, r.vendor_home_gf_avg * (1 - phi), r.vendor_away_gf_avg * (1 - phi))["p_avoid_defeat"]
          for _, r in trail1.iterrows()]
    emp_c = float((trail1.home_goals >= trail1.away_goals).mean())
    assert len(trail1) > 300 and abs(np.mean(pc) - emp_c) < 0.08


def test_team_ratings_and_corners_from_past_only(rows):  # I48, I49, I28
    team = rows.home.value_counts().index[0]
    hist = rows[(rows.home == team) | (rows.away == team)]
    sign = np.where(hist.home == team, 1, -1)
    ht = sign * (hist.ht_home_goals - hist.ht_away_goals).to_numpy()
    ft = sign * (hist.home_goals - hist.away_goals).to_numpy()
    car, lrr = pi.comeback_ability_rating(ht[:-1], ft[:-1]), pi.lead_retention_rating(ht[:-1], ft[:-1])
    assert 0 < car["rating"] < 1 and 0 < lrr["rating"] < 1
    cut = len(rows) // 2
    past = rows.iloc[:cut]
    mu = float(past.corners_home.mean())
    q = rows.iloc[cut]
    cf = past.loc[past.home == q.home, "corners_home"].to_numpy(dtype=float)
    ca = past.loc[past.away == q.away, "corners_home"].to_numpy(dtype=float)
    r = pi.corner_pressure_index(cf, ca, mu)
    assert 0.3 < r["cpi"] < 3 and 0 <= r["p_over"] <= 1


def test_score_matrix_indicators_on_vendor_rates(rows):  # I30, I32, I33
    dm, tot01 = [], []
    for _, r in rows.head(1500).iterrows():
        M, _ = independent_poisson_score_matrix(r.vendor_home_gf_avg, r.vendor_away_gf_avg, 12)
        M = M / M.sum()
        v = pi.game_state_volatility(M)
        assert v["sd_goal_difference"] > 0 and 0 < pi.chaos_index(M) < 1
        dm.append(pi.dead_match_index(M))
        tot01.append(r.home_goals + r.away_goals <= 1)
    assert abs(np.mean(dm) - np.mean(tot01)) < 0.1  # mean predicted vs observed ≤1-goal frequency


def test_similarity_moe_transfer_chronological(rows):  # I66, AI05, AI09
    X = np.column_stack([np.log(rows.mkt_h / rows.mkt_a), rows.mkt_d, rows.vendor_home_gf_avg, rows.vendor_away_gf_avg])
    y = rows.y.to_numpy()
    cut = int(0.8 * len(y))
    P = np.array([pi.historical_similarity_score(X[:cut], y[:cut], x, bandwidth=0.5)["probs"] for x in X[cut:cut + 400]])
    assert multiclass_log_loss(np.clip(P, 1e-6, 1), y[cut:cut + 400]) < _clim(y[cut:cut + 400])
    m = ai.mixture_of_experts_fit(X[:cut], y[:cut], n_experts=2, max_iter=300)
    assert multiclass_log_loss(ai.mixture_of_experts_predict_proba(m, X[cut:]), y[cut:]) < _clim(y[cut:])
    lg = rows.competition.value_counts().index[0]
    is_t = (rows.competition == lg).to_numpy()
    src = ~is_t & (np.arange(len(y)) < cut)
    tgt_tr = is_t & (np.arange(len(y)) < cut)
    tgt_te = is_t & (np.arange(len(y)) >= cut)
    w_src = ai.mlogit_weights_fit(X[src], y[src])
    ft = ai.l2sp_finetune(X[tgt_tr], y[tgt_tr], w_src, lam=0.05)
    assert ft["converged"] and np.isfinite(ft["weights"]).all()
    if tgt_te.sum() >= 20:
        p = ai.mlogit_weights_predict_proba(ft["weights"], X[tgt_te])
        assert multiclass_log_loss(p, y[tgt_te]) < math.log(3) + 0.2


def test_real_data_ids_declared_in_registry_3c():
    assert {i for i in reg.REAL_DATA_TESTED_IDS if reg_batch(i) == "3C"} == REAL_3C


def reg_batch(sid):
    return {s["slot_id"]: s["batch"] for s in reg.SLOTS}.get(sid)
