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


def inputs(tmp_path, *, duplicate=False, pass_status="MASTER_PASS", no_direct=False):
    p = tmp_path/"legacy.sqlite3"
    with sqlite3.connect(p) as db:
        db.execute("CREATE TABLE master_files(source_file,status,information_loss,unresolved_discrepancies,manifest_drive_id)")
        db.execute("CREATE TABLE artifact_commits(source_file,category,name,drive_id,sha256,bytes)")
        db.execute("INSERT INTO master_files VALUES(?,?,0,0,?)",(DAY,pass_status,"historical-manifest"))
        row=(DAY,"LOSSLESS_NORMALIZED",PRODUCT,"id-old-123",hashlib.sha256(DATA).hexdigest(),len(DATA))
        if not no_direct:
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


def fallback_fixture(tmp_path, *, mutate=lambda m:None, no_direct=True):
    kw = inputs(tmp_path, no_direct=no_direct)
    payload = {"manifest_version":"FUTODDS_MASTER_UNIFIED_V2", "source_file":DAY,
               "status":"MASTER_PASS", "information_loss":0, "unresolved_discrepancies":0,
               "gates":{k:True for k in ("PRESERVATION_PASS","ROUNDTRIP_PASS","REMOTE_SHA256_PASS")},
               "artifacts":[{"category":kw["category"],"name":PRODUCT,"drive_id":"historic-product",
                             "sha256":hashlib.sha256(DATA).hexdigest(),"bytes":len(DATA),
                             "remote_sha256_verified":True}]}
    mutate(payload)
    raw = json.dumps(payload).encode()
    kw["manifest_reference"] = {"drive_id":"historical-manifest","size":len(raw),
                                "sha256":hashlib.sha256(raw).hexdigest()}

    class ManifestReader(Reader):
        def download(self, ident, target, maximum):
            self.reads.append((ident,maximum))
            target.write_bytes({"historical-manifest":raw,"historic-product":DATA}[ident])

    return kw, ManifestReader()


def test_index_gap_falls_back_to_pinned_certified_manifest_and_rehashes(tmp_path):
    kw,r = fallback_fixture(tmp_path)
    assert restore_historical(r,**kw).read_bytes() == DATA
    assert r.reads == [("historical-manifest",kw["manifest_reference"]["size"]),
                       ("historic-product",len(DATA))]


@pytest.mark.parametrize("alter", [
    lambda kw: kw["manifest_reference"].update(drive_id="wrong-id"),
    lambda kw: kw.update(day="2025-09-29.parquet"),
])
def test_manifest_id_and_day_must_be_certified_in_pinned_sqlite(tmp_path,alter):
    kw,r = fallback_fixture(tmp_path)
    alter(kw)
    with pytest.raises(Stop,match="CATALOG_HISTORICAL_MANIFEST_BINDING"):
        restore_historical(r,**kw)
    assert not r.reads


@pytest.mark.parametrize("mutate,error", [
    (lambda m:m.update(source_file="2025-09-29.parquet"),"STATE"),
    (lambda m:m["gates"].update(ROUNDTRIP_PASS=False),"STATE"),
    (lambda m:m["artifacts"].append(dict(m["artifacts"][0])),"PRODUCT"),
    (lambda m:m["artifacts"][0].update(remote_sha256_verified=False),"PRODUCT"),
])
def test_historical_manifest_cannot_promote_uncertified_or_ambiguous_product(tmp_path,mutate,error):
    kw,r = fallback_fixture(tmp_path,mutate=mutate)
    with pytest.raises(Stop,match=f"CATALOG_HISTORICAL_MANIFEST_{error}"):
        restore_historical(r,**kw)
    assert len(r.reads)==1


def test_manifest_fallback_does_not_override_a_direct_index(tmp_path):
    kw,r = fallback_fixture(tmp_path,no_direct=False)
    with pytest.raises(Stop,match="CATALOG_HISTORICAL_MANIFEST_BINDING"):
        restore_historical(r,**kw)
    assert not r.reads


def test_manifest_bytes_must_match_independent_pin_before_product_lookup(tmp_path):
    kw,r = fallback_fixture(tmp_path)
    kw["manifest_reference"]["sha256"] = "0"*64
    with pytest.raises(Stop,match="CATALOG_HISTORICAL_MANIFEST_HASH"):
        restore_historical(r,**kw)
    assert len(r.reads)==1


def old_format(m, version):
    from agent37_v2.master_catalog_read import _LEGACY_GATES
    row, = m["artifacts"]
    row.pop("remote_sha256_verified")
    row["remote_readback_verified"] = True
    row["status"] = "VERIFIED"
    m.clear()
    m.update(manifest_version=version, source={"name":DAY,"drive_id":"old-original"},
             verification={"master_status":"MASTER_PASS","information_loss":0,
                           "unresolved_discrepancies":0,"gates":dict.fromkeys(_LEGACY_GATES, True),
                           "remote_products_verified":1,"remote_products_total":1,
                           "remote_readback":"PASS"})
    m["products" if version=="MASTER_AUTONOMOUS_V1" else "indices"] = [row]


