from __future__ import annotations

import pytest

from agent37_v2.production_preflight import load_config
from agent37_v2.state import Stop,canonical
from agent37_v2.archive_master_checkpoint import digest


@pytest.fixture
def profile(tmp_path):
    tmp_path.chmod(0o700)
    reader=tmp_path/"reader.json"
    writer=tmp_path/"writer.json"
    for path in (reader,writer):
        path.write_text("{}")
        path.chmod(0o600)
    cfg={"schema":"ARCHIVE_PRODUCTION_PREFLIGHT_V1","drive":{},"reader_grant":str(reader),
         "writer_grant":str(writer),"workspace":str(tmp_path),
         "titles":{"checkpoint":"MASTER_CHECKPOINT.json","lock":"MASTER_LOCK.json"}}
    def invoke(sha=None):
        p=tmp_path/"profile.json"
        raw=canonical(cfg);p.write_bytes(raw)
        return load_config(p,sha or digest(raw))
    return cfg,invoke


def test_rejects_reuse_of_same_underlying_grant_file(profile):
    cfg,run=profile
    cfg["reader_grant"]=cfg["writer_grant"]
    with pytest.raises(Stop,match="ARCHIVE_PRODUCTION_PREFLIGHT_SAME_GRANT"):
        run()


def test_refuses_qa_titles_and_stale_pin(profile):
    cfg,run=profile
    assert run()["schema"]=="ARCHIVE_PRODUCTION_PREFLIGHT_V1"
    with pytest.raises(Stop,match="PRODUCTION_PREFLIGHT_PIN"):
        run("a"*64)
    cfg["titles"]["checkpoint"]="FUTODDS_QA_ARCHIVE_V3_example.json"
    with pytest.raises(Stop,match="ARCHIVE_PRODUCTION_PREFLIGHT_TITLE"):
        run()


def test_split_profile_rejects_overlap_and_same_device(profile, tmp_path):
    cfg, run=profile
    cfg.update(schema="ARCHIVE_PRODUCTION_PREFLIGHT_V2", workspace=str(tmp_path/"state"))
    state=tmp_path/"state"
    state.mkdir(mode=0o700)
    nested=state/"scratch"
    nested.mkdir(mode=0o700)
    cfg["scratch_workspace"]=str(nested)
    with pytest.raises(Stop,match="PREFLIGHT_OVERLAP"):
        run()
    scratch=tmp_path/"scratch"
    scratch.mkdir(mode=0o700)
    cfg["scratch_workspace"]=str(scratch)
    with pytest.raises(Stop,match="PREFLIGHT_SAME_DEVICE"):
        run()


def test_v1_does_not_accept_split_field(profile, tmp_path):
    cfg, run=profile
    cfg["scratch_workspace"]=str(tmp_path)
    with pytest.raises(Stop,match="PREFLIGHT_SCHEMA"):
        run()


@pytest.mark.parametrize("state,scratch,ok", [
    (256*1024**2, 2*1024**3, True),
    (256*1024**2-1, 5*1024**3, False),
    (5*1024**3, 2*1024**3-1, False),
])
def test_split_limits_both_volumes_without_claiming_recovery(monkeypatch, state, scratch, ok):
    from agent37_v2 import production_preflight as mod
    monkeypatch.setattr(mod,"resources",lambda path: {
        "disk_free":state if path.name=="state" else scratch,
    })
    result=mod._disk_report({"schema":mod._V2,"workspace":"/state","scratch_workspace":"/scratch"})
    assert result["initial_disk_reserve_ok"] is ok
    assert result["scratch_recovery_admitted"] is False
