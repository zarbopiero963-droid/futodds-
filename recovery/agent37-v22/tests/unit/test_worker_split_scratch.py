from pathlib import Path
import tempfile

import pytest

from agent37_v2 import worker
from agent37_v2.state import Stop,read


@pytest.fixture
def split(tmp_path):
    tmp_path.chmod(0o700)
    shm=Path("/dev/shm")
    if not shm.is_dir() or shm.stat().st_dev==tmp_path.stat().st_dev:
        pytest.skip("requires a second writable local test filesystem")
    with tempfile.TemporaryDirectory(prefix="futodds-split-test-",dir=shm) as d:
        yield tmp_path, Path(d)/"scratch"


def test_reuses_bound_scratch(split):
    durable,scratch=split
    state={"events":[],"objects":{}}
    worker._bind_scratch(durable,scratch,{"name":"a"},state)
    state["events"].append({"phase":"DOWNLOAD_ORIGINAL"})
    worker._bind_scratch(durable,scratch,{"name":"a"},state)
    with pytest.raises(Stop,match="WORKER_SPLIT_REBIND"):
        worker._bind_scratch(durable,scratch,{"name":"b"},state)


def test_missing_scratch_with_durable_activity_does_not_recreate(split):
    durable,scratch=split
    state={"events":[{"phase":"SEGMENTATION"}],"objects":{}}
    with pytest.raises(Stop,match="WORKER_SPLIT_SCRATCH_LOST"):
        worker._bind_scratch(durable,scratch,{"name":"a"},state)
    assert not scratch.exists()


def test_download_target_is_on_scratch_but_worker_journal_is_durable(split,monkeypatch):
    durable,scratch=split
    class Remote:
        folder="qa"
        def download(self, source, target, size):
            assert target==scratch/"payload"/"2025-09-29.parquet"
            assert read(durable/"checkpoint.json")["data"]["events"]==[]
            raise Stop("QA_STOP_BEFORE_BYTES")
    monkeypatch.setattr(worker,"guard",lambda root,*_:None)
    with pytest.raises(Stop,match="QA_STOP_BEFORE_BYTES"):
        worker.process(Remote(),durable,{"name":"2025-09-29.parquet","drive_id":"test","size":12},
                       1000,scratch_directory=scratch)
    assert (scratch/"worker-scratch.json").is_file()
    assert not (durable/"payload").exists()


def test_rebuild_restarts_only_local_work_and_keeps_audit_events(split):
    from agent37_v2.state import Journal
    durable,scratch=split
    context={"name":"a"}
    j=Journal(durable/"checkpoint.json",context)
    j.data["original"]={"sha256":"a"*64}
    j.record("VERIFY_ORIGINAL")
    j.data["members"]=[{"name":"old"}]
    j.record("NORMALIZATION")
    worker._bind_scratch(durable,scratch,context,j.data,
                         rebuild=lambda:worker._rebuild_before_publication(durable,j))
    saved=Journal(j.path,context).data
    assert [e["phase"] for e in saved["events"]]==["VERIFY_ORIGINAL","NORMALIZATION","SPLIT_SCRATCH_REBUILD"]
    assert "original" not in saved and "members" not in saved
    assert (scratch/"worker-scratch.json").is_file()


@pytest.mark.parametrize("reason",["publish_begin","orphan_intent","append_intent"])
def test_split_rebuild_never_resets_uncertain_remote_side_effects(split,reason):
    from agent37_v2.state import Journal
    durable,scratch=split
    context={"name":"a"}
    state=durable/"worker"
    state.mkdir(mode=0o700)
    j=Journal(state/"checkpoint.json",context)
    j.record("SEGMENTATION")
    if reason=="publish_begin":
        j.record("SPLIT_PUBLISH_BEGIN")
    elif reason=="orphan_intent":
        (state/"native-upload-pending.json").touch()
    else:
        (durable/"append-intent.json").touch()
    original=j.path.read_bytes()
    with pytest.raises(Stop,match="WORKER_SPLIT_SCRATCH_LOST"):
        worker._bind_scratch(state,scratch,context,j.data,
                             rebuild=lambda:worker._rebuild_before_publication(state,j))
    assert j.path.read_bytes()==original and not scratch.exists()
