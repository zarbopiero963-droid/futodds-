"""Verified PL-9 headline counts (CSV MASTER derived layer, 2026-11-30).

These are census figures from the built artefacts, not scientific validation.
Dictionary link count is 20 after correction PL9-IDNS-001 (was 19 when an
erroneous id_betfair <-> event_id VERIFIED_EXACT link was still present).
"""
from __future__ import annotations

import os
from pathlib import Path

RAW_CSV_ROWS = 272_119
UNIQUE_MATCH_ENTITIES = 271_641
TEAM_STRINGS = 21_492
CERTAIN_TEAM_ALIAS_GROUPS = 70
PLACEHOLDER_TEAM_STRINGS = 5
TBC_TEAM_STRINGS = 1
COMPETITION_NAMES = 1_591
COUNTRY_COMPETITION_LEAGUES = 1_903
COUNTRIES = 185
SEASON_LABELS = 14
FEATURE_STORE_PARTITIONS = 25
MAX_PARTITION_BYTES = 64 * 1024 * 1024
ANOMALY_RECORDS = 1_079
ROWS_DELETED = 0
DICTIONARY_FLAT_ROWS = 4_765
VERIFIED_LINKS_RECORDED = 20
CSV_ORIGINAL_COLUMNS = 545
CSV_LINEAGE_COLUMNS = 3
PARQUET_TOP_LEVEL_COLUMNS = 35
PARQUET_NESTED_PATHS = 384
PARQUET_COVERAGE_STATUS = "PARTIAL"
PARQUET_FILES_OBSERVED = 1
PARQUET_CODEX_MASTER_DAILY_FILES = 437
API_FREE_OBSERVED_PATHS = 3_698
TOKEN_DOCUMENTED_FIELD_ROWS = 100
TOKEN_ENDPOINT_AI_PREGAME_STATUS = "PENDING_OWNER_JSON_SAMPLE"
DTHA_KEYS_FULL_TIMESTAMP = 705
DTHA_KEYS_AUDIT_CALENDAR = 706
ID_BETFAIR_KEYS_IN_MONTH = 335
ANOMALY_CONFIDENCE = {"CERTAIN": 722, "PROBABLE": 2, "UNRESOLVED": 355}
API_CALLS_PL9 = 0

DEFAULT_OUTPUT = Path("/workspace/futodds/dw_build/output")


def pl9_output_dir() -> Path | None:
    """Return the local PL-9 output directory if the real artefacts exist."""
    raw = os.environ.get("FUTODDS_PL9_OUTPUT", str(DEFAULT_OUTPUT))
    path = Path(raw)
    marker = path / "anomalies" / "csv_anomaly_reconciliation.parquet"
    dict_marker = path / "dictionary" / "universal_field_dictionary.parquet"
    if path.is_dir() and marker.is_file() and dict_marker.is_file():
        return path
    return None


def require_pl9_output():
    """Return the PL-9 output path, or fail/skip depending on certification mode.

    FAST suites should not call this. REAL_DATA / FULL certification
    (FUTODDS_STRICT_DATA=1, set by make test-real-data and make test-full)
    fails closed when the mandatory artefacts are missing.
    """
    import os
    import pytest

    path = pl9_output_dir()
    if path is not None:
        return path
    loc = os.environ.get("FUTODDS_PL9_OUTPUT", str(DEFAULT_OUTPUT))
    msg = (
        "Mandatory PL-9 real-data outputs are missing "
        f"(looked at {loc}; expected dictionary/universal_field_dictionary.parquet "
        "and anomalies/csv_anomaly_reconciliation.parquet). "
        "FAST tests do not require this dataset. "
        "make test-real-data / make test-full run with FUTODDS_STRICT_DATA=1 and must fail closed."
    )
    from futodds.benchmark.certification import is_strict_mode

    if is_strict_mode():
        pytest.fail(msg)
    pytest.skip(msg)