@pytest.mark.parametrize("version,route", [
    ("MASTER_AUTONOMOUS_V1","HISTORICAL_VERIFIED_PRODUCT"),
    ("MASTER_UNIFIED_V2","HISTORICAL_VERIFIED_INDEX"),
])
def test_restore_named_legacy_product_or_index(tmp_path,version,route):
    kw,r = fallback_fixture(tmp_path,mutate=lambda m:old_format(m,version))
    kw["category"] = route
    assert restore_historical(r,**kw).read_bytes() == DATA
    assert [a for a,_ in r.reads] == ["historical-manifest","historic-product"]


@pytest.mark.parametrize("version,route,mut,error", [
    ("MASTER_AUTONOMOUS_V1","LOSSLESS_NORMALIZED",lambda m:None,"CATEGORY"),
    ("MASTER_AUTONOMOUS_V1","HISTORICAL_VERIFIED_PRODUCT",lambda m:m["verification"].update(remote_products_total=2),"STATE"),
    ("MASTER_UNIFIED_V2","HISTORICAL_VERIFIED_INDEX",lambda m:m["verification"].update(remote_readback="NOT_RUN"),"STATE"),
    ("MASTER_UNIFIED_V2","HISTORICAL_VERIFIED_INDEX",lambda m:m["verification"]["gates"].pop("READ_PASS"),"STATE"),
    ("MASTER_UNIFIED_V2","HISTORICAL_VERIFIED_INDEX",lambda m:m["indices"][0].update(drive_id="old-original"),"PRODUCT"),
    ("MASTER_UNIFIED_V2","HISTORICAL_VERIFIED_INDEX",lambda m:m.update(indices=[],products=m["indices"]),"PRODUCT"),
])
def test_legacy_named_entry_requires_the_exact_route_and_evidence(tmp_path,version,route,mut,error):
    def remodel(m):
        old_format(m,version)
        mut(m)
    kw,r = fallback_fixture(tmp_path,mutate=remodel)
    kw["category"] = route
    with pytest.raises(Stop,match=f"CATALOG_HISTORICAL_MANIFEST_{error}"):
        restore_historical(r,**kw)
    assert len(r.reads)==1


def reuse_fixture(tmp_path, *, change=lambda reference:None):
    from agent37_v2.state import canonical
    def old_manifest(m):
        m.clear()
        m.update(schema_version="master-1",source_file=DAY,source_drive_id="old-raw",
                 source_sha256="b"*64,master_audit={"status":"MASTER_PASS","unresolved_discrepancies":0},
                 verified_products={"match_snapshots":{"bytes":len(DATA),
                                                      "sha256":hashlib.sha256(DATA).hexdigest()}})
    kw,r = fallback_fixture(tmp_path,mutate=old_manifest)
    kw["category"]="HISTORICAL_MASTER1_PRODUCT"
    descriptor={"source":DAY,"role":"match_snapshots","name":PRODUCT,
                "drive_id":"historic-product","size":len(DATA),"sha256":hashlib.sha256(DATA).hexdigest()}
    change(descriptor)
    raw=canonical(descriptor)
    kw["product_pin"]=(raw,hashlib.sha256(raw).hexdigest())
    return kw,r


def test_reused_master1_binds_product_role_digest_and_full_download(tmp_path):
    kw,r=reuse_fixture(tmp_path)
    assert restore_historical(r,**kw).read_bytes()==DATA
    assert [a for a,_ in r.reads]==["historical-manifest","historic-product"]


@pytest.mark.parametrize("change,error", [
    ({"source":"2025-09-29.parquet"},"PIN"),
    ({"name":"unrelated.parquet"},"PIN"),
    ({"role":"checksums"},"PIN"),
    ({"role":"nested_fields"},"BINDING"),
    ({"sha256":"0"*64},"BINDING"),
    ({"size":999},"BINDING"),
    ({"drive_id":"old-raw"},"BINDING"),
])
def test_reused_master1_refuses_unbound_identity(tmp_path,change,error):
    kw,r=reuse_fixture(tmp_path,change=lambda ref:ref.update(change))
    with pytest.raises(Stop,match=f"CATALOG_MASTER1_PRODUCT_{error}"):
        restore_historical(r,**kw)
    assert len(r.reads)==1


def test_reused_master1_refuses_descriptor_bytes_without_external_pin(tmp_path):
    kw,r=reuse_fixture(tmp_path)
    kw["product_pin"]=(kw["product_pin"][0],"0"*64)
    with pytest.raises(Stop,match="CATALOG_MASTER1_PRODUCT_PIN"):
        restore_historical(r,**kw)
    assert len(r.reads)==1
