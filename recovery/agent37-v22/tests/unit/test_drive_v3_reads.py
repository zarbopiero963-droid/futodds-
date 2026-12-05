from hashlib import sha256

import httpx
import pytest

from agent37_v2.drive_v3 import DriveV3Reads
from agent37_v2.state import Stop


def fake(content, *, version="7", mime="application/octet-stream", parent="fixture-folder"):
    return {"id":"fixture-object","name":"fixture.parquet","parents":[parent],"trashed":False,
            "size":str(len(content)),"sha256Checksum":sha256(content).hexdigest(),
            "version":version,"mimeType":mime}


def test_download_resumes_after_partial_response_and_verifies_bytes(tmp_path):
    payload=b"first-and-second-batches"
    split=8
    seen=[]
    def route(request):
        assert request.url.host=="www.googleapis.com"
        assert request.headers["authorization"]=="Bearer fixture-token"
        if request.url.params.get("alt")!="media":
            return httpx.Response(200,json=fake(payload))
        rng=request.headers.get("Range")
        seen.append(rng)
        if rng is None:
            return httpx.Response(200,stream=httpx.ByteStream(payload[:split]))
        assert rng==f"bytes={split}-"
        return httpx.Response(206,headers={"Content-Range":f"bytes {split}-{len(payload)-1}/{len(payload)}"},
                              stream=httpx.ByteStream(payload[split:]))

    client=DriveV3Reads(lambda:"fixture-token",folders=["fixture-folder"],transport=httpx.MockTransport(route))
    try:
        dest=tmp_path/"target"
        with pytest.raises(Stop,match="DRIVE_DOWNLOAD_TRUNCATED"):
            client.download("fixture-object",dest,len(payload))
        assert not dest.exists()
        client.download("fixture-object",dest,len(payload))
        assert dest.read_bytes()==payload
        assert seen==[None,f"bytes={split}-"]
        assert list(tmp_path.iterdir())==[dest]
    finally:
        client.close()


@pytest.mark.parametrize("difference",["changed_version","bad_digest","different_parent"])
def test_failed_validation_never_replaces_existing_output(tmp_path,difference):
    payload=b"complete"
    checks=0
    def route(request):
        nonlocal checks
        if request.url.params.get("alt")=="media":
            return httpx.Response(200,stream=httpx.ByteStream(b"mismatch" if difference=="bad_digest" else payload))
        checks+=1
        return httpx.Response(200,json=fake(payload,
              version="8" if checks>1 and difference=="changed_version" else "7",
              parent="not-allowed" if difference=="different_parent" else "fixture-folder"))

    client=DriveV3Reads(lambda:"fixture-token",folders=["fixture-folder"],transport=httpx.MockTransport(route))
    try:
        target=tmp_path/"target"
        target.write_bytes(b"previous")
        with pytest.raises(Stop):
            client.download("fixture-object",target,len(payload))
        assert target.read_bytes()==b"previous"
    finally:
        client.close()
