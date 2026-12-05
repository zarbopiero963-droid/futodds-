from dataclasses import asdict
from hashlib import sha256

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from agent37_v2.legacy_directory import Product, resolve_snapshot_recompression
from agent37_v2.snapshot_parity import verify
from agent37_v2.state import Stop, fingerprint, save


def test_recompressed_snapshot_requires_exact_full_rows(tmp_path):
    source, snapshot = tmp_path / "source", tmp_path / "snapshot"
    raw = pa.table({"value": [1, None, 3], "nested": [[5], [], [6, 8]]})
    pq.write_table(raw, source, row_group_size=1)
    normalized = raw.append_column("source_row_index", pa.array(range(3))).append_column(
        "source_file", pa.array(["input.parquet"] * 3))
    pq.write_table(normalized, snapshot, row_group_size=2, compression="gzip")
    s, t = (sha256(p.read_bytes()).hexdigest() for p in (source, snapshot))
    assert verify(source, snapshot, s, t, "input.parquet", 3) == (3, 4)
    bad = normalized.set_column(0, "value", pa.array([1, None, 99]))
    pq.write_table(bad, snapshot, compression="gzip")
    t = sha256(snapshot.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="SNAPSHOT_VALUES"):
        verify(source, snapshot, s, t, "input.parquet", 3)


def test_manifest_rebind_requires_same_id_and_digest(tmp_path):
    source = Product("2025-09-28.parquet", 10, "a" * 64, 3)
    name = "match_snapshots__" + source.name
    prior = Product(name, 20, "b" * 64, 3)
    resolved = {name: {**asdict(prior), "drive_id": "snap"}}
    p = tmp_path / "official.json"
    manifest = {"manifest_version": "FUTODDS_MASTER_UNIFIED_V2", "source_file": source.name,
                "source_drive_id": "raw", "source_rows": 3, "status": "MASTER_PASS",
                "information_loss": 0, "unresolved_discrepancies": 0,
                "gates": {gate: True for gate in ("PRESERVATION_PASS", "ROUNDTRIP_PASS", "REMOTE_SHA256_PASS")},
                "artifacts": [{"name": name, "drive_id": "snap", "category": "LOSSLESS_NORMALIZED",
                               "rows": 3, "bytes": 14, "sha256": "c" * 64, "remote_sha256_verified": True}]}
    save(p, manifest)
    ref = {"path": str(p), **fingerprint(p)}
    proof = resolve_snapshot_recompression(ref, resolved, source, "raw")
    assert proof["old"]["sha256"] == "b" * 64
    assert resolved[name]["sha256"] == "c" * 64
    manifest["artifacts"][0]["drive_id"] = "elsewhere"
    save(p, manifest)
    with pytest.raises(Stop, match="MANIFEST_HASH"):
        resolve_snapshot_recompression(ref, resolved, source, "raw")
    with pytest.raises(Stop, match="SUPERSESSION_MISMATCH"):
        resolve_snapshot_recompression({"path": str(p), **fingerprint(p)}, resolved, source, "raw")
