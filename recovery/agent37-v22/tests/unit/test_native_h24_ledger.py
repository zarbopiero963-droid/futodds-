from datetime import date,timedelta
from hashlib import sha256
import json

import pytest

from agent37_v2 import native_h24_ledger as lane
from agent37_v2.state import Stop
from agent37_v2.worker import source_entry


@pytest.fixture
def config(tmp_path):
    files=[{"name":f"{date(2025,9,16)+timedelta(days=n)}.parquet","size":n+2,
            "expected_sha256":sha256(str(n).encode()).hexdigest(),"file_id":f"file-{n}"}
           for n in range(437)]
    inv=tmp_path/"inventory.json"
    inv.write_text(json.dumps({"files":files}))
    return {"path":tmp_path/"h24.sqlite","inventory_path":inv,
            "inventory_sha":sha256(inv.read_bytes()).hexdigest(),
            "certified_prefix":[source_entry(x) for x in files[:13]],"destination":"staging",
            "first_previous":{"kind":"DW2_DIRECTORY","official_snapshot_manifest":{"sha256":"3"*64}}}


def proof(p, source, previous, dest="staging"):
    p.write_text(json.dumps({"source":source,"previous":previous,"destination":dest}))
    return {"source":source,"status":"VERIFIED","manifest":{"size":p.stat().st_size,
              "sha256":sha256(p.read_bytes()).hexdigest(),"drive_id":"pr-manifest"},
            "integrity":{k:True for k in lane._GATES}}


def test_resume_idempotent_and_preserves_original_baseline(config,tmp_path,monkeypatch):
    # This tests the admission transaction, not the existing archive/science verifier.
    monkeypatch.setattr(lane,"verify_manifest",lambda manifest: None)
    a=lane.NativeH24Ledger(**config)
    source,previous=a.next_job()
    assert source["name"]=="2025-09-29.parquet"
    p=tmp_path/"readback.json"
    item=proof(p,source,previous)
    assert a.stage_verified(item,p)=="STAGED_NOT_PROMOTED"
    a.close()
    b=lane.NativeH24Ledger(**config)
    assert b.stage_verified(item,p)=="ALREADY_STAGED"
    assert b.next_job()[0]["name"]=="2025-09-30.parquet"
    assert b.next_job()[1]==item["manifest"]
    with pytest.raises(Stop,match="RECEIPT_CONFLICT"):
        b.stage_verified({**item,"certified_at":1},p)
    assert len(b.db.execute("SELECT * FROM staged").fetchall())==1
    b.close()


@pytest.mark.parametrize("kind",["wrong-day","wrong-previous","wrong-destination","bad-digest","missing-gate"])
def test_failed_admission_never_advances_queue(config,tmp_path,monkeypatch,kind):
    monkeypatch.setattr(lane,"verify_manifest",lambda manifest: None)
    a=lane.NativeH24Ledger(**config)
    source,prior=a.next_job()
    p=tmp_path/"readback.json"
    item=proof(p,a.sources[14] if kind=="wrong-day" else source,
               {} if kind=="wrong-previous" else prior,
               "other" if kind=="wrong-destination" else "staging")
    if kind=="bad-digest": p.write_text("{}")
    if kind=="missing-gate": item["integrity"]["MANIFEST_READBACK_PASS"]=False
    with pytest.raises(Stop):
        a.stage_verified(item,p)
    assert a.next_job()==(source,prior)
    assert a.db.execute("SELECT COUNT(*) FROM staged").fetchone()==(0,)
    a.close()


def test_reopening_with_different_destination_or_prefix_fails(config):
    a=lane.NativeH24Ledger(**config)
    a.close()
    with pytest.raises(Stop,match="QUEUE_REBIND_REFUSED"):
        lane.NativeH24Ledger(**{**config,"destination":"new"})
    with pytest.raises(Stop,match="BASELINE_PREFIX_MISMATCH"):
        lane.NativeH24Ledger(**{**config,"certified_prefix":config["certified_prefix"][:-1]})


def test_reused_remote_manifest_id_does_not_advance(config,tmp_path,monkeypatch):
    monkeypatch.setattr(lane,"verify_manifest",lambda manifest: None)
    a=lane.NativeH24Ledger(**config)
    p=tmp_path/"readback.json"
    assert a.stage_verified(proof(p,*a.next_job()),p)=="STAGED_NOT_PROMOTED"
    current=a.next_job()
    with pytest.raises(Stop,match="MANIFEST_ALREADY_STAGED"):
        a.stage_verified(proof(p,*current),p)
    assert a.next_job()==current
    a.close()


def test_killed_writer_leaves_queue_at_last_committed_boundary(config):
    import signal
    import subprocess
    import sys

    if not hasattr(signal,"SIGKILL"):
        pytest.skip("actual SIGKILL tested on POSIX")
    a=lane.NativeH24Ledger(**config)
    before=a.next_job()
    script=(
        "import os,signal,sqlite3,sys; c=sqlite3.connect(sys.argv[1]); "
        "c.execute('BEGIN IMMEDIATE'); "
        "c.execute('INSERT INTO staged VALUES (13, ?, ?, ?)', ('{}','fake','fake')); "
        "os.kill(os.getpid(),signal.SIGKILL)"
    )
    child=subprocess.run([sys.executable,"-c",script,str(config["path"])],timeout=10)
    assert child.returncode==-signal.SIGKILL
    a.close()
    b=lane.NativeH24Ledger(**config)
    assert b.next_job()==before
    assert b.db.execute("PRAGMA quick_check").fetchone()==("ok",)
    b.close()
