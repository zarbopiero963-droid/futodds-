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
