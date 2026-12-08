import base64
from datetime import date, timedelta
import hashlib
import json
import sqlite3

import pytest

from agent37_v2.master_transition import inspect_transition
from agent37_v2.state import Stop


def digest(b):
    return hashlib.sha256(b).hexdigest()


def encode(d):
    return json.dumps(d, separators=(",", ":")).encode()


@pytest.fixture
def rehearsal(tmp_path):
    inv = [(date(2025, 9, 16)+timedelta(days=i)).isoformat()+".parquet" for i in range(437)]
    p = tmp_path / "historical.sqlite"
    with sqlite3.connect(p) as db:
        db.execute("CREATE TABLE master_files(source_file,chronological_order,status,information_loss,unresolved_discrepancies,manifest_drive_id)")
        db.execute("CREATE TABLE artifact_commits(source_file,drive_id,sha256)")
        db.executemany("INSERT INTO master_files VALUES(?,?, 'MASTER_PASS',0,0,?)",
                       [(n,i,f"manifest{i}") for i,n in enumerate(inv[:13])])
        db.executemany("INSERT INTO artifact_commits VALUES(?,?,?)",
                       [(n,f"artifact{i}","c"*64) for i,n in enumerate(inv[:13])])
    ck = {"checkpoint_version":"MASTER_UNIFIED_V2", "master_pass_files":13, "total_files":437,
          "last_master_pass":inv[12], "next_file":inv[13], "processing_state":"STOPPED_CONTROLLED",
          "in_progress_parquet":None, "new_parquet_started":False,
          "last_manifest_drive_id":"manifest12", "state_sqlite_sha256":digest(p.read_bytes())}
    return inv,p,ck


def run(fixture, mutate=lambda d:None):
    inv,p,ck=fixture
    raw=encode(ck)
    staged={"schema":"FUTODDS_MASTER_TX_QA_V1", "base":base64.b64encode(raw).decode(),
            "base_sha256":digest(raw), "inventory_sha256":digest(encode(inv)), "predecessor_sha256":"a"*64,
            "pending_commits":[{"source":inv[13],"status":"CLONE_STAGED","manifest_id":"fresh",
                                "manifest_sha256":"b"*64}]}
    mutate(staged)
    sb = encode(staged)
    return inspect_transition(raw, checkpoint_sha=digest(raw), sqlite_snapshot=p, inventory=inv,
                              staged_raw=sb, staged_sha=digest(sb), predecessor_sha="a"*64)


def test_transition_does_not_count_staging_as_master(rehearsal):
    inv,p,_=rehearsal
    before=p.read_bytes()
    result=run(rehearsal)
    assert (result["legacy_master_pass"],result["legacy_next_file"]) == (13,inv[13])
    assert (result["staged_only_count"],result["qa_next_file"]) == (1,inv[14])
    assert result["production_write_authorized_by_report"] is False
    assert p.read_bytes() == before


@pytest.mark.parametrize("change", [{"manifest_id":"artifact0"}, {"source":"2025-10-01.parquet"},
                                    {"status":"MASTER_PASS"}, {"manifest_sha256":"invalid"}])
def test_transition_declines_rebinding_gap_and_fake_promotion(rehearsal,change):
    with pytest.raises(Stop,match="TRANSITION_QA_CHAIN"):
        run(rehearsal, lambda staged: staged["pending_commits"][0].update(change))


def test_transition_declines_different_base(rehearsal):
    with pytest.raises(Stop,match="TRANSITION_QA_BASE"):
        run(rehearsal,lambda staged:staged.update(base="Zm9v"))


def test_transition_declines_active_legacy_writer(rehearsal):
    rehearsal[2]["new_parquet_started"]=True
    with pytest.raises(Stop,match="TRANSITION_LEGACY_STATE"):
        run(rehearsal)


def test_transition_declines_replaced_database(rehearsal):
    rehearsal[1].write_bytes(b"other")
    with pytest.raises(Stop,match="TRANSITION_SQLITE_PIN"):
        run(rehearsal)


def test_legacy_manifest_can_exist_without_direct_index_rows(rehearsal):
    inv,p,ck=rehearsal
    with sqlite3.connect(p) as db:
        db.execute("DELETE FROM artifact_commits WHERE source_file=?", (inv[0],))
    ck["state_sqlite_sha256"]=digest(p.read_bytes())
    result=run(rehearsal)
    assert result["legacy_master_pass"] == 13
    assert result["legacy_indexed_days"] == 12
    assert result["legacy_days_without_direct_index"] == [inv[0]]
    assert result["legacy_catalog_coverage"] == "INCOMPLETE_DIRECT_INDEX"
