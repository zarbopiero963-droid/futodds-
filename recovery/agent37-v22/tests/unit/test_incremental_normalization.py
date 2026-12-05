"""Contract tests for verified raw/product prefixes and streaming assembly."""
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from futodds.parquet_master.normalized_checkpoint import NormalizedCheckpoint


def test_resume_discards_only_uncommitted_suffix_and_assembles_exact_rows(tmp_path):
    a=pa.table({"source_row_index":[0,1],"raw":["x","y"]})
    b=pa.table({"source_row_index":[2,3],"raw":["z","w"]})
    root=tmp_path/"job"
    identity={"rows":4,"raw_product":"snapshot.parquet","source_sha256":"a"*64}
    schema={"snapshot.parquet":a.schema}
    check=NormalizedCheckpoint(root,identity,schema)
    pq.write_table(a,check.current/"snapshot.parquet")
    check.commit(2,{"cells":{"ok":2}})
    filename=root/"shard-000000"/"snapshot.parquet"
    before=filename.read_bytes()
    (check.current/"uncommitted").write_bytes(b"partial")
    check=NormalizedCheckpoint(root,identity,schema)
    assert check.offset==2 and check.counters=={"cells":{"ok":2}}
    assert not list(check.current.iterdir()) and filename.read_bytes()==before
    pq.write_table(b,check.current/"snapshot.parquet")
    check.commit(4,{"cells":{"ok":4}})
    out=tmp_path/"assembled"
    out.mkdir()
    assert check.assemble(out)=={"snapshot.parquet":4}
    assert pq.read_table(out/"snapshot.parquet").equals(pa.concat_tables([a,b]))


def test_bad_verified_shard_refuses_resume(tmp_path):
    table=pa.table({"source_row_index":[0],"raw":["verified"]})
    identity={"rows":1,"raw_product":"snapshot.parquet","source_sha256":"a"*64}
    schemas={"snapshot.parquet":table.schema}
    c=NormalizedCheckpoint(tmp_path/"job",identity,schemas)
    pq.write_table(table,c.current/"snapshot.parquet")
    c.commit(1,{})
    pq.write_table(pa.table({"source_row_index":[0],"raw":["modified"]}),
                   c.root/"shard-000000"/"snapshot.parquet")
    with pytest.raises(ValueError,match="integrity"):
        NormalizedCheckpoint(c.root,identity,schemas)
