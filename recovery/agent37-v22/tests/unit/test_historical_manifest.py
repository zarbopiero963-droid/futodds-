import hashlib
import json
import pytest
from agent37_v2.historical_manifest import select_historical, restore_historical_selection
from agent37_v2.state import Stop

DAY="2025-09-17.parquet"
DATA=b"binary product"
SHA=hashlib.sha256(DATA).hexdigest()


def choose(obj, name, siblings=(), day=DAY):
    raw=json.dumps(obj).encode()
    return select_historical(raw, manifest_sha=hashlib.sha256(raw).hexdigest(),
                             day=day, selector=name, bounded_siblings=siblings)


def item():
    return dict(name="example.parquet",drive_id="product_9",bytes=len(DATA),sha256=SHA,
                remote_readback_verified=True)


def modern(version="MASTER_AUTONOMOUS_V1"):
    return {"manifest_version":version,"source":{"name":DAY},"products":[item()],
            ("partitions" if version=="MASTER_AUTONOMOUS_V1" else "master_partitions"):[]}


def test_v1_direct_product():
    assert choose(modern(),"example.parquet")==dict(drive_id="product_9",sha256=SHA,size=len(DATA))


def test_v1_duplicate_refused():
    p=modern()
    p["partitions"].append({**item(),"drive_id":"different"})
    with pytest.raises(Stop,match="NOT_UNIQUE"):
        choose(p,"example.parquet")


def test_v2_unpinned_even_if_semantics_pass_historically():
    p=modern("MASTER_UNIFIED_V2")
    p["products"]=[{"name":"example.parquet","drive_id":"product_9","verification":{"semantic_equal":True}}]
    with pytest.raises(Stop,match="NOT_PINNED"):
        choose(p,"example.parquet")


def test_v2_unnamed_partition_uses_id():
    p=modern("MASTER_UNIFIED_V2")
    e=item()
    e.pop("name")
    p["products"]=[]
    p["master_partitions"]=[e]
    assert choose(p,"product_9")["size"]==len(DATA)


def test_old_layout_matches_unique_hash_in_bound_siblings():
    p={"schema_version":"master-1","source_file":DAY,"verified_products":{
        "match_snapshots":dict(bytes=len(DATA),sha256=SHA),"checksums":{"drive_id":"sidecar"}}}
    candidate=dict(sidecar_id="sidecar",drive_id="object",sha256=SHA,size=len(DATA),name="a.parquet")
    assert choose(p,"match_snapshots",[candidate])["drive_id"]=="object"
    for siblings in ([{**candidate,"sidecar_id":"other"}],[candidate,{**candidate,"drive_id":"duplicate"}]):
        with pytest.raises(Stop,match="SIBLING_NOT_UNIQUE"):
            choose(p,"match_snapshots",siblings)


def test_wrong_day_and_modified_manifest_stop():
    with pytest.raises(Stop,match="SOURCE_MISMATCH"):
        choose(modern(),"example.parquet",day="2025-09-16.parquet")
    with pytest.raises(Stop,match="MANIFEST_PIN"):
        select_historical(b"{} ",manifest_sha=SHA,day=DAY,selector="example.parquet")


class Remote:
    def __init__(self,result=DATA,meta=None):
        self.result=result
        self.meta=meta

    def describe(self,ident):
        return self.meta or dict(drive_id=ident,sha256=SHA,size=len(DATA))

    def download(self,ident,file,maximum):
        assert maximum==len(DATA)
        file.write_bytes(self.result)


def test_restore_observes_bytes_not_only_provider_metadata(tmp_path):
    anchor=choose(modern(),"example.parquet")
    assert restore_historical_selection(Remote(),anchor,tmp_path/"ok",max_bytes=100).read_bytes()==DATA
    with pytest.raises(Stop,match="READBACK_MISMATCH"):
        restore_historical_selection(Remote(b"x"*len(DATA)),anchor,tmp_path/"bad",max_bytes=100)
    with pytest.raises(Stop,match="PROVIDER_MISMATCH"):
        restore_historical_selection(Remote(meta={**anchor,"sha256":"f"*64}),anchor,tmp_path/"wrong",max_bytes=100)
    assert not (tmp_path/"wrong").exists()


def test_v1_cross_section_alias_is_only_one_product():
    p=modern()
    p["partitions"].append(item())
    assert choose(p,"example.parquet")["drive_id"]=="product_9"
    p["partitions"].append(item())
    with pytest.raises(Stop,match="NOT_UNIQUE"):
        choose(p,"example.parquet")


def test_readback_receipt_has_to_be_boolean_true():
    p=modern()
    p["products"][0]["remote_readback_verified"]=1
    with pytest.raises(Stop,match="UNATTESTED"):
        choose(p,"example.parquet")
