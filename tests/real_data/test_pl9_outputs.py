"""REAL_DATA: verify the built PL-9 outputs (skip if absent; fail-closed when STRICT)."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq
import pytest

from futodds.warehouse.counts import (
    require_pl9_output,
    ANOMALY_CONFIDENCE,
    ANOMALY_RECORDS,
    COUNTRY_COMPETITION_LEAGUES,
    DICTIONARY_FLAT_ROWS,
    FEATURE_STORE_PARTITIONS,
    MAX_PARTITION_BYTES,
    RAW_CSV_ROWS,
    ROWS_DELETED,
    TOKEN_ENDPOINT_AI_PREGAME_STATUS,
    UNIQUE_MATCH_ENTITIES,
    VERIFIED_LINKS_RECORDED,
)
from futodds.warehouse.identifiers import assert_dictionary_links_respect_namespaces, known_illegal_links


pytestmark = pytest.mark.real_data


def _out() -> Path:
    return require_pl9_output()


def test_real_row_and_entity_counts():
    out = _out()
    rows = pq.read_table(out / "dw" / "MATCH_REGISTRY" / "match_registry_rows.parquet")
    ents = pq.read_table(out / "dw" / "MATCH_REGISTRY" / "match_entities.parquet")
    leagues = pq.read_table(out / "dw" / "LEAGUE_REGISTRY" / "league_registry.parquet")
    assert rows.num_rows == RAW_CSV_ROWS == 272_119
    assert ents.num_rows == UNIQUE_MATCH_ENTITIES == 271_641
    assert leagues.num_rows == COUNTRY_COMPETITION_LEAGUES == 1_903


def test_real_feature_store_partitions():
    out = _out()
    parts = sorted((out / "dw" / "FEATURE_STORE").glob("feature_store_*.parquet"))
    assert len(parts) == FEATURE_STORE_PARTITIONS == 25
    for p in parts:
        assert p.stat().st_size <= MAX_PARTITION_BYTES
        assert p.stat().st_size > 0
    biggest = max(p.stat().st_size for p in parts)
    # This build's largest monthly partition is 2026-04 at 7,605,658 bytes.
    assert biggest == 7_605_658
    assert biggest <= MAX_PARTITION_BYTES


def test_real_anomalies_zero_deletes():
    out = _out()
    tbl = pq.read_table(out / "anomalies" / "csv_anomaly_reconciliation.parquet")
    assert tbl.num_rows == ANOMALY_RECORDS == 1_079
    conf_col = "confidence" if "confidence" in tbl.column_names else "confidence_level"
    confs = Counter(tbl.column(conf_col).to_pylist())
    assert confs["CERTAIN"] == ANOMALY_CONFIDENCE["CERTAIN"]
    assert confs["PROBABLE"] == ANOMALY_CONFIDENCE["PROBABLE"]
    assert confs["UNRESOLVED"] == ANOMALY_CONFIDENCE["UNRESOLVED"]
    if "rows_dropped" in tbl.column_names:
        assert all(v in (0, None) for v in tbl.column("rows_dropped").to_pylist())
    if "original_rows_retained" in tbl.column_names:
        assert all(bool(v) for v in tbl.column("original_rows_retained").to_pylist())
    assert ROWS_DELETED == 0


def test_real_dictionary_counts_namespaces_and_partial_parquet_coverage():
    out = _out()
    doc = json.loads((out / "dictionary" / "universal_field_dictionary.json").read_text())
    assert doc["counts"]["flat_dictionary_rows"] == DICTIONARY_FLAT_ROWS == 4_765
    assert doc["counts"]["verified_links_recorded"] == VERIFIED_LINKS_RECORDED == 20
    assert doc["parquet_coverage"]["status"] == "PARTIAL"
    assert doc["parquet_coverage"]["files_observed"] == 1
    assert doc["parquet_coverage"]["codex_master_daily_files"] == 437
    assert doc["parquet_coverage"]["codex_master_untouched"] is True
    assert doc["token_endpoints"]["/matches-ai-pregame"]["status"] == TOKEN_ENDPOINT_AI_PREGAME_STATUS
    assert doc["token_endpoints"]["/matches-ai-pregame"]["api_calls_made"] == 0
    # The historical bug must not be present.
    for link in doc["verified_links"]:
        pair = (link.get("csv_field"), link.get("parquet_field"))
        assert pair != ("id_betfair", "event_id")
    assert_dictionary_links_respect_namespaces(doc["verified_links"])
    illegal = set(known_illegal_links())
    for link in doc["verified_links"]:
        if link.get("class") != "VERIFIED_EXACT":
            continue
        csv_f = f"csv.{link['csv_field']}" if link.get("csv_field") else None
        pq_f = f"parquet.{str(link.get('parquet_field') or '').split('/')[0].strip()}" if link.get("parquet_field") else None
        if csv_f and pq_f:
            assert (csv_f, pq_f) not in illegal
    # Positive links required by PL9-IDNS-001
    texts = json.dumps(doc["verified_links"])
    assert "internal_futodds_match_id" in texts
    assert "betfair_event_id" in texts
    assert "9568409" in texts
    assert "34759166" in texts
    assert "data.fixture_id" in texts


def test_real_manifest_sha256_matches_local_files():
    out = _out()
    man = json.loads((out / "manifests" / "pl9_manifest.json").read_text())
    assert man["files"], "manifest must list SHA-256 checksums, not just sizes"
    checked = 0
    for rec in man["files"]:
        path = out / rec["relpath"]
        assert path.is_file(), rec["relpath"]
        assert path.stat().st_size == rec["bytes"]
        h = hashlib.sha256(path.read_bytes()).hexdigest()
        assert h == rec["sha256"], rec["relpath"]
        checked += 1
    assert checked >= 50
    sidecar = out / "manifests" / "pl9_manifest.sha256"
    if sidecar.is_file():
        expected = sidecar.read_text().split()[0]
        actual = hashlib.sha256((out / "manifests" / "pl9_manifest.json").read_bytes()).hexdigest()
        assert actual == expected
