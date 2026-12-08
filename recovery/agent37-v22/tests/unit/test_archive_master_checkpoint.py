from __future__ import annotations

import base64
from datetime import date, timedelta
import json

import pytest

from agent37_v2.archive_master_checkpoint import SCHEMA, digest, inspect_checkpoint
from agent37_v2.state import Stop
from agent37_v2.worker import source_entry


def raw(x):
    return json.dumps(x, separators=(",", ":"), sort_keys=True).encode()


@pytest.fixture
def case():
    first = date(2025,9,16)
    rows = [{"name":str(first+timedelta(days=i))+".parquet", "size":100+i,
             "expected_sha256":f"{i:064x}","file_id":f"original-{i}"} for i in range(437)]
    inv = raw({"files":rows})
    base = raw({"checkpoint_version":"MASTER_UNIFIED_V2","master_pass_files":13,"total_files":437,
                "last_master_pass":rows[12]["name"],"next_file":rows[13]["name"],
                "state_sqlite_sha256":"a"*64,"last_manifest_drive_id":"historical-anchor",
                "keep_this_field":"original history"})
    prior = {"kind":"DW2_DIRECTORY","official_snapshot_manifest":{
        "path":"/private/pinned-predecessor.json","sha256":"b"*64,"size":921}}
    r1 = {"drive_id":"new-manifest-1","size":100,"sha256":"d"*64}
    flags = {n:True for n in ("DRIVE_RESTORE_PASS","ZIP_MEMBERS_SHA256_PASS",
                              "ORIGINAL_SHA256_PASS","MANIFEST_READBACK_PASS")}
    entries = [
        {"source":source_entry(rows[13]),"manifest":r1,"previous":prior,"status":"MASTER_PASS","integrity":dict(flags)},
        {"source":source_entry(rows[14]),"manifest":{"drive_id":"new-manifest-2","size":100,"sha256":"e"*64},
         "previous":dict(r1),"status":"MASTER_PASS","integrity":dict(flags)}]
    checkpoint={"checkpoint_version":SCHEMA,"baseline":base64.b64encode(base).decode(),
                "baseline_sha256":digest(base),"inventory_sha256":digest(inv),"destination":"production-artifacts",
                "writer":"one","epoch":1,"commits":entries,
                "predecessor_sha256":digest(raw(prior))}
    args={"baseline_sha":digest(base),"predecessor_sha":digest(raw(prior)),"destination":"production-artifacts","inventory_raw":inv,"inventory_sha":digest(inv)}
    return base, rows, checkpoint, args


def test_two_formats_keep_immutable_history(case):
    base, rows, checkpoint, args = case
    for count in (2,1,0):
        checkpoint["commits"]=checkpoint["commits"][:count]
        encoded=raw(checkpoint)
        view=inspect_checkpoint(encoded,checkpoint_sha=digest(encoded),**args)
        assert view["historic_checkpoint"]==base
        assert view["master_pass"]==13+count and view["next_file"]==rows[13+count]["name"]


@pytest.mark.parametrize("kind,code",[
    ("qa_schema","ARCHIVE_CATALOG_CHECKPOINT_SCHEMA"),
    ("qa_entry","ARCHIVE_CATALOG_COMMIT"),
    ("day_skip","ARCHIVE_CATALOG_COMMIT"),
    ("failed_gate","ARCHIVE_CATALOG_COMMIT"),
    ("archive_alias","ARCHIVE_CATALOG_MANIFEST"),
    ("broken_chain","ARCHIVE_CATALOG_CHAIN"),
    ("wrong_first_predecessor","ARCHIVE_CATALOG_FIRST_PREDECESSOR"),
    ("stale_pin","ARCHIVE_CATALOG_CHECKPOINT_PIN"),
])
def test_bad_chain_cannot_raise_count(case,kind,code):
    _, rows, doc, args=case
    first,second=doc["commits"]
    if kind=="qa_schema":
        doc["checkpoint_version"]="FUTODDS_MASTER_TX_QA_V1"
    if kind=="qa_entry":
        first["status"]="CLONE_STAGED"
    if kind=="day_skip":
        first["source"]=source_entry(rows[14])
    if kind=="failed_gate":
        first["integrity"]["MANIFEST_READBACK_PASS"]=1
    if kind=="archive_alias":
        second["manifest"]["drive_id"]=first["manifest"]["drive_id"]
    if kind=="broken_chain":
        second["previous"]["sha256"]="f"*64
    if kind=="wrong_first_predecessor":
        first["previous"]["official_snapshot_manifest"]["path"]="/private/not-the-pinned-history"
    encoded=raw(doc)
    pin="0"*64 if kind=="stale_pin" else digest(encoded)
    with pytest.raises(Stop,match=code):
        inspect_checkpoint(encoded,checkpoint_sha=pin,**args)
