"""FAST: gap registry logic (results recovery is not feature recovery; 0 API)."""
from __future__ import annotations

from datetime import date, timedelta

from futodds.warehouse.gaps import ARCHIVE_END, ARCHIVE_START, catalog_gaps, mid_archive_gap_dates


def test_mid_archive_gap_is_eight_days_in_october_2026():
    days = mid_archive_gap_dates()
    assert days[0] == "2026-10-11"
    assert days[-1] == "2026-10-18"
    assert len(days) == 8


def test_catalog_gaps_on_a_complete_span_except_known_hole():
    expected = []
    cur = ARCHIVE_START
    while cur <= ARCHIVE_END:
        if not (date(2026, 10, 11) <= cur <= date(2026, 10, 18)):
            expected.append(cur.isoformat())
        cur += timedelta(days=1)
    doc = catalog_gaps(expected)
    assert doc["api_calls_made"] == 0
    assert doc["result_recovery_is_not_feature_recovery"] is True
    missing = doc["missing_source_file_dates_in_observed_span"]
    assert missing == mid_archive_gap_dates()
    kinds = {g["kind"]: g for g in doc["gaps"]}
    assert kinds["MID_ARCHIVE_GAP"]["n_days"] == 8
    assert kinds["PRE_ARCHIVE_START_BOUNDARY"]["n_days"] == 10
    assert kinds["PARQUET_COVERAGE_LAG_VS_CSV"]["dates"][-1] == "2026-11-30"
    assert kinds["NEGATIVE_RESULT"]["n_days"] == 0
    assert all(g["api_calls_made"] == 0 for g in doc["gaps"])


def test_pre_archive_boundary_is_not_inside_observed_csv_span():
    doc = catalog_gaps(["2024-11-11", "2024-11-12"])
    pre = next(g for g in doc["gaps"] if g["kind"] == "PRE_ARCHIVE_START_BOUNDARY")
    assert pre["in_observed_csv_span"] is False
    assert pre["csv_original_545col_prematch_features"] == "NOT_IN_PURCHASED_ARCHIVE"
    assert pre["historical_results_recovery"] == "CANDIDATE_VIA_API_NOT_EXECUTED"
