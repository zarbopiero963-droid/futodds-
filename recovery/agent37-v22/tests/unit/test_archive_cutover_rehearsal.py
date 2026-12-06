from datetime import date, timedelta

import pytest

from agent37_v2.archive_cutover_rehearsal import rehearse_seed
from agent37_v2.archive_master_checkpoint import digest
from agent37_v2.drive_v2_cas import Snapshot
from agent37_v2.state import Stop, canonical


@pytest.fixture
def rehearsal():
    same = {"processing_state": "STOPPED_CONTROLLED", "transfer_authorized": False,
            "new_parquet_started": False, "in_progress_parquet": None,
            "next_file": "2025-09-29.parquet", "handover_report_drive_id": "handover",
            "transfer_gate": "pending"}
    cp = canonical({**same, "status": "PAUSED_HANDOVER_PENDING_PR16",
                    "checkpoint_version": "MASTER_UNIFIED_V2", "master_pass_files": 13,
                    "total_files": 437, "last_master_pass": "2025-09-28.parquet",
                    "state_sqlite_sha256": "a"*64, "last_manifest_drive_id": "last-manifest"})
    lk = canonical({**same, "status": "RELEASED_HANDOVER", "master_pass_files_after": 13,
                    "committed_checkpoint_sha256": digest(cp)})
    first = date(2025, 9, 16)
    rows = [{"name": str(first + timedelta(days=i)) + ".parquet", "size": 20 + i,
             "expected_sha256": f"{i:064x}", "file_id": f"original-{i}"} for i in range(437)]
    inv = canonical({"files": rows})
    manifest = {"manifest_version": "FUTODDS_MASTER_UNIFIED_V2", "source_file": rows[12]["name"],
                "source_drive_id": rows[12]["file_id"], "status": "MASTER_PASS",
                "information_loss": 0, "unresolved_discrepancies": 0,
                "gates": dict.fromkeys(("PRESERVATION_PASS", "ROUNDTRIP_PASS", "REMOTE_SHA256_PASS"), True)}
    a = {"checkpoint_reader": lambda: Snapshot("old-cp", '"cp"', cp),
         "lock_reader": lambda: Snapshot("old-lock", '"lk"', lk), "checkpoint_sha": digest(cp),
         "lock_sha": digest(lk), "inventory_raw": inv, "inventory_sha": digest(inv),
         "destination": "archive-output", "catalog_id": "new-catalog", "epoch": 1, "writer": "new-runner"}
    return a, manifest


def run(a, manifest, *, ident="last-manifest", expected_manifest=None):
    raw = canonical(manifest)
    prior = {"kind": "DW2_DIRECTORY", "folder": "previous-day", "official_snapshot_manifest":
             {"path": "/pinned/previous.json", "size": len(raw), "sha256": expected_manifest or digest(raw)}}
    for key in ("reconciliation", "partition_manifest", "checksums"):
        prior[key] = {"drive_id": key, "sha256": "b"*64, "size": 100}
    return rehearse_seed(**a, predecessor=prior, predecessor_sha=digest(canonical(prior)),
                         predecessor_snapshot=Snapshot(ident, '"manifest"', raw))


def test_seed_preserves_position_without_grant(rehearsal):
    a, m = rehearsal
    out = run(a, m)
    assert out == run(a, m)
    assert out["master_pass"] == 13 and out["next_file"] == "2025-09-29.parquet"
    assert out["status"] == "UNPUBLISHED_REHEARSAL"
    assert out["legacy_writer_excluded"] is out["production_write_authorized_by_report"] is False
    assert run({**a, "writer": "other"}, m)["seed_sha256"] != out["seed_sha256"]


@pytest.mark.parametrize("role,ident", [("destination","old-cp"), ("catalog_id","old-lock"),
                                         ("catalog_id","original-13"), ("destination","new-catalog"),
                                         ("destination","checksums")])
def test_seed_distinct_from_legacy_and_source(rehearsal, role, ident):
    a, m = rehearsal
    with pytest.raises(Stop, match="SEED_OBJECT_ALIAS"):
        run({**a, role: ident}, m)


@pytest.mark.parametrize("kwargs", [{"ident": "other"}, {"expected_manifest": "0"*64}])
def test_seed_binds_manifest_object_and_bytes(rehearsal, kwargs):
    a, m = rehearsal
    with pytest.raises(Stop, match="SEED_PREDECESSOR_PIN"):
        run(a, m, **kwargs)


@pytest.mark.parametrize("delta", [{"source_drive_id": "original-11"}, {"status": "CLONE_STAGED"},
                                    {"information_loss": False}, {"gates": {"PRESERVATION_PASS": True}}])
def test_seed_rejects_uncertified_predecessor(rehearsal, delta):
    a, m = rehearsal
    with pytest.raises(Stop, match="SEED_PREDECESSOR_CERTIFICATION"):
        run(a, {**m, **delta})


def test_seed_rejects_unstable_handoff(rehearsal):
    a, m = rehearsal
    old = a["lock_reader"]()
    a["lock_reader"] = iter([old, Snapshot(old.record_id, '"new"', old.body)]).__next__
    with pytest.raises(Stop, match="HANDOFF_CHANGED_DURING_OBSERVATION"):
        run(a, m)
