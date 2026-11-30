"""Consistency checks on the committed PRE-MATCH engine results (owner t462u).

Each league × market breakdown must score every model on the SAME matched sample.
Sample sizes and data gaps must be reported. Odds must never be features, and no
certification may be claimed.
"""

from __future__ import annotations

import csv
import json
import pathlib
from collections import defaultdict

import pytest

pytestmark = pytest.mark.fast
DOCS = pathlib.Path(__file__).resolve().parents[2] / "docs" / "engines"
MARKETS = {"1x2_ft", "over_under_2_5_ft", "btts_ft", "over_0_5_ht", "correct_score_ft"}
COMPARATORS = {"bookmaker_shin", "futodds_original", "market_proportional"}


@pytest.fixture(scope="module")
def summary():
    return json.loads((DOCS / "prematch_engine_results.json").read_text())


@pytest.fixture(scope="module")
def rows():
    return list(csv.DictReader((DOCS / "prematch_engine_league_market_model.csv").open()))


def test_every_group_uses_one_matched_sample(rows):
    n_by = defaultdict(set)
    models_by = defaultdict(set)
    for r in rows:
        n_by[(r["market"], r["league"])].add(int(r["n"]))
        models_by[(r["market"], r["league"])].add(r["model"])
    assert set(m for m, _ in n_by) == MARKETS
    for key, ns in n_by.items():
        assert len(ns) == 1, key  # identical n for every model within a league x market
        assert {"ENGINE_stack", "ENGINE_per_league", "dixon_coles+raw"} <= models_by[key]
        if key[0] != "correct_score_ft":
            assert COMPARATORS <= models_by[key], key


def test_league_rows_partition_the_matched_sample(rows, summary):
    for mk, v in summary["markets"].items():
        ns = {r["league"]: int(r["n"]) for r in rows if r["market"] == mk and r["model"] == "ENGINE_stack"}
        assert ns["ALL"] == v["n_matched"] == sum(n for lg, n in ns.items() if lg != "ALL")
        assert v["n_matched"] <= v["data_gaps"]["eligible_eval_rows"]


def test_flags_and_no_certification(summary):
    meta = summary["meta"]
    assert meta["odds_used_as_features"] is False
    assert meta["odds_timestamp_pre_kickoff_verified"] is False
    assert "NONE" in meta["scientific_certification"]
    md = (DOCS / "PREMATCH_ENGINE_RESULTS.md").read_text()
    for needle in ("PRELIMINARY", "Data gaps", "Cards and Asian handicap", "Corners", "same matched sample"):
        assert needle.lower() in md.lower(), needle
    assert "scientifically validated" not in md.lower()
