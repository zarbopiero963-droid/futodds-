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
