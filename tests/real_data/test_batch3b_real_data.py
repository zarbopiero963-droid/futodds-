"""REAL_DATA battery for Batch 3B slots on historical CSV rows.

Fail-closed under FUTODDS_STRICT_DATA=1 / FUTODDS_CERT_MODE=FULL. REAL_DATA_TESTED
means "executed on real rows with sane outputs"; it is not training,
calibration or scientific validation. Anything temporal is strictly past-only.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy import stats

from futodds.science import analytics_engines as an
from futodds.science import batch3_registry as reg
from futodds.science import odds_pricing_b3 as op
from futodds.science import quant_research as qr
from futodds.science import scientific_discovery as sd
from futodds.science import stat_physics as sp
from tests.real_data.batch3_real import load_market_rows

pytestmark = pytest.mark.real_data
REAL_3B = {"OP02", "OP10", "OP11", "AN03", "AN06", "AN07", "AN08", "SP04", "SP06", "SP09", "SD10", "QR03"}


@pytest.fixture(scope="module")
def rows():
    return load_market_rows()


def test_market_rows_chronological(rows):
    assert rows.kickoff.is_monotonic_increasing and len(rows) >= 1000


def test_apply_margin_round_trip_on_real_books(rows):  # OP02
    for _, r in rows.head(300).iterrows():
        p = np.array([r.mkt_h, r.mkt_d, r.mkt_a])
        book = op.apply_margin(p, max(r.overround_1x2, 0.0))
        assert book["implied"].sum() == pytest.approx(1 + max(r.overround_1x2, 0.0), abs=1e-9)
        np.testing.assert_allclose(book["implied"] / book["implied"].sum(), p, atol=1e-12)


def test_cross_market_fits_on_real_books(rows):  # OP10, OP11
    sub = rows.head(150)
    rmse = []
    for _, r in sub.iterrows():
        c = op.cross_market_consistency([r.mkt_h, r.mkt_d, r.mkt_a], r.mkt_over)
        assert 0.05 < c["lambda_home"] < 6 and 0.05 < c["lambda_away"] < 6
        rmse.append(c["rmse"])
        d = op.market_implied_correlation([r.mkt_h, r.mkt_d, r.mkt_a], r.mkt_over, r.mkt_btts)
        assert -1 <= d["goal_correlation"] <= 1 and math.isfinite(d["rho"])
    assert np.median(rmse) < 0.03  # real books are close to Poisson-coherent across 1X2 and O/U


def test_similarity_anomaly_mi_on_real_rows(rows):  # AN03, AN06, AN07
    X = np.column_stack([np.log(rows.mkt_h / rows.mkt_a), rows.mkt_d, rows.mkt_over, rows.mkt_btts])
    cut = len(rows) - 1
    knn = an.match_similarity_knn(X[:cut], X[cut], k=10)  # history strictly before the query row
    assert knn["indices"].max() < cut and np.all(np.diff(knn["distances"]) >= 0)
    an_res = an.robust_anomaly_scores(rows.overround_1x2.to_numpy())
    assert 0 <= an_res["anomaly"].mean() < 0.2
    mi = an.mutual_information_ranking(X, rows.y.to_numpy(), n_bins=10)
    assert mi["ranking"][0] == 0  # home/away strength ratio is the most informative 1X2 feature


def test_calibration_slope_of_market_and_vendor(rows):  # AN08
    yb = (rows.y == 0).astype(int).to_numpy()
    # Vendor 1X2 arrives in percentage points on PL-9/PL-10.
    # Convert the complete triplet to unit probabilities before clipping.
    vendor = rows[["prob_home_win", "prob_draw", "prob_away_win"]].to_numpy(dtype=float)
    total = vendor.sum(axis=1)
    assert np.all(np.isfinite(vendor)) and np.all(vendor >= 0)
    assert np.all(total > 0) and np.allclose(total, 100.0, atol=0.11, rtol=0)
    for p_home in (rows["mkt_h"].to_numpy(dtype=float), vendor[:, 0] / total):
        p = np.clip(p_home, 1e-4, 1 - 1e-4)
        r = an.calibration_slope_intercept(p, yb)
        assert 0.5 < r["slope"] < 1.5 and r["se_slope"] > 0


def test_entropy_pagerank_ou_on_real_league(rows):  # SP04, SP06, SP09
    lg = rows.competition.value_counts().index[0]
    d = rows[rows.competition == lg].reset_index(drop=True)
    h = sp.rolling_outcome_entropy(d.y.to_numpy(), 3, window=30)
    assert np.all(np.isnan(h[:30])) and np.all((h[30:] >= 0) & (h[30:] <= math.log(3) + 1e-12))
    teams = sorted(set(d.home) | set(d.away))
    ix = {t: i for i, t in enumerate(teams)}
    W = np.zeros((len(teams), len(teams)))
    for _, r in d.iterrows():  # loser → winner link
        if r.home_goals > r.away_goals:
            W[ix[r.away], ix[r.home]] += 1
        elif r.away_goals > r.home_goals:
            W[ix[r.home], ix[r.away]] += 1
    pr = sp.pagerank(W)
    assert pr.sum() == pytest.approx(1) and np.all(pr > 0)
    goals = (rows.home_goals + rows.away_goals).to_numpy(dtype=float)
    ou = sp.ou_ar1_fit(goals)
    assert abs(ou["phi"]) < 0.2  # consecutive matches' totals are close to uncorrelated


def test_score_gof_and_information_on_real_rows(rows):  # SD10, QR03
    tot = (rows.home_goals + rows.away_goals).to_numpy(dtype=int)
    lam = tot.mean()
    k = np.arange(9)
    probs = np.r_[stats.poisson.pmf(k, lam), stats.poisson.sf(8, lam)]
    obs = np.r_[np.bincount(np.minimum(tot, 9), minlength=10)[:9], (tot >= 9).sum()]
    g = sd.score_distribution_gof(obs, probs, n_fitted_params=1)
    assert g["df"] >= 1 and 0 <= g["p_value"] <= 1
    ven = rows[["prob_home_win", "prob_draw", "prob_away_win"]].to_numpy(dtype=float)
    ven = ven / ven.sum(axis=1, keepdims=True)
    mkt = rows[["mkt_h", "mkt_d", "mkt_a"]].to_numpy()
    kl = [qr.information_measures(m, v)["kl"] for m, v in zip(mkt[:500], ven[:500]) if np.all(v > 0)]
    assert len(kl) > 100 and np.median(kl) < 0.1


def test_real_data_ids_declared_in_registry_3b():
    assert {i for i in reg.REAL_DATA_TESTED_IDS if {x["slot_id"]: x["batch"] for x in reg.SLOTS}[i] == "3B"} == REAL_3B
