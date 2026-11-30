"""Batched score-matrix expansion matches scalar predict_all within 1e-12."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from futodds.benchmark.vectorized_expand import (
    collect_predict_components,
    correct_score_grid_batch,
    expand_components,
    ht_over_from_lams_batch,
    independent_nb_matrices_batch,
    independent_poisson_matrices_batch,
    dixon_coles_matrices_batch,
)
from futodds.benchmark.walkforward import (
    LabState,
    _ht_over_from_lams,
    predict_all,
    update_state,
)
from futodds.science.distributions import (
    correct_score_grid_from_matrix,
    dixon_coles_score_matrix,
    independent_negative_binomial_score_matrix,
    independent_poisson_score_matrix,
)


def test_batch_poisson_and_dc_and_nb_and_ht_match_scalar():
    rng = np.random.default_rng(11)
    n = 40
    lh = rng.uniform(0.4, 2.5, size=n)
    la = rng.uniform(0.3, 2.2, size=n)
    rho = rng.uniform(-0.05, 0.08, size=n)
    alpha = np.full(n, 0.1804)
    poi = independent_poisson_matrices_batch(lh, la, 7, renormalize=True)
    dc = dixon_coles_matrices_batch(lh, la, rho, 7, renormalize=True)
    nb = independent_nb_matrices_batch(lh, la, alpha, alpha, 7, renormalize=True)
    ht = ht_over_from_lams_batch(0.45 * lh, 0.45 * la)
    for i in range(n):
        m, _ = independent_poisson_score_matrix(lh[i], la[i], 7, renormalize=True)
        assert np.max(np.abs(poi[i] - m)) < 1e-12
        m, _ = dixon_coles_score_matrix(lh[i], la[i], rho[i], 7, renormalize=True)
        assert np.max(np.abs(dc[i] - m)) < 1e-12
        m, _ = independent_negative_binomial_score_matrix(lh[i], la[i], alpha[i], alpha[i], 7, renormalize=True)
        assert np.max(np.abs(nb[i] - m)) < 1e-12
        scalar_ht = _ht_over_from_lams(0.45 * lh[i], 0.45 * la[i])
        assert abs(float(ht[i]) - scalar_ht) < 1e-12
        cs_b = correct_score_grid_batch(poi[i : i + 1])[0]
        cs_s = correct_score_grid_from_matrix(poi[i])
        assert np.max(np.abs(cs_b - cs_s)) < 1e-12


def test_expand_components_matches_predict_all():
    state = LabState()
    t0 = pd.Timestamp("2025-03-01T15:00:00Z")
    rng = np.random.default_rng(5)
    rows = []
    for i in range(80):
        row = {
            "home_key": f"H{i % 12}",
            "away_key": f"A{(i + 3) % 12}",
            "competition": "LG_TEST",
            "home_goals": int(rng.integers(0, 4)),
            "away_goals": int(rng.integers(0, 4)),
            "ht_home_goals": int(rng.integers(0, 2)),
            "ht_away_goals": int(rng.integers(0, 2)),
            "odds_ft_home": 2.1,
            "odds_ft_draw": 3.4,
            "odds_ft_away": 3.5,
            "odds_over_25": 1.9,
            "odds_under_25": 1.95,
            "odds_btts_yes": 1.85,
            "odds_btts_no": 2.05,
            "odds_over_05_ht": 1.35,
            "odds_under_05_ht": 3.2,
            "prob_home_win": 0.44,
            "prob_draw": 0.28,
            "prob_away_win": 0.28,
            "prob_over_25": 0.51,
            "prob_under_25": 0.49,
            "prob_btts_yes": 0.53,
            "prob_btts_no": 0.47,
            "prob_over_05_ht": 0.72,
        }
        update_state(state, row, t0 + pd.Timedelta(days=i), (1.3, 1.1))
        if i >= 20:
            rows.append(row)
    state.rho = 0.04
    state.alpha_nb = 0.18
    t = t0 + pd.Timedelta(days=80)
    models = (
        "empirical_baseline",
        "poisson",
        "dixon_coles",
        "dynamic_elo",
        "gamma_poisson",
        "hierarchical_eb",
        "bookmaker_shin",
        "futodds_original",
    )
    comps = [collect_predict_components(state, r, t) for r in rows]
    expanded = expand_components(comps, models=models)
    assert len(expanded) == len(rows)
    max_abs = 0.0
    for rec, row in zip(expanded, rows):
        gold = predict_all(state, row, t)
        for model in models:
            for market in ("one_x_two", "o25", "btts", "ht05", "cs"):
                a, b = rec[model][market], gold[model][market]
                if a is None or b is None:
                    assert a is None and b is None, (model, market, a, b)
                    continue
                a = np.asarray(a, dtype=float)
                b = np.asarray(b, dtype=float)
                assert a.shape == b.shape, (model, market, a.shape, b.shape)
                err = float(np.max(np.abs(a - b)))
                max_abs = max(max_abs, err)
                assert err < 1e-12, (model, market, err)
    assert max_abs < 1e-12
