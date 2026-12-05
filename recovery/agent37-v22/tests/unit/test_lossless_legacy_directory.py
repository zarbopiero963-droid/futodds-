"""No fake CLASS certification: manifest planning remains separate from reads."""
from datetime import date

import pytest

from agent37_v2.legacy_directory import plan_directory_readback
from agent37_v2.state import Stop

DAY=date(2025,9,28)
SNAP=f"match_snapshots__{DAY}.parquet"
NESTED=f"nested_fields__{DAY}.parquet"


def record(size,rows,hex_digit):
    return {"bytes":size,"rows":rows,"sha256":hex_digit*64}


def assertions():
    reconciliation={"schema_version":"dw-2","source_file":f"{DAY}.parquet",
                    "source_bytes":20,"source_sha256":"a"*64,"rows_metadata":5,
                    "rows_scanned":5,"rows_duckdb":5,
                    "files":{SNAP:record(13,5,"b"),NESTED:record(25,12,"c")}}
    partitions={"logical_product":NESTED,"logical_rows":12,"max_part_bytes":20,"parts":[
        {**record(12,5,"d"),"name":f"nested_fields__{DAY}.part-0001.parquet","source_row_range":[0,1]},
        {**record(16,7,"e"),"name":f"nested_fields__{DAY}.part-0002.parquet","source_row_range":[2,4]},
    ]}
    checksum="".join(f"{r['sha256']}  {n}\n" for n,r in reconciliation["files"].items())
    return reconciliation,partitions,checksum


def test_independent_parquet_partitions_are_not_logical_file_or_zip_segments():
    plan=plan_directory_readback(*assertions(),DAY)
    assert plan.source.rows == 5
    assert len(plan.products) == 3
    assert sum(p.size for p in plan.products if ".part-" in p.name) == 28 != plan.logical_product.size
    assert NESTED not in {p.name for p in plan.products}
    assert plan.partition_ranges == ((0,1),(2,4))


@pytest.mark.parametrize("defect",("gap","sum","sha","duplicate"))
def test_incoherent_legacy_evidence_refused(defect):
    source,partition,sha=assertions()
    if defect == "gap":
        partition["parts"][1]["source_row_range"]=[3,4]
    elif defect == "sum":
        partition["parts"][1]["rows"]=6
    elif defect == "sha":
        sha=sha.replace("b"*64,"f"*64)
    else:
        sha+=sha.splitlines()[0]+"\n"
    with pytest.raises(Stop):
        plan_directory_readback(source,partition,sha,DAY)


def _worker_inputs():
    from hashlib import sha256
    import json

    prior_payload = b"first-original"
    snapshot, nested1, nested2 = b"snapshot", b"part-one", b"part-two"
    def digest(payload):
        return sha256(payload).hexdigest()

    rec, parts, _ = assertions()
    rec.update(source_sha256=digest(prior_payload),source_bytes=len(prior_payload))
    rec["files"][SNAP] = {"sha256":digest(snapshot),"bytes":len(snapshot),"rows":5}
    for ref, content in zip(parts["parts"],[nested1,nested2]):
        ref.update(sha256=digest(content),bytes=len(content))
    checksum="".join(f"{r['sha256']}  {n}\n" for n,r in rec["files"].items())
    proof = dict(reconciliation=json.dumps(rec).encode(), partition_manifest=json.dumps(parts).encode(),
                 checksums=checksum.encode())
    prior = dict(name=f"{DAY}.parquet", drive_id="original", sha256=digest(prior_payload), size=len(prior_payload))
    def ref(key,value):
        return {"drive_id":"m-"+key,"sha256":digest(value),"size":len(value)}
    reference = {"kind":"DW2_DIRECTORY","folder":"read-only-prev",**{k:ref(k,b) for k,b in proof.items()}}

    class Remote:
        def __init__(self):
            self.names = {SNAP:["snapshot"],parts["parts"][0]["name"]:["part-1"],parts["parts"][1]["name"]:["part-2"]}
            self.objects = {"original":prior_payload,"snapshot":snapshot,"part-1":nested1,"part-2":nested2,
                            **{"m-"+k:v for k,v in proof.items()}}
            self.retrieved=[]

        def find_drive(self,name,folder):
            assert folder == "read-only-prev"
            return self.names.get(name,[])

        def download(self,key,path,maximum):
            self.retrieved.append(key)
            content=self.objects[key]
            assert len(content) <= maximum
            path.write_bytes(content)

    return Remote(), reference, prior


def test_worker_reads_each_predecessor_object_and_rechecks_on_resume(tmp_path):
    from agent37_v2.state import read
    from agent37_v2.worker import prior_from_manifest

    remote,ref,original=_worker_inputs()
    evidence=tmp_path/"prior"
    source,normalized=prior_from_manifest(remote,ref,evidence,original)
    assert source.read_bytes() == remote.objects["original"]
    assert sorted(x.name for x in normalized.iterdir()) == sorted(remote.names)
    assert len(remote.retrieved)==7
    receipt=read(evidence/"dw2-byte-evidence.json")
    assert receipt["phase"]=="BYTES_ONLY" and receipt["science_certified"] is False
    assert prior_from_manifest(remote,ref,evidence,original)==(source,normalized)
    assert len(remote.retrieved)==7
    (normalized/SNAP).write_bytes(b"damage")
    with pytest.raises(Stop,match="LEGACY_CACHE_BYTES_MISMATCH"):
        prior_from_manifest(remote,ref,evidence,original)


def test_worker_declines_wrong_or_duplicate_product_without_certifying(tmp_path):
    from agent37_v2.worker import prior_from_manifest

    remote,ref,original=_worker_inputs()
    remote.names[SNAP]=["snapshot","duplicate"]
    evidence=tmp_path/"prior"
    with pytest.raises(Stop,match="LEGACY_OBJECT_MISSING_OR_AMBIGUOUS"):
        prior_from_manifest(remote,ref,evidence,original)
    assert not (evidence/"dw2-byte-evidence.json").exists()


def test_product_corruption_has_no_success_marker(tmp_path):
    from agent37_v2.worker import prior_from_manifest

    remote,ref,original=_worker_inputs()
    remote.objects["part-2"]=b"bad-part"
    evidence=tmp_path/"prior"
    with pytest.raises(Stop,match="LEGACY_DOWNLOAD_BYTES_MISMATCH"):
        prior_from_manifest(remote,ref,evidence,original)
    assert not (evidence/"dw2-byte-evidence.json").exists()
    assert not list(evidence.rglob(".dw2-*"))


def test_inventory_refuses_nonexistent_calendar_date():
    from agent37_v2.worker import source_entry

    with pytest.raises(Stop,match="INVALID_SOURCE_DATE"):
        source_entry(dict(name="2025-02-30.parquet",size=5,file_id="fake",expected_sha256="a"*64))
