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


def test_worker_preserves_verified_prefix_but_quarantines_partial_products(tmp_path):
    from agent37_v2.worker import prepare_normalization_workspace

    payload = tmp_path / "payload"
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    warehouse = payload / "warehouse"
    name = "2025-09-29.parquet"
    root = warehouse / ".resume" / name
    a = pa.table({"source_row_index": [0], "raw": ["first"]})
    identity = {"rows": 2, "raw_product": "snapshot.parquet", "source_sha256": "a" * 64}
    schema = {"snapshot.parquet": a.schema}
    check = NormalizedCheckpoint(root, identity, schema)
    pq.write_table(a, check.current / "snapshot.parquet")
    check.commit(1, {})
    ledger_bytes = (root / "progress.json").read_bytes()
    products = warehouse / "normalized"
    products.mkdir()
    (products / "partial.parquet").write_bytes(b"unfinished")
    (payload / "local_checkpoints").mkdir()
    prepare_normalization_workspace(payload, evidence, name)
    prepare_normalization_workspace(payload, evidence, name)
    assert (root / "progress.json").read_bytes() == ledger_bytes
    assert not products.exists()
    assert len(list(evidence.glob("incomplete-warehouse-*/normalized/partial.parquet"))) == 1
    assert len(list(evidence.glob("incomplete-local_checkpoints-*"))) == 1
    assert NormalizedCheckpoint(root, identity, schema).offset == 1


def test_worker_refuses_foreign_normalization_resume_tree(tmp_path):
    from agent37_v2.state import Stop
    from agent37_v2.worker import prepare_normalization_workspace

    payload = tmp_path / "payload"
    foreign = payload / "warehouse" / ".resume" / "foreign.parquet"
    foreign.mkdir(parents=True)
    evidence = tmp_path / "evidence"
    evidence.mkdir()
    with pytest.raises(Stop):
        prepare_normalization_workspace(payload, evidence, "2025-09-29.parquet")
    assert foreign.exists()
    assert not list(evidence.iterdir())
