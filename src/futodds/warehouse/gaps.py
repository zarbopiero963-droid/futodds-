"""Gap registry logic for the certified CSV archive.

Historical result recovery and original 545-column PRE-MATCH feature recovery
are distinct problems. This module does not call the Futodds API.
"""
from __future__ import annotations

from datetime import date, timedelta
import hashlib
from typing import Iterable, Sequence

ARCHIVE_START = date(2024, 11, 11)
ARCHIVE_END = date(2026, 11, 30)
PRE_ARCHIVE = (date(2024, 11, 1), date(2024, 11, 10))
MID_ARCHIVE_GAP = (date(2026, 10, 11), date(2026, 10, 18))
PARQUET_LAG = (date(2026, 11, 27), date(2026, 11, 30))


def daterange(start: date, end: date) -> list[str]:
    out: list[str] = []
    cur = start
    while cur <= end:
        out.append(cur.isoformat())
        cur += timedelta(days=1)
    return out


def catalog_gaps(source_file_dates: Iterable[str]) -> dict:
    """Build the gap registry from observed daily CSV member dates.

    No API calls are made. Recovery actions are recorded as candidates only.
    """
    observed = set()
    for raw in source_file_dates:
        if not isinstance(raw, str) or date.fromisoformat(raw).isoformat() != raw:
            raise ValueError("Source archive dates must use YYYY-MM-DD.")
        observed.add(raw)
    file_dates = sorted(observed)
    inventory_sha256 = hashlib.sha256("\n".join(file_dates).encode("ascii")).hexdigest()
    expected = daterange(ARCHIVE_START, ARCHIVE_END)
    missing_in_span = [d for d in expected if d not in observed]
    span_observed = [d for d in file_dates if ARCHIVE_START.isoformat() <= d <= ARCHIVE_END.isoformat()]
    outside_span = [d for d in file_dates if d < ARCHIVE_START.isoformat() or d > ARCHIVE_END.isoformat()]

    pre = daterange(*PRE_ARCHIVE)
    oct_historical_gap = daterange(*MID_ARCHIVE_GAP)
    oct_gap = [d for d in oct_historical_gap if d not in observed]
    oct_present = [d for d in oct_historical_gap if d in observed]
    parquet_after = daterange(*PARQUET_LAG)
    csv_in_parquet_lag = [d for d in parquet_after if d in observed]
    other = [d for d in missing_in_span if d not in oct_gap]

    gaps = [
        {
            "gap_id": "CSV_PRE_ARCHIVE_BOUNDARY_2024-11-01_10",
            "dates": pre,
            "n_days": len(pre),
            "kind": "PRE_ARCHIVE_START_BOUNDARY",
            "in_observed_csv_span": False,
            "csv_original_545col_prematch_features": "NOT_IN_PURCHASED_ARCHIVE",
            "historical_results_recovery": "CANDIDATE_VIA_API_NOT_EXECUTED",
            "api_calls_made": 0,
        },
        {
            "gap_id": "CSV_MID_ARCHIVE_2026-10-11_18",
            "dates": oct_gap,
            "n_days": len(oct_gap),
            "kind": "MID_ARCHIVE_GAP",
            "historical_gap_dates": oct_historical_gap,
            "source_dates_now_observed": oct_present,
            "in_observed_csv_span": True,
            "csv_original_545col_prematch_features": (
                "MISSING_FROM_OCTOBER_2026_ZIP" if not oct_present
                else "SOURCE_DATES_OBSERVED_CONTENT_NOT_ATTESTED"
            ),
            "historical_results_recovery": (
                "CANDIDATE_VIA_API_NOT_EXECUTED" if oct_gap
                else "SOURCE_DATES_OBSERVED_RESULTS_NOT_ATTESTED"
            ),
            "api_calls_made": 0,
        },
        {
            "gap_id": "PARQUET_AFTER_2026-11-26",
            "dates": parquet_after,
            "n_days": len(parquet_after),
            "kind": "PARQUET_COVERAGE_LAG_VS_CSV",
            "in_observed_csv_span": True,
            "csv_source_dates_observed": csv_in_parquet_lag,
            "csv_original_545col_prematch_features": (
                "PRESENT_IN_CSV_MASTER" if csv_in_parquet_lag == parquet_after
                else "CSV_COVERAGE_INCOMPLETE"
            ),
            "historical_results_recovery": (
                "NOT_APPLICABLE_CSV_ALREADY_PRESENT" if csv_in_parquet_lag == parquet_after
                else "SOURCE_INVENTORY_INCOMPLETE_NOT_EXECUTED"
            ),
            "api_calls_made": 0,
        },
    ]
    if other:
        gaps.append(
            {
                "gap_id": "CSV_OTHER_MISSING_DAYS_IN_SPAN",
                "dates": other,
                "n_days": len(other),
                "kind": "UNEXPECTED_MISSING_DAYS",
                "in_observed_csv_span": True,
                "api_calls_made": 0,
            }
        )
    else:
        gaps.append(
            {
                "gap_id": "CSV_NO_OTHER_MISSING_DAYS_IN_SPAN",
                "dates": [],
                "n_days": 0,
                "kind": "NEGATIVE_RESULT",
                "in_observed_csv_span": True,
                "api_calls_made": 0,
            }
        )
    return {
        "api_calls_made": 0,
        "n_source_file_dates": len(file_dates),
        "n_source_file_dates_in_observed_span": len(span_observed),
        "source_file_dates_outside_observed_span": outside_span,
        "source_date_inventory_sha256": inventory_sha256,
        "expected_days_in_observed_span": len(expected),
        "missing_source_file_dates_in_observed_span": missing_in_span,
        "result_recovery_is_not_feature_recovery": True,
        "gaps": gaps,
    }


def mid_archive_gap_dates() -> list[str]:
    return daterange(*MID_ARCHIVE_GAP)
