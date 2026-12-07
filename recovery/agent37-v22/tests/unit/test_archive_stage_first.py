from contextlib import contextmanager
from unittest.mock import Mock, patch

import pytest

from agent37_v2.archive_stage_first import stage, _check_drive
from agent37_v2.state import Stop


def test_rejects_shared_or_reparented_destination_before_reading_sources():
    reader,uploader=Mock(),Mock()
    config={"destination":"isolated","destination_parent":"parent"}
    for change in ({"shared":True},{"parents":["different"]},{"name":"MASTER"}):
        uploader._get_json.return_value={"id":"isolated","name":"FUTODDS_NATIVE_PRODUCTION_ARCHIVES_APP",
            "parents":["parent"],"mimeType":"application/vnd.google-apps.folder","trashed":False,
            "ownedByMe":True,"shared":False,"permissions":[{"type":"user","role":"owner"}],
            "isAppAuthorized":True,"capabilities":{"canAddChildren":True},**change}
        with pytest.raises(Stop,match="ARCHIVE_STAGE_DESTINATION"):
            _check_drive(reader,uploader,config)
    reader._metadata.assert_not_called()


def test_stage_has_no_catalog_commit_and_requires_all_gates(tmp_path):
    config={"reader":"r","writer":"w","originals":"originals","destination":"isolated",
            "prior":{"folder":"predecessor"},"source":{"name":"2025-09-29.parquet"},
            "prior_source":{"name":"2025-09-28.parquet"}}
    marks={"DRIVE_RESTORE_PASS":True,"ZIP_MEMBERS_SHA256_PASS":True,
           "ORIGINAL_SHA256_PASS":True,"MANIFEST_READBACK_PASS":True}
    uploader=Mock()

    @contextmanager
    def grants(**kwargs):
        assert kwargs["destination"]=="isolated"
        yield Mock(),uploader,Mock()

    def run(remote, state, source, segment, previous, first, prior_source, **kwargs):
        assert remote is uploader and not first
        assert state.name=="2025-09-29" and kwargs["scratch_directory"].name==state.name
        kwargs["before_remote_publication"]()
        return {"source":source,"status":"VERIFIED","integrity":marks}

    module="agent37_v2.archive_stage_first"
    with (patch(module+"._plan",return_value=(config,tmp_path,tmp_path/"scratch")),
          patch(module+".archive_drive_split",side_effect=grants),
          patch(module+".resources",return_value={"disk_free":4*1024**3}),
          patch(module+"._check_drive") as check,
          patch(module+".worker.process",side_effect=run)):
        result=stage("profile","a"*64)
        assert result["status"]=="FIRST_ARCHIVE_STAGED_NOT_MASTER"
        assert result["master_written"] is False
        assert check.call_count==2
        marks["DRIVE_RESTORE_PASS"]=False
        with pytest.raises(Stop,match="ARCHIVE_STAGE_MISSING_GATE"):
            stage("profile","a"*64)
