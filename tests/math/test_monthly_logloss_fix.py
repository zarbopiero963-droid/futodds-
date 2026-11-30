"""Dedicated mathematical regression for the V1 monthly Over 0.5 HT bug."""

from __future__ import annotations

import math

import numpy as np
import pytest

from futodds.evaluation.scoring import monthly_log_loss, v1_buggy_clip_then_expand

pytestmark = pytest.mark.fast


def test_v1_monthly_mean_reproduced_then_fixed():
    # Simulate a month in which 28% of HT results are under (y=1) and p_over=0.72
    # for every event — close to the scale of the published 9.6492 artefact
    # when the V1 bug maps p -> 1 and under events score -log(1e-15).
    n, n_under = 1000, 280
    recs = []
    for i in range(n):
        y = 1 if i < n_under else 0
        recs.append(
            {
                "year_month": "2026-01",
                "preds": {"poisson": {"ht05": np.array([0.72])}},
                "y": {"ht05": y},
            }
        )
    fixed = monthly_log_loss(recs, "poisson", "ht05")["2026-01"]
    expected = (n_under * (-math.log(0.28)) + (n - n_under) * (-math.log(0.72))) / n
    assert abs(fixed - expected) < 1e-12
    buggy = []
    for r in recs:
        p = v1_buggy_clip_then_expand(r["preds"]["poisson"]["ht05"])
        buggy.append(-math.log(max(float(p[int(r["y"]["ht05"])]), 1e-15)))
    buggy_mean = float(np.mean(buggy))
    # Under events contribute ~34.54; 28% * 34.54 ≈ 9.67, the reported class of error.
    assert 8.0 < buggy_mean < 12.0
    assert fixed < 1.0
