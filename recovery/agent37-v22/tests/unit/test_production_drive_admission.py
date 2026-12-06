from __future__ import annotations

import httpx
import pytest

from agent37_v2.production_drive_admission import probe_destination
from agent37_v2.state import Stop


def config():
    return {"records":{k:{"id":k,"sha256":"0"*64,"parent":"master"} for k in ("checkpoint","lock","historic_snapshot")},
            "destination":{"id":"out","parent":"warehouse","name":"Native products"},
            "origins":{"folder":"originals","samples":["source-1","source-2"]}}


def transport(*, shared=False, writer_can_read_orig=False, can_create=True):
    def handle(req):
        assert req.method=="GET"
        ident=req.url.path.split("/")[-1]
        write=req.headers["authorization"]=="Bearer writer"
        if ident=="out":
            return httpx.Response(200,json=dict(id="out",name="Native products",parents=["warehouse"],
                mimeType="application/vnd.google-apps.folder",trashed=False,ownedByMe=True,shared=shared,
                permissions=[{"type":"user","role":"owner"}],isAppAuthorized=write,
                capabilities={"canAddChildren":can_create}))
        if ident.startswith("source-"):
            if write and not writer_can_read_orig:
                return httpx.Response(404)
            return httpx.Response(200,json=dict(id=ident,parents=["originals"],trashed=False))
        if ident=="historic_snapshot" and write:
            return httpx.Response(404)
        return httpx.Response(200,json=dict(id=ident,parents=["master"],sha256Checksum="0"*64,
            trashed=False,ownedByMe=True,isAppAuthorized=write,capabilities={"canEdit":write}))
    return httpx.MockTransport(handle)


@pytest.mark.parametrize("changes,allowed",[
    ({},True),({"shared":True},False),({"writer_can_read_orig":True},False),({"can_create":False},False)])
def test_narrow_scope_and_no_write_authorization(changes,allowed):
    result=probe_destination(config(),"reader","writer",transport=transport(**changes))
    assert result["drive_metadata_admitted"] is allowed
    assert result["production_start_authorized_by_probe"] is False
    assert result["legacy_writer_excluded"] is False


def test_rejects_output_aliased_to_original_folder():
    cfg=config()
    cfg["destination"]["id"]="originals"
    with pytest.raises(Stop,match="PRODUCTION_DRIVE_DESTINATION_NOT_ISOLATED"):
        probe_destination(cfg,"reader","writer",transport=transport())
