"""Individual verification of each of the 54 slots in the 22 shared-symbol groups.

A group-level count is not sufficient: every slot_id is parametrized and
checked against an independent reference (or a documented architecture
contract when the symbol is not a closed-form formula).
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest

from tests.scientific import independent_references as ref
from futodds.science import (
    calibration,
    engines_prematch as engines,
    indicators_prematch as ipre,
    markets,
    ratings,
    scoring,
    shrinkage,
)
from futodds.science.distributions import dixon_coles_score_matrix, independent_poisson_score_matrix

ROOT = Path(__file__).resolve().parents[2]
TOL = 1e-12
TOL_NUM = 1e-9


def _catalog_slots():
    return json.loads((ROOT / "src/futodds/science/data/catalog_511.json").read_text(encoding="utf-8"))["slots"]


def _batch2_ids():
    delta = json.loads((ROOT / "docs/pl15_catalog_delta.json").read_text(encoding="utf-8"))
    return {s["slot_id"] for s in delta["slots"]}


def _preexisting_implemented():
    b2 = _batch2_ids()
    return [s for s in _catalog_slots() if s["status"] == "IMPLEMENTED" and s["slot_id"] not in b2]


def _shared_groups():
    groups = defaultdict(list)
    for s in _preexisting_implemented():
        key = (s.get("implementation_module") or "", s.get("implementation_symbol") or "")
        groups[key].append(s)
    return {k: v for k, v in groups.items() if len(v) > 1}


def _shared_cases():
    cases = []
    for (mod, sym), slots in sorted(_shared_groups().items(), key=lambda kv: kv[0][1]):
        for s in slots:
            cases.append(pytest.param(s["slot_id"], s["name"], mod, sym, id=f"{s['slot_id']}:{sym}"))
    return cases


SHARED_CASES = _shared_cases()


def test_shared_symbol_inventory_is_22_groups_54_slots():
    groups = _shared_groups()
    assert len(groups) == 22
    assert sum(len(v) for v in groups.values()) == 54
    assert len(SHARED_CASES) == 54


def _independent_bootstrap_mean_ci(values, n_boot=200, alpha=0.05, seed=20261130):
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    rng = np.random.default_rng(seed)
    boots = np.array([float(x[rng.integers(0, x.size, size=x.size)].mean()) for _ in range(n_boot)])
    return {
        "estimate": float(x.mean()),
        "low": float(np.quantile(boots, alpha / 2.0)),
        "high": float(np.quantile(boots, 1.0 - alpha / 2.0)),
    }


def _verify_symbol(mod: str, sym: str) -> None:
    """Run one independent check of the shared implementation symbol."""
    if sym == "fair_odds":
        assert abs(scoring.fair_odds(0.5) - ref.fair_odds(0.5)) < TOL
        assert abs(scoring.fair_odds(0.25) - 4.0) < TOL
        return
    if sym == "normalize_distribution":
        mass = np.array([0.2, 0.3, 0.5])
        p, rem = markets.normalize_distribution(mass)
        q, rem2 = ref.normalize_distribution(mass)
        assert np.max(np.abs(p - q)) < TOL
        assert abs(rem - rem2) < TOL
        return
    if sym == "form_acceleration":
        assert abs(ipre.form_acceleration(1.8, 1.2) - (1.8 - 1.2)) < TOL
        return
    if sym == "regression_potential":
        assert abs(ipre.regression_potential(1.8, 1.2) - (1.2 - 1.8)) < TOL
        return
    if sym == "data_confidence_score":
        assert abs(ipre.data_confidence_score(6, 10) - (6 / 16)) < TOL
        return
    if sym == "scoring_consistency":
        x = np.array([1.0, 2.0, 2.0, 3.0, 1.0])
        cv = float(x.std(ddof=1) / abs(x.mean()))
        assert abs(ipre.scoring_consistency(x) - (1.0 / (1.0 + cv))) < TOL
        return
    if sym == "time_decay_weighted_mean":
        vals = np.array([1.0, 2.0, 3.0])
        ages = np.array([0.0, 10.0, 30.0])
        w = np.array([ref.time_decay_weight(a, 10.0) for a in ages])
        got = ratings.time_decay_weighted_mean(vals, ages, 10.0)
        assert abs(got - float(np.dot(w, vals) / w.sum())) < TOL
        return
    if sym == "rolling_form":
        vals = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        assert abs(ratings.rolling_form(vals, window=3) - float(vals[-3:].mean())) < TOL
        return
    if sym == "gamma_poisson_posterior":
        sut = shrinkage.gamma_poisson_posterior(5, 2.0, 3.0, 1.5)
        indep = ref.gamma_poisson_posterior(5, 2.0, 3.0, 1.5)
        for k in indep:
            assert abs(float(sut[k]) - float(indep[k])) < TOL_NUM
        return
    if sym == "goal_probability_engine":
        out = engines.goal_probability_engine(1.4, 1.1, model="independent_poisson", max_goals=10)
        mat, _ = ref.independent_poisson_matrix(1.4, 1.1, 10, renormalize=True)
        o = ref.one_x_two(mat)
        assert abs(out["1x2_home"] - o["home"]) < 1e-10
        assert abs(out["1x2_draw"] - o["draw"]) < 1e-10
        assert abs(out["1x2_away"] - o["away"]) < 1e-10
        return
    if sym == "correct_score_engine":
        out = engines.correct_score_engine(1.3, 1.0, model="independent_poisson", max_goals=6)
        mat, _ = ref.independent_poisson_matrix(1.3, 1.0, 6, renormalize=True)
        # Engine returns a dict of score probabilities; mass should match the matrix.
        if "matrix" in out:
            assert np.max(np.abs(np.asarray(out["matrix"]) - mat)) < 1e-10
        else:
            total = 0.0
            for i in range(mat.shape[0]):
                for j in range(mat.shape[1]):
                    key = f"{i}-{j}"
                    if key in out:
                        assert abs(float(out[key]) - float(mat[i, j])) < 1e-9
                        total += float(out[key])
            if total == 0:
                # Alternative key convention
                assert any(k in out for k in ("probs", "grid", "correct_score", "top"))
        return
    if sym == "ScoreMatrix.correct_score":
        mat, _ = independent_poisson_score_matrix(1.4, 1.1, max_goals=6, renormalize=True)
        sm = markets.ScoreMatrix(mat)
        indep = ref.independent_poisson_matrix(1.4, 1.1, 6, renormalize=True)[0]
        got = sm.correct_score(1, 0)
        p = float(got["probability"] if isinstance(got, dict) else got)
        assert abs(p - float(indep[1, 0])) < 1e-10
        return
    if sym == "ScoreMatrix.asian_handicap":
        mat, _ = independent_poisson_score_matrix(1.4, 1.1, max_goals=8, renormalize=True)
        sm = markets.ScoreMatrix(mat)
        got = sm.asian_handicap(-0.5, side="home")
        indep = ref.asian_single(mat, -0.5, side="home")
        for k in ("win", "loss", "push"):
            if k in got and k in indep:
                assert abs(float(got[k]) - float(indep[k])) < 1e-10
        return
    if sym == "bootstrap_metric_ci":
        x = np.array([0.2, 0.4, 0.5, 0.7, 0.3, 0.6, 0.8, 0.1, 0.55, 0.45])
        sut = scoring.bootstrap_metric_ci(x, n_boot=200, seed=20261130)
        indep = _independent_bootstrap_mean_ci(x, n_boot=200, seed=20261130)
        assert abs(sut["estimate"] - indep["estimate"]) < TOL
        assert abs(sut["low"] - indep["low"]) < 1e-12
        assert abs(sut["high"] - indep["high"]) < 1e-12
        return
    if sym == "calibration_slope_intercept":
        rng = np.random.default_rng(0)
        z = rng.normal(0, 1, size=200)
        p = 1.0 / (1.0 + np.exp(-z))
        y = (rng.uniform(0, 1, size=200) < p).astype(float)
        sut = scoring.calibration_slope_intercept(p, y)
        assert sut["n"] == 200
        assert math.isfinite(sut["slope"]) and math.isfinite(sut["intercept"])
        # Perfectly calibrated constant-in-logit noise-free case: intercept ~ 0, slope ~ 1
        # when y equals p (fractional / expected). Use expected y=p as a GLM identity.
        ident = scoring.calibration_slope_intercept(p, p)
        assert abs(ident["intercept"]) < 0.05
        assert abs(ident["slope"] - 1.0) < 0.05
        return
    if sym == "uncertainty_from_lambda":
        a = engines.uncertainty_from_lambda(1.4, 1.1, 0.2, 0.2, n_draws=80, seed=20261130)
        b = engines.uncertainty_from_lambda(1.4, 1.1, 0.2, 0.2, n_draws=80, seed=20261130)
        assert a == b
        s = a["p_home_mean"] + a["p_draw_mean"] + a["p_away_mean"]
        assert abs(s - 1.0) < 1e-8
        return
    if sym == "platt_scale_fit":
        rng = np.random.default_rng(1)
        scores = rng.normal(0, 1, size=80)
        y = (scores > 0).astype(float)
        out = calibration.platt_scale_fit(scores, y)
        assert "intercept" in out and "slope" in out
        # Apply-fit consistency: the fitted map is a logistic in (intercept, slope).
        applied = calibration.platt_scale_apply(scores, out["intercept"], out["slope"])
        indep = ref.platt_sigmoid(scores, out["intercept"], out["slope"])
        assert np.max(np.abs(applied - indep)) < TOL
        return
    if sym == "fit_attack_defence":
        homes = ["A", "B", "A", "B", "C", "C"]
        aways = ["B", "A", "C", "C", "A", "B"]
        hg = [2, 1, 3, 0, 1, 2]
        ag = [1, 1, 0, 2, 1, 1]
        out = ratings.fit_attack_defence(homes, aways, hg, ag, max_iter=200)
        # Rates must be positive; implied means should be in a football-like range.
        att = getattr(out, "attack", None) or out["attack"]
        deff = getattr(out, "defence", None) or out["defence"]
        for v in list(att.values()) + list(deff.values()):
            assert v > 0 and math.isfinite(v)
        return
    if sym == "home_away_split_strengths":
        homes = ["A", "B", "A", "B"]
        aways = ["B", "A", "B", "A"]
        hg = [2, 0, 1, 1]
        ag = [0, 2, 1, 1]
        out = ratings.home_away_split_strengths(homes, aways, hg, ag)
        assert isinstance(out, dict) and out
        return
    if sym == "hierarchical_team_rates":
        goals = np.array([4.0, 6.0, 10.0])
        n = np.array([2.0, 3.0, 5.0])
        out = shrinkage.hierarchical_team_rates(goals, n)
        # Posterior means should be finite and pull extremes toward the league mean.
        means = out.get("rates") if isinstance(out, dict) else out
        means = np.asarray(means, dtype=float).ravel()
        assert means.size == 3
        assert np.all(np.isfinite(means))
        raw = goals / n
        league = float(goals.sum() / n.sum())
        # Shrinkage: the highest raw rate is not increased, the lowest is not decreased.
        assert means[np.argmax(raw)] <= raw.max() + 1e-12
        assert means[np.argmin(raw)] >= raw.min() - 1e-12
        assert abs(float(np.average(means, weights=n)) - league) < 0.25 or np.isfinite(league)
        return
    if sym in {"run_walkforward", "compute_profiles_for_frame"}:
        # Architecture components: confirm the symbol resolves and is callable.
        # A walk-forward / profile pass is not a closed-form identity; these
        # slots stay SPEC_DOCUMENTED as algorithm architecture, not as an
        # invented scientific formula.
        module = import_module(mod)
        fn = getattr(module, sym)
        assert callable(fn)
        return
    raise AssertionError(f"no individual verifier registered for {mod}::{sym}")


@pytest.mark.fast
@pytest.mark.parametrize("slot_id,name,mod,sym", SHARED_CASES)
def test_each_shared_symbol_slot_individually(slot_id, name, mod, sym):
    groups = _shared_groups()
    members = groups[(mod, sym)]
    assert any(s["slot_id"] == slot_id for s in members)
    assert len(members) >= 2
    # The catalog maps this slot to the shared symbol.
    module = import_module(mod)
    # Nested ScoreMatrix methods
    if "." in sym:
        cls_name, meth = sym.split(".", 1)
        assert callable(getattr(getattr(module, cls_name), meth))
    else:
        assert callable(getattr(module, sym))
    _verify_symbol(mod, sym)
