"""FAST + HARD tests for the shared scoring module (GATE 2)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.evaluation.scoring import (
    as_probability_vector,
    brier_score_multiclass,
    log_loss_multiclass,
    mean_log_loss,
    monthly_log_loss,
    v1_buggy_clip_then_expand,
)

pytestmark = pytest.mark.fast


def test_binary_expansion_happens_before_clip():
    vec = as_probability_vector([0.7], market="ht05")
    assert vec.shape == (2,)
    assert abs(vec[0] - 0.7) < 1e-12
    assert abs(vec[1] - 0.3) < 1e-12
    # V1 bug maps every positive scalar to [1, 0]
    buggy = v1_buggy_clip_then_expand([0.7])
    assert abs(buggy[0] - 1.0) < 1e-15
    assert abs(buggy[1] - 0.0) < 1e-15


def test_ht05_and_ou_class_encoding():
    over = as_probability_vector(0.62, market="ht05")
    assert list(over) == pytest.approx([0.62, 0.38], abs=1e-12)
    ou = as_probability_vector([0.4, 0.6], market="o25")
    assert list(ou) == pytest.approx([0.4, 0.6], abs=1e-12)
    # y=0 is Over / Yes; y=1 is Under / No
    ll_over = float(log_loss_multiclass([0.62], [0], market="ht05")[0])
    assert abs(ll_over - (-math.log(0.62))) < 1e-12
    ll_under = float(log_loss_multiclass([0.62], [1], market="ht05")[0])
    assert abs(ll_under - (-math.log(0.38))) < 1e-12


def test_one_x_two_encoding_home_draw_away():
    p = as_probability_vector([0.5, 0.3, 0.2], market="one_x_two")
    assert abs(p.sum() - 1.0) < 1e-12
    ll = log_loss_multiclass([p], [1], market="one_x_two")  # draw
    assert abs(float(ll[0]) - (-math.log(0.3))) < 1e-12


@pytest.mark.hard
def test_known_probabilities_match_sklearn_definition_within_1e_12():
    """Compare against the public sklearn log_loss / brier definitions.

    The formulas are implemented here so the HARD suite has zero skips when
    scikit-learn is not in requirements.lock. If sklearn is installed, the
    same vectors are also checked against sklearn.metrics directly.
    """
    rng = np.random.default_rng(20261130)
    p = rng.uniform(0.05, 0.95, size=200)
    y = rng.integers(0, 2, size=200)
    P = np.vstack([as_probability_vector(pi, market="ht05") for pi in p])
    ours = log_loss_multiclass(P, y, market="ht05")
    # sklearn.metrics.log_loss(y, P, labels=[0, 1]) == -mean(log(P[i, y[i]]))
    sk_def = -np.log(P[np.arange(len(y)), y])
    assert np.max(np.abs(ours - sk_def)) < 1e-12
    assert abs(float(ours.mean()) - float(sk_def.mean())) < 1e-12

    br = brier_score_multiclass(P, y, market="ht05")
    y1 = (y == 1).astype(float)
    p1 = P[:, 1]
    # sklearn brier_score_loss uses P(y=1); multiclass Brier is 2 * that.
    sk_brier_def = (p1 - y1) ** 2
    assert np.max(np.abs(br - 2.0 * sk_brier_def)) < 1e-12

    try:
        from sklearn.metrics import brier_score_loss, log_loss as sk_log_loss
    except ImportError:
        return
    sk_per = np.array([
        sk_log_loss([int(y[i])], P[i].reshape(1, -1), labels=[0, 1])
        for i in range(len(y))
    ], dtype=float)
    assert np.max(np.abs(ours - sk_per)) < 1e-12
    assert abs(float(ours.mean()) - float(sk_log_loss(y, P, labels=[0, 1]))) < 1e-12
    sk_br = np.array([brier_score_loss([y1[i]], [p1[i]]) for i in range(len(y))])
    assert np.max(np.abs(br - 2.0 * sk_br)) < 1e-12


@pytest.mark.hard
def test_monthly_logloss_no_longer_collapses_to_the_v1_9_6492_bug():
    # Two events in one month: p=0.7 over, outcomes over and under.
    records = [
        {"year_month": "2025-06", "preds": {"poisson": {"ht05": np.array([0.7])}}, "y": {"ht05": 0}},
        {"year_month": "2025-06", "preds": {"poisson": {"ht05": np.array([0.7])}}, "y": {"ht05": 1}},
        {"year_month": "2025-07", "preds": {"poisson": {"ht05": np.array([0.55])}}, "y": {"ht05": 0}},
    ]
    got = monthly_log_loss(records, "poisson", "ht05")
    expected_june = 0.5 * ((-math.log(0.7)) + (-math.log(0.3)))
    assert abs(got["2025-06"] - expected_june) < 1e-12
    assert abs(got["2025-07"] - (-math.log(0.55))) < 1e-12
    # V1 bug: clip [0.7] -> [1], expand [1,0]; under scores -log(eps)≈34.54
    buggy_losses = []
    for rec in records[:2]:
        p = v1_buggy_clip_then_expand(rec["preds"]["poisson"]["ht05"])
        yi = rec["y"]["ht05"]
        buggy_losses.append(-math.log(max(p[yi], 1e-15)))
    buggy_mean = float(np.mean(buggy_losses))
    assert buggy_mean > 5.0  # the 9.6492-class failure mode
    assert got["2025-06"] < 1.0


def test_mean_log_loss_rejects_wrong_class_count_for_1x2():
    with pytest.raises(Exception):
        mean_log_loss([0.9], [0], market="one_x_two")
