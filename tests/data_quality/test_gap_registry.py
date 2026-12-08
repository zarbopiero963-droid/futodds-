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


def test_gap_audit_tracks_returned_dates_without_certifying_content():
    doc = catalog_gaps(["2026-10-12", "2026-11-29"])
    oct_gap = next(g for g in doc["gaps"] if g["kind"] == "MID_ARCHIVE_GAP")
    assert oct_gap["n_days"] == 7
    assert oct_gap["source_dates_now_observed"] == ["2026-10-12"]
    assert oct_gap["csv_original_545col_prematch_features"] == "SOURCE_DATES_OBSERVED_CONTENT_NOT_ATTESTED"
    lag = next(g for g in doc["gaps"] if g["kind"] == "PARQUET_COVERAGE_LAG_VS_CSV")
    assert lag["csv_source_dates_observed"] == ["2026-11-29"]
    assert lag["csv_original_545col_prematch_features"] == "CSV_COVERAGE_INCOMPLETE"


def test_repeated_source_dates_do_not_change_manifest_fingerprint():
    one = catalog_gaps(["2026-10-12", "2026-11-29"])
    two = catalog_gaps(["2026-11-29", "2026-10-12", "2026-10-12"])
    assert one["source_date_inventory_sha256"] == two["source_date_inventory_sha256"]


def test_new_source_date_outside_historical_span_is_reported_separately():
    doc = catalog_gaps(["2026-11-29", "2026-12-01"])
    assert doc["n_source_file_dates"] == 2
    assert doc["n_source_file_dates_in_observed_span"] == 1
    assert doc["source_file_dates_outside_observed_span"] == ["2026-12-01"]
