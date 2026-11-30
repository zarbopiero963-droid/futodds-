"""Leakage guards for the per-league PRE-MATCH engines (owner t462u).

- Only pre-kickoff information may reach an engine. Inputs are restricted to the lab-model
  probabilities from history plus league, cut-off and availability timestamps.
- Outcomes are read only when they were available strictly before a month's first cut-off.
  Mutating any later outcome must leave every earlier prediction bit-identical.
- Bookmaker odds and Futodds probabilities are comparators only. The CSV odds carry no
  pre-kickoff timestamp, so they must never be engine features.
"""

from __future__ import annotations

import ast
import importlib.util
import pathlib

import numpy as np
import pytest

from futodds.engines import league_walkforward as lw

pytestmark = pytest.mark.fast
ROOT = pathlib.Path(__file__).resolve().parents[2]
FORBIDDEN_FEATURE_TOKENS = ("home_goals", "away_goals", "ht_home", "ht_away", "corners", "odds_", "prob_",
                            "vendor_", "bookmaker", "futodds_original", "market_proportional", "status")


def _synthetic(n_per_month=400, months=8, seed=0):
    rng = np.random.default_rng(seed)
    start = np.datetime64("2025-01-01T12:00", "ns").astype(np.int64)
    day = 86_400 * 10**9
    cutoff = np.sort(start + rng.integers(0, months * 30, n_per_month * months) * day)
    avail = cutoff + 150 * 60 * 10**9
    league = rng.choice(["A", "B", "C"], cutoff.size, p=[0.6, 0.3, 0.1])
    p = rng.uniform(0.1, 0.9, cutoff.size)
    y = np.where(rng.uniform(size=p.size) < p ** 1.4, 0, 1)
    base = {"m1": np.c_[p, 1 - p], "m2": np.c_[np.clip(p + 0.1, 0.01, 0.99), 1 - np.clip(p + 0.1, 0.01, 0.99)]}
    return lw.MarketData("o25", league.astype(str), cutoff, avail, y, base)


def _run(md):
    return lw.run_league_engines(md, n_min_league=150, n_min_pooled=150, n_min_select=100)


def test_future_outcomes_cannot_change_past_predictions():
    md = _synthetic()
    ref = _run(md)
    months = md.months
    for cut_month in np.unique(months)[2:6]:
        t_cut = md.cutoff_ns[months == cut_month].min()
        y2 = md.y.copy()
        future = md.avail_ns >= t_cut
        y2[future] = 1 - y2[future]  # flip every outcome not yet available at t_cut
        # (a) outcomes only: the cut month itself is fitted on avail < t_cut, so it is unchanged too
        out = _run(lw.MarketData(md.market, md.league, md.cutoff_ns, md.avail_ns, y2, md.base))
        upto = months <= cut_month
        for bc, P in ref["preds"].items():
            assert np.array_equal(P[upto], out["preds"][bc][upto], equal_nan=True), bc
        assert np.array_equal(ref["engine"][upto], out["engine"][upto], equal_nan=True)
        assert np.array_equal(ref["choice"][upto], out["choice"][upto])
        # (b) outcomes and every later forecast: all earlier months are unchanged
        base2 = {b: P.copy() for b, P in md.base.items()}
        later = md.cutoff_ns >= t_cut
        for P in base2.values():
            P[later] = P[later][:, ::-1]
        out2 = _run(lw.MarketData(md.market, md.league, md.cutoff_ns, md.avail_ns, y2, base2))
        before = months < cut_month
        assert np.array_equal(ref["engine"][before], out2["engine"][before], equal_nan=True)
        assert not np.array_equal(ref["engine"][upto & ~before], out2["engine"][upto & ~before], equal_nan=True)


def test_stacked_engine_future_outcomes_cannot_change_past():
    md = _synthetic(seed=3)
    ref = lw.run_stacked_engine(md, n_min_league=300, n_min_pooled=150)["engine"]
    months = md.months
    for cut_month in np.unique(months)[2:6]:
        t_cut = md.cutoff_ns[months == cut_month].min()
        y2 = md.y.copy()
        y2[md.avail_ns >= t_cut] = 1 - y2[md.avail_ns >= t_cut]
        out = lw.run_stacked_engine(lw.MarketData(md.market, md.league, md.cutoff_ns, md.avail_ns, y2, md.base),
                                    n_min_league=300, n_min_pooled=150)["engine"]
        upto = months <= cut_month
        assert np.array_equal(ref[upto], out[upto], equal_nan=True)


def test_engine_ignores_comparators_and_extra_columns():
    md = _synthetic(seed=1)
    a = _run(md)
    md.extra.update({"odds_ft_home": np.full(md.y.size, 1.5), "futodds_original": np.random.rand(md.y.size, 2)})
    b = _run(md)
    assert np.array_equal(a["engine"], b["engine"], equal_nan=True)


def test_availability_must_follow_cutoff():
    md = _synthetic()
    with pytest.raises(ValueError):
        lw.MarketData(md.market, md.league, md.cutoff_ns, md.cutoff_ns, md.y, md.base)


@pytest.mark.parametrize("fname", ["run_league_engines", "run_stacked_engine"])
def test_engine_module_reads_only_whitelisted_inputs(fname):
    tree = ast.parse((ROOT / "src/futodds/engines/league_walkforward.py").read_text())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == fname)
    attrs = {n.attr for n in ast.walk(fn) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
             and n.value.id == "md"}
    assert attrs <= set(lw.ALLOWED_ENGINE_INPUTS) | {"months"}, attrs
    src = ast.get_source_segment((ROOT / "src/futodds/engines/league_walkforward.py").read_text(), fn)
    for tok in FORBIDDEN_FEATURE_TOKENS:
        assert tok not in src, tok


def _load_script():
    spec = importlib.util.spec_from_file_location("train_prematch_engines", ROOT / "scripts/train_prematch_engines.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_training_script_feeds_only_lab_models_as_engine_inputs():
    s = _load_script()
    assert not set(s.LAB_MODELS) & set(s.COMPARATORS)
    assert set(s.LAB_MODELS) == set(lw.LAB_MODELS)
    tree = ast.parse((ROOT / "scripts/train_prematch_engines.py").read_text())
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "MarketData"]
    assert len(calls) == 1
    base_arg = calls[0].args[5]
    assert isinstance(base_arg, ast.Name) and base_arg.id == "base"
    base_assign = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "base"]
    comp = base_assign[0].value
    assert isinstance(comp, ast.DictComp) and ast.unparse(comp.generators[0].iter) == "LAB_MODELS"
    assert s.WARMUP_END > np.datetime64("2025-06-01")  # scored window starts after the calibration warm-up
