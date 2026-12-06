from __future__ import annotations

import pytest

from agent37_v2.archive_qa_launch import load_profile
from agent37_v2.state import Stop,canonical
from agent37_v2.archive_master_checkpoint import digest


@pytest.fixture
def profile(tmp_path):
    tmp_path.chmod(0o700)
    cfg={"schema":"ARCHIVE_QA_SERVICE_V1","title":"FUTODDS_QA_ARCHIVE_V3_"+"b"*32+".json",
         "record_id":"record","qa_folder":"qa-destination","originals_folder":"read-only-origin",
         "epoch":1,"writer":"qa-cycle-"+"a"*32,"inventory":"/private/inventory.json",
         "receipt_root":"/private/receipts","grant":"/private/token.json",
         "baseline_sha":"d"*64,"inventory_sha":"a"*64,"predecessor_sha":"a"*64,"first_previous":{}}
    def invoke(permit=False, pin=None):
        file=tmp_path/"profile.json"
        raw=canonical(cfg)
        file.write_bytes(raw)
        if permit:
            (tmp_path/"ARCHIVE_QA_SERVICE_AUTHORIZED.json").write_bytes(
                canonical({"scope":"ARCHIVE_QA_ONLY","profile_sha256":digest(raw)}))
        return load_profile(tmp_path,file,pin or digest(raw))
    return cfg,invoke


def test_rejects_production_checkpoint_name_before_accessing_grant(profile):
    config,run=profile
    config["title"]="MASTER_CHECKPOINT.json"
    with pytest.raises(Stop,match="ARCHIVE_QA_PROFILE_SCHEMA"):
        run(True)


def test_refuses_unpinned_or_unapproved_profile(profile):
    _,run=profile
    with pytest.raises(Stop,match="ARCHIVE_QA_PROFILE_PIN"):
        run(pin="c"*64)
    with pytest.raises(Stop,match="ARCHIVE_QA_PROFILE_NOT_AUTHORIZED"):
        run()


def test_refuses_to_write_in_source_folder(profile):
    config,run=profile
    config["qa_folder"]=config["originals_folder"]
    with pytest.raises(Stop,match="ARCHIVE_QA_PROFILE_IDENTITY"):
        run(True)
