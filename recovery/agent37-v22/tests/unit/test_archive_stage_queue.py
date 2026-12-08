from contextlib import contextmanager
from datetime import date, timedelta
from unittest.mock import Mock, patch

import pytest

from agent37_v2.archive_master_checkpoint import digest
from agent37_v2.archive_stage_queue import run_archive_queue
from agent37_v2.state import Stop,read,save


@pytest.fixture
def prepared(tmp_path):
    state=tmp_path/"state"; state.mkdir()
    scratch=tmp_path/"scratch"; scratch.mkdir()
    files=[{"name":str(date(2025,9,16)+timedelta(days=i))+".parquet",
            "drive_id":f"id-{i}","size":1,"sha256":"a"*64} for i in range(18)]
    config={"source":files[13],"prior_source":files[12],"reader":"r","writer":"w","originals":"o",
            "prior":{"folder":"p"},"destination":"q"}
    def receipt(dir,source):
        dir.mkdir(exist_ok=True)
        d={"status":"VERIFIED","source":source,"manifest":{"id":source["drive_id"]},"integrity":{
            "DRIVE_RESTORE_PASS":True,"ZIP_MEMBERS_SHA256_PASS":True,"ORIGINAL_SHA256_PASS":True,"MANIFEST_READBACK_PASS":True}}
        save(dir/"receipt.json",d)
        return d
    seed=state/"2025-09-29"
    receipt(seed,files[13])
    uploader=Mock()
    @contextmanager
    def grants(**kwargs):
        assert kwargs["destination"]=="q"
        yield Mock(),uploader,Mock()
    def worker(remote,where,source,segment,manifest,first,prior,**kwargs):
        assert remote is uploader and not first and manifest=={"id":prior["drive_id"]}
        kwargs["before_remote_publication"]()
        return receipt(where,source)
    inputs=dict(profile="p",profile_sha="a"*64,inventory=str(state/"inventory.json"),
                inventory_sha="b"*64,seed_receipt_sha=digest((seed/"receipt.json").read_bytes()),limit=1)
    module="agent37_v2.archive_stage_queue"
    with (patch(module+"._plan",return_value=(config,state,scratch)),
          patch(module+"._private_bytes",return_value=b"fixture"),
          patch(module+".validate_inventory",return_value=files),
          patch(module+".archive_drive_split",side_effect=grants),
          patch(module+".resources",return_value={"disk_free":4*1024**3}),
          patch(module+"._check_drive"),patch(module+".verify_worker_receipt") as verify,
          patch(module+".worker.process",side_effect=worker) as process):
        yield inputs,state,verify,process


def test_resume_advances_only_after_readback_in_order(prepared):
    args,_,verify,process=prepared
    assert run_archive_queue(**args)["next"]=="2025-10-01.parquet"
    second=run_archive_queue(**args)
    assert second["next"]=="2025-10-02.parquet" and second["staged"]==3 and not second["master_written"]
    assert [c.args[2]["name"] for c in process.call_args_list]==["2025-09-30.parquet","2025-10-01.parquet"]
    assert verify.call_count==4


def test_ambiguous_worker_does_not_advance_cursor(prepared):
    args,state,verify,process=prepared
    process.side_effect=Stop("DRIVE_PUBLICATION_UNKNOWN")
    with pytest.raises(Stop,match="DRIVE_PUBLICATION_UNKNOWN"):
        run_archive_queue(**args)
    assert not (state/"staged-queue-cursor.json").exists()
    assert verify.call_count==1 and process.call_count==1


def test_cursor_drift_cannot_skip_next_file(prepared):
    args,state,_,process=prepared
    run_archive_queue(**args)
    location=state/"staged-queue-cursor.json"
    d=read(location); d["payload"]["next"]+=1; save(location,d)
    with pytest.raises(Stop,match="ARCHIVE_QUEUE_CURSOR_DIGEST"):
        run_archive_queue(**args)
    assert process.call_count==1
