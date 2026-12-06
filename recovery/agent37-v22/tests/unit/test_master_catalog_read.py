import hashlib
import json
import sqlite3

import pytest

from agent37_v2.master_catalog_read import restore_historical
from agent37_v2.state import Stop

DAY="2025-09-28.parquet"
PRODUCT="example.parquet"
DATA=b"certain bytes"


class Reader:
    def __init__(self, value=DATA):
        self.value=value
        self.reads=[]
    def download(self, ident, target, maximum):
        self.reads.append((ident,maximum))
        target.write_bytes(self.value)


def inputs(tmp_path, *, duplicate=False, pass_status="MASTER_PASS"):
    p = tmp_path/"legacy.sqlite3"
    with sqlite3.connect(p) as db:
        db.execute("CREATE TABLE master_files(source_file,status,information_loss,unresolved_discrepancies)")
        db.execute("CREATE TABLE artifact_commits(source_file,category,name,drive_id,sha256,bytes)")
        db.execute("INSERT INTO master_files VALUES(?,?,0,0)",(DAY,pass_status))
        row=(DAY,"LOSSLESS_NORMALIZED",PRODUCT,"id-old-123",hashlib.sha256(DATA).hexdigest(),len(DATA))
        db.execute("INSERT INTO artifact_commits VALUES(?,?,?,?,?,?)",row)
        if duplicate:
            db.execute("INSERT INTO artifact_commits VALUES(?,?,?,?,?,?)",row)
    checkpoint=json.dumps({"state_sqlite_sha256":hashlib.sha256(p.read_bytes()).hexdigest()}).encode()
    return dict(sqlite_snapshot=p,checkpoint_bytes=checkpoint,
                checkpoint_sha=hashlib.sha256(checkpoint).hexdigest(),day=DAY,
                category="LOSSLESS_NORMALIZED",product=PRODUCT,workdir=tmp_path/"fresh")


def test_historical_only_uses_exact_direct_artifact(tmp_path):
    r=Reader()
    kw=inputs(tmp_path)
    original=kw["sqlite_snapshot"].read_bytes()
    assert restore_historical(r,**kw).read_bytes()==DATA
    assert r.reads==[("id-old-123",len(DATA))]
    assert kw["sqlite_snapshot"].read_bytes()==original


@pytest.mark.parametrize("duplicate,pass_status",[(True,"MASTER_PASS"),(False,"PARTIAL")])
def test_rejects_duplicate_or_uncertified_record(tmp_path,duplicate,pass_status):
    r=Reader()
    with pytest.raises(Stop,match="CATALOG_DIRECT_NOT_UNIQUE"):
        restore_historical(r,**inputs(tmp_path,duplicate=duplicate,pass_status=pass_status))
    assert not r.reads


def test_rejects_wrong_payload(tmp_path):
    with pytest.raises(Stop,match="CATALOG_DIRECT_HASH_MISMATCH"):
        restore_historical(Reader(b"bad"),**inputs(tmp_path))
