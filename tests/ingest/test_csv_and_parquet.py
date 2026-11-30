import io
import zipfile
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from futodds.ingest.csv_audit import audit_csv_bytes, audit_zip, sha256_bytes
from futodds.ingest.parquet_schema import count_rows_streaming, inspect_parquet, iter_record_batches
from futodds.ingest.provenance import forbidden_master_writers, reusable_scripts


def test_csv_audit_counts_nulls_and_hash():
    raw = "id,team,goals\n1,Alpha,2\n2,,NA\n3,Gamma,\n".encode("utf-8")
    audit = audit_csv_bytes(raw, name="sample.csv")
    assert audit.n_rows == 3
    assert audit.columns == ["id", "team", "goals"]
    assert audit.sha256 == sha256_bytes(raw)
    assert audit.null_counts["team"] == 1
    assert audit.null_counts["goals"] == 2  # NA + empty
    assert audit.encoding in {"utf-8", "utf-8-sig"}


def test_csv_audit_latin1_and_ragged_rows():
    raw = "a;b\n1;2;extra\n3\n".encode("latin-1")
    audit = audit_csv_bytes(raw, name="ragged.csv")
    assert audit.delimiter == ";"
    assert "extra_col_1" in audit.columns
    assert audit.n_rows == 2
    assert any("ragged" in n for n in audit.notes)


def test_zip_audit_crc_and_members(tmp_path: Path):
    archive = tmp_path / "2025-01.zip"
    payload = "match,home,away\n1,A,B\n2,C,D\n".encode("utf-8")
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("jan.csv", payload)
        zf.writestr("readme.txt", "note")
        zf.writestr("notes.md", "not a csv")
    result = audit_zip(archive)
    assert result.n_members == 3
    assert result.n_csv_members == 2  # csv + txt suffix default
    assert result.sha256
    names = {m.name for m in result.members}
    assert names == {"jan.csv", "readme.txt", "notes.md"}
    jan = next(m for m in result.members if m.name == "jan.csv")
    assert jan.n_rows == 2
    assert jan.n_columns == 3


def test_parquet_schema_streaming(tmp_path: Path):
    table = pa.table({"event_id": [1, 2, 3, 4], "goals": [0, 1, 2, 1]})
    path = tmp_path / "day.parquet"
    pq.write_table(table, path)
    lineage = inspect_parquet(path, compute_file_hash=True)
    assert lineage.num_rows == 4
    assert lineage.column_names == ["event_id", "goals"]
    assert lineage.file_sha256
    assert lineage.serialized_schema_sha256
    assert count_rows_streaming(path, batch_size=2) == 4
    batches = list(iter_record_batches(path, batch_size=2))
    assert sum(b.num_rows for b in batches) == 4
    assert "does not write MASTER" in lineage.provenance_note.lower() or "MASTER" in lineage.provenance_note


def test_provenance_separates_master_writers():
    assert reusable_scripts()
    forbidden = forbidden_master_writers()
    names = {s["name"] for s in forbidden}
    assert "dw_ingest_autonomous.py" in names
    assert "close_master_commit.py" in names
    assert "finalize_2025-09-26.py" in names
