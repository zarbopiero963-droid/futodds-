"""REAL_DATA battery for Batch 3 slots exercised on historical CSV rows.

Fail-closed under FUTODDS_STRICT_DATA=1 / FUTODDS_CERT_MODE=FULL. REAL_DATA_TESTED
means "executed on real rows with sane outputs"; it is not training,
calibration or scientific validation. Splits are chronological.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import batch3_registry as reg
from futodds.science import market_engines_b3 as mk
from futodds.science import ml_models as ml
from futodds.science import model_selection as ms
from futodds.science.b3_common import multiclass_log_loss
from tests.real_data.batch3_real import load_1x2_rows

pytestmark = pytest.mark.real_data


@pytest.fixture(scope="module")
def rows():
    return load_1x2_rows()


def _xy(df):
    X = np.column_stack([np.log(df.mkt_h / df.mkt_a), np.log(df.mkt_d), df.vendor_home_gf_avg, df.vendor_away_gf_avg])
    return X, df.y.to_numpy()


def test_real_rows_are_chronological(rows):
    assert rows.kickoff.is_monotonic_increasing and len(rows) >= 1000


def test_classifiers_on_real_rows_chronological_holdout(rows):
    X, y = _xy(rows)
    cut = int(0.7 * len(y))
    assert rows.kickoff.iloc[cut - 1] <= rows.kickoff.iloc[cut]
    for fit, pred in [(ml.multinomial_logistic_fit, ml.multinomial_logistic_predict_proba),
                      (ml.ordinal_logit_fit, ml.ordinal_logit_predict_proba),
                      (ml.gaussian_naive_bayes_fit, ml.gaussian_naive_bayes_predict_proba)]:
        P = pred(fit(X[:cut], y[:cut], 3), X[cut:])
        assert np.allclose(P.sum(axis=1), 1) and multiclass_log_loss(P, y[cut:]) < math.log(3)
    yb = (y == 0).astype(int)
    m = ml.logistic_regression_fit(X[:cut], yb[:cut])
    assert m["converged"]
    age = (rows.kickoff.iloc[cut - 1] - rows.kickoff.iloc[:cut]).dt.days.to_numpy().astype(float)
    md = ml.time_decay_logistic_fit(X[:cut], yb[:cut], age, xi=0.002)
    assert np.all(np.isfinite(md["coef"]))


def test_pooling_and_comparison_on_real_rows(rows):
    y = rows.y.to_numpy()
    mkt = rows[["mkt_h", "mkt_d", "mkt_a"]].to_numpy()
    ven = rows[["ven_h", "ven_d", "ven_a"]].to_numpy()
    w = ms.meta_learner_weights([mkt, ven], y)["weights"]
    assert abs(w.sum() - 1) < 1e-9
    dm = ms.diebold_mariano_test(-np.log(mkt[np.arange(len(y)), y]), -np.log(ven[np.arange(len(y)), y]))
    assert 0 <= dm["p_value"] <= 1
    bt = ms.champion_challenger_backtest(mkt, ven, y)
    assert bt["n"] == len(y)
    pr = ms.market_predictability(mkt, y)
    assert pr["skill_score"] > 0  # bookmaker odds beat climatology on real rows


def test_market_engines_on_real_vendor_rates(rows):
    for lh, la in rows[["vendor_home_gf_avg", "vendor_away_gf_avg"]].head(200).to_numpy():
        lh, la = max(float(lh), 0.05), max(float(la), 0.05)
        cs = mk.clean_sheet_engine(lh, la, model="independent_poisson", max_goals=15)
        wn = mk.win_to_nil_engine(lh, la, model="independent_poisson", max_goals=15)
        assert wn["p_home_win_to_nil"] <= cs["p_home_clean_sheet"] + 1e-12
        from futodds.science.distributions import independent_poisson_score_matrix
        M, _ = independent_poisson_score_matrix(lh, la, 15)
        gt = mk.goal_threshold_engine(M, max_threshold=3)
        assert 0 <= gt["total"][3]["p"] <= gt["total"][1]["p"] <= 1
        ce = mk.conditional_event_engine(M, "over_2_5", "btts")
        assert 0 <= ce["p_a_given_b"] <= 1


def test_real_data_ids_declared_in_registry():
    assert {i for i in reg.REAL_DATA_TESTED_IDS if {x["slot_id"]: x["batch"] for x in reg.SLOTS}[i] == "3A"} == {"151", "152", "153", "159", "166", "172", "179", "204", "205", "209", "213", "306", "317"}
