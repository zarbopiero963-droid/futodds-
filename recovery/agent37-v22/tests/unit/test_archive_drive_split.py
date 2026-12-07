import json
from hashlib import sha256
from urllib.parse import parse_qs

import httpx
import pytest

from agent37_v2.archive_drive_split import archive_drive_split
from agent37_v2.narrow_grant_probe import DRIVE_FILE, DRIVE_READ
from agent37_v2.state import Stop


def grants(root):
    for role in ("reader", "writer"):
        path = root / role
        path.write_text(json.dumps({"type":"authorized_user","client_id":"test-app",
                                    "client_secret":"fixture","refresh_token":role}))
        path.chmod(0o600)
    return dict(read_grant=root/"reader", write_grant=root/"writer",
                originals_folder="originals", legacy_folder="historical", destination="archives")


def tokens(request, writer_scope=DRIVE_FILE):
    assert request.url.host == "oauth2.googleapis.com"
    role = parse_qs(request.content.decode())["refresh_token"][0]
    return httpx.Response(200,json={"access_token":role,"token_type":"Bearer","expires_in":3600,
                                   "scope":DRIVE_READ if role == "reader" else writer_scope})


def test_independent_read_for_originals_historical_and_output(tmp_path):
    payload = b"private fixture"
    seen = []
    def route(request):
        assert request.url.host == "www.googleapis.com"
        auth = request.headers["authorization"]
        if request.url.path.endswith("/about"):
            assert auth == "Bearer writer"
            seen.append("quota")
            return httpx.Response(200,json={"storageQuota":{"limit":"999999999","usage":"0"}})
        if request.url.path.endswith("/files"):
            query = request.url.params["q"]
            role = "writer" if "'archives' in parents" in query else "reader"
            assert auth == "Bearer "+role
            seen.append(role)
            return httpx.Response(200,json={"files":[]})
        assert auth == "Bearer reader"
        key = request.url.path.rsplit("/", 1)[1]
        parent = {"source":"originals","legacy":"historical","product":"archives","outsider":"other"}[key]
        if request.url.params.get("alt") == "media":
            seen.append(key)
            return httpx.Response(200,stream=httpx.ByteStream(payload))
        return httpx.Response(200,json={"id":key,"name":key,"parents":[parent],"trashed":False,
                                        "size":str(len(payload)),"sha256Checksum":sha256(payload).hexdigest(),
                                        "version":"1","mimeType":"application/octet-stream"})
    with archive_drive_split(**grants(tmp_path), transport=httpx.MockTransport(route),
                             token_transport=httpx.MockTransport(tokens)) as (_, uploader, _):
        for key in ("source","legacy","product"):
            target = tmp_path/key
            uploader.download(key, target, len(payload))
            assert target.read_bytes() == payload
        with pytest.raises(Stop,match="DRIVE_OBJECT_OUT_OF_SCOPE"):
            uploader.download("outsider", tmp_path/"outsider", len(payload))
        assert not (tmp_path/"outsider").exists()
        assert uploader.find_drive("prior.parquet","historical") == []
        assert uploader.find_drive("manifest.json","archives") == []
        assert uploader.require_storage(0) == 999999999
    assert seen == ["source","legacy","product","reader","writer","quota"]


@pytest.mark.parametrize("role",["folder","grant"])
def test_alias_refused_before_network(tmp_path,role):
    args = grants(tmp_path)
    args.update({"destination":"historical"} if role=="folder" else {"write_grant":args["read_grant"]})
    with pytest.raises(Stop,match="ARCHIVE_DRIVE_.*_ALIAS"):
        with archive_drive_split(**args):
            pytest.fail("admitted alias")


def test_refuse_broad_writer_scope_before_drive(tmp_path):
    def unexpected(_):
        pytest.fail("Drive should not receive any request")
    with archive_drive_split(**grants(tmp_path), transport=httpx.MockTransport(unexpected),
                             token_transport=httpx.MockTransport(lambda req:tokens(req,DRIVE_FILE+" "+DRIVE_READ))) as (_,_,writer):
        with pytest.raises(Stop,match="DRIVE_OAUTH_SCOPE"):
            writer()
