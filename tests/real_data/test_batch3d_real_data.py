"""REAL_DATA replay for Batch 3D (LIVE_ONLY) maths on historical HT states.

The CSVs have no in-play feed, but the half-time score is a genuine in-play state
observed at minute 45. LIVE_ONLY functions are *replayed* here on that state
(test-only; nothing is wired to a live feed or to PRE-MATCH pipelines). The
second-half intensity shape κ is estimated on the earlier chronological half and
evaluated on the later half. REAL_DATA_TESTED means "executed on real rows with
sane outputs"; not training, calibration or scientific validation.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.science import batch3_registry as reg
from futodds.science.live_only import goal_events as ge
from futodds.science.live_only import indicators as li
from futodds.science.live_only import state_models as sm
from tests.real_data.batch3_real import load_htft_rows

pytestmark = pytest.mark.real_data
REAL_3D = {"81", "86", "88", "218", "I97"}


@pytest.fixture(scope="module")
def split():
    df = load_htft_rows()
    half = len(df) // 2
    train, test = df.iloc[:half], df.iloc[half:].head(2000)
    ht = (train.ht_home_goals + train.ht_away_goals).sum()
    ft = (train.home_goals + train.away_goals).sum()
    second_share = 1 - ht / ft
    kappa = float(np.clip(2 * (2 * second_share - 1), -0.95, 0.95))  # ∫_45^90 share = (1 + κ/2)/2
    scale = ft / (train.vendor_home_gf_avg + train.vendor_away_gf_avg).sum()  # vendor averages → realised goals
    return test, kappa, scale


def test_second_half_shape_is_rising(split):
    _, kappa, scale = split
    assert 0.0 < kappa < 0.9 and 0.5 < scale < 1.5


def test_no_more_goals_after_ht(split):  # 81, 86, 218
    test, k, c = split
    p81 = np.array([ge.no_more_goals_probability(r.vendor_home_gf_avg * c, r.vendor_away_gf_avg * c, 45, kappa=k)
                    for r in test.itertuples()])
    p218 = np.array([ge.no_more_goals_given_state(int(r.ht_home_goals), int(r.ht_away_goals), r.vendor_home_gf_avg * c,
                                                  r.vendor_away_gf_avg * c, 45, kappa=k) for r in test.itertuples()])
    p86 = np.array([ge.goal_before_full_time(r.vendor_home_gf_avg * c, r.vendor_away_gf_avg * c, 45, kappa=k)
                    for r in test.itertuples()])
    y = ((test.home_goals + test.away_goals) == (test.ht_home_goals + test.ht_away_goals)).to_numpy(float)
    assert np.allclose(p81 + p86, 1)
    for p in (p81, p218):
        assert abs(p.mean() - y.mean()) < 0.05  # mean calibration
        base = np.mean((y.mean() - y) ** 2)  # in-sample climatology Brier (hard baseline)
        assert np.mean((p - y) ** 2) < base + 0.01


def test_live_markov_from_ht_state(split):  # 88, I97
    test, k, c = split
    ph, ll = [], []
    for r in test.itertuples():
        m = sm.live_markov_model(int(r.ht_home_goals), int(r.ht_away_goals), 45, r.vendor_home_gf_avg * c,
                                 r.vendor_away_gf_avg * c, kappa=k)
        p = np.array([m["p_home"], m["p_draw"], m["p_away"]])
        ph.append(p[0])
        ll.append(-math.log(max(p[r.y], 1e-12)))
    y_home = (test.y.to_numpy() == 0).astype(float)
    rel = li.live_prediction_reliability(np.array(ph), y_home)
    freq = np.bincount(test.y, minlength=3) / len(test)
    clim = -np.sum(freq * np.log(freq))
    assert np.mean(ll) < clim - 0.15  # knowing the HT score must beat FT climatology clearly
    assert rel["ece"] < 0.06 and rel["n"] == len(test)


def test_real_3d_ids_registered():
    b = {s["slot_id"]: s["batch"] for s in reg.SLOTS}
    assert {i for i in reg.REAL_DATA_TESTED_IDS if b[i] == "3D"} == REAL_3D
