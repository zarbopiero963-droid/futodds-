"""REAL_DATA / FULL pre-certification audit.

This module is fail-closed: running it under FUTODDS_CERT_MODE=FULL or
via ``pytest -m real_data`` (which forces FULL) fails the test if any
mandatory dataset is missing. It never pytest.skip.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import pytest

from futodds.benchmark.certification import require_all_mandatory, require_dataset
from futodds.benchmark.precertification import (
    build_precertification_report,
    future_perturbation_test,
)
from futodds.identity import forbid_cross_namespace_join, IdentityError


pytestmark = pytest.mark.real_data


def _outputs() -> Path:
    return Path(os.environ.get("FUTODDS_SCIENCE_OUTPUTS", "/workspace/futodds/science_bench/outputs"))


def _force_full() -> str:
    # This suite is always strict, regardless of the process default.
    return "FULL"


def test_mandatory_datasets_fail_closed_when_absent():
    paths = require_all_mandatory(mode=_force_full(), outputs_dir=_outputs())
    assert "benchmark_walkforward_json" in paths
    assert paths["team_profiles_prematch"].stat().st_size > 0


def test_feature_timestamps_and_collisions_and_perturbation():
    outputs = _outputs()
    require_all_mandatory(mode=_force_full(), outputs_dir=outputs)
    matches = pd.read_parquet(outputs / "matches_prepared.parquet")
    id_path = outputs / "id_betfair_namespace.parquet"
    id_frame = pd.read_parquet(id_path) if id_path.is_file() else None
    bench = json.loads((outputs / "benchmark_walkforward_v1.json").read_text(encoding="utf-8"))
    # OOS n comes from market tables; row ids may not be stored. We still
    # assert that eval eligibility is primary-only on the prepared frame.
    # Real-data perturbation on a chronological slice (fast, still real rows).
    compact = pd.read_parquet(outputs / "matches_compact.parquet")
    compact = compact.sort_values(["kickoff", "home", "away"]).reset_index(drop=True)
    # Take a mid-season slice of 80 real rows.
    start = min(4000, max(0, len(compact) - 120))
    sample = compact.iloc[start : start + 80].copy()
    report = build_precertification_report(
        matches,
        id_betfair_frame=id_frame,
        perturbation_sample=sample,
    )
    feat = report["feature_timestamps"]
    assert feat["kickoff_timezone"] == "UTC"
    assert feat["kickoff_utc_explicit"] is True
    assert feat["row_id_is_kickoff_utc_stable_order"] is True
    assert feat["vendor_timestamp_verdict"] == "TEMPORAL_STATUS_UNVERIFIED_CAVEAT"
    assert feat["vendor_or_futodds_columns_with_unproven_prematch_timestamp"]

    coll = report["collision_handling"]
    assert coll["history_and_eval_restricted_to_primary_rows"] is True
    assert coll["split_leakage_or_inflation_detected"] is False
    assert coll["oos_predictions_include_non_primary_rows"] == 0
    assert "id_betfair" not in coll["match_key_definition"] or "not id_betfair" in coll["match_key_definition"]
    if id_frame is not None:
        assert coll["id_betfair"]["id_betfair_used_as_match_key"] is False
        assert coll["id_betfair"]["id_betfair_used_to_join_event_id_or_fixture_id"] is False
        # In-ZIP colliding groups should match the published 335 figure.
        assert coll["id_betfair"]["n_inzip_colliding_id_betfair_groups"] == 335

    pert = report["future_perturbation"]
    assert pert["bit_identical"] is True, pert
    assert pert["n_differences"] == 0
    assert pert["n_mutated_matches_kickoff_ge_t"] >= 1
    assert report["precertification_pass"] is True


def test_id_namespaces_remain_unjoinable_in_real_data_suite():
    require_dataset("matches_prepared", mode=_force_full(), outputs_dir=_outputs())
    with pytest.raises(IdentityError):
        forbid_cross_namespace_join("csv.id_betfair", "parquet.event_id")
    with pytest.raises(IdentityError):
        forbid_cross_namespace_join("csv.id_betfair", "api.fixture_id")
