import pyarrow as pa
import pyarrow.parquet as pq

from futodds.parquet_master.gates import discover_json_cols
from futodds.parquet_master.read_profile import batch_rows, open_parquet, serial_batches


def test_adaptive_batches_retain_rows_and_sample_quota_across_groups(tmp_path):
    target=tmp_path/"fixture.parquet"
    table=pa.table({"id":range(1005),"large":["x"*4096]*1005,
                    "late_json":["ordinary"]*840+['{"important": true}']*10+["ordinary"]*155})
    pq.write_table(table,target,row_group_size=87,use_dictionary=False)
    pf=open_parquet(target)
    batches=list(serial_batches(pf,max_rows=128))
    assert max(b.num_rows for b in batches)<=128
    assert pa.Table.from_batches(batches).equals(table,check_metadata=True)
    sample=pa.Table.from_batches(list(serial_batches(pf,limit=1000,target_bytes=60000)))
    assert sample.num_rows==1000
    assert sample.equals(table.slice(0,1000),check_metadata=True)
    assert discover_json_cols(target,official=[])==["late_json"]


def test_large_row_group_decreases_rows_without_dropping_oversized_single_row():
    assert batch_rows(100,50_000)==128
    assert batch_rows(100,100_000_000)==4
    assert batch_rows(1,10_000_000_000)==1
