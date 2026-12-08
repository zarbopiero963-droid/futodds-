from hashlib import sha256

import httpx
import pytest

from agent37_v2.drive_v3_upload import DriveV3Uploads, _session
from agent37_v2.state import Stop, read

SESSION="https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable&upload_id=fixture-1"
SESSION_WITH_ECHO=SESSION+"&supportsAllDrives=true&fields=id&session_crd=synthetic-fixture%3D"


class DriveFixture:
    def __init__(self):
        self.payload=b"x"*(1024*1024)+b"tail"
        self.total=len(self.payload)
        self.sha=sha256(self.payload).hexdigest()
        self.id_calls=0
        self.post_calls=0
        self.received=bytearray()
        self.lost=True
        self.session=SESSION
        self.offset_requests=0

    @property
    def complete(self):
        return self.received==self.payload

    def request(self,request):
        assert request.url.host=="www.googleapis.com"
        if request.url.path=="/drive/v3/files/generateIds":
            self.id_calls+=1
            return httpx.Response(200,json={"ids":["fixture-id"]})
        if request.url.path=="/drive/v3/files/fixture-id":
            if not self.complete:
                return httpx.Response(404)
            return httpx.Response(200,json={"id":"fixture-id","name":"output.parquet",
                "parents":["fixture-write"],"trashed":False,"mimeType":"application/octet-stream",
                "size":str(self.total),"version":"1","sha256Checksum":self.sha})
        if request.url.path=="/drive/v3/files":
            assert "fixture-write" in request.url.params["q"]
            return httpx.Response(200,json={"files":[{"id":"fixture-id","name":"output.parquet",
                   "parents":["fixture-write"],"trashed":False}] if self.complete else []})
        if request.method=="POST":
            self.post_calls+=1
            assert b'"id":"fixture-id"' in request.content
            return httpx.Response(200,headers={"Location":self.session})
        assert request.method=="PUT"
        offset=len(self.received)
        if request.headers["Content-Range"]==f"bytes */{self.total}":
            self.offset_requests+=1
            return httpx.Response(308,headers={"Range":f"bytes=0-{offset-1}"}) if offset else httpx.Response(308)
        assert request.content==self.payload[offset:offset+len(request.content)]
        assert request.headers["Content-Range"]==f"bytes {offset}-{offset+len(request.content)-1}/{self.total}"
        self.received.extend(request.content)
        if self.lost:
            self.lost=False
            raise httpx.ReadTimeout("simulated lost upload acknowledgement")
        if self.complete:
            return httpx.Response(201,json={"id":"fixture-id"})
        return httpx.Response(308,headers={"Range":f"bytes=0-{len(self.received)-1}"})

    def client(self):
        return DriveV3Uploads(lambda:"fixture",folders=["fixture-read"],write_folder="fixture-write",
                              transport=httpx.MockTransport(self.request))


@pytest.mark.parametrize("session", [SESSION, SESSION_WITH_ECHO])
def test_upload_resumes_one_reserved_id_after_lost_chunk_ack(tmp_path,session):
    fixture=DriveFixture()
    fixture.session=session
    source=tmp_path/"source"
    source.write_bytes(fixture.payload)
    state=tmp_path/"checkpoint.json"
    expected={"size":fixture.total,"sha256":fixture.sha}
    client=fixture.client()
    try:
        with pytest.raises(Stop,match="DRIVE_UPLOAD_TIMEOUT"):
            client.upload(source,"output.parquet",expected,state)
        assert read(state)["file_id"]=="fixture-id"
        assert read(state)["session"]==session
        assert not fixture.complete
    finally:
        client.close()
    successor=fixture.client()
    try:
        assert successor.upload(source,"output.parquet",expected,state)=="fixture-id"
        assert successor.upload(source,"output.parquet",expected,state)=="fixture-id"
        assert fixture.complete and fixture.id_calls==fixture.post_calls==fixture.offset_requests==1
    finally:
        successor.close()


def test_upload_rejects_untrusted_session_before_sending_bytes(tmp_path):
    fixture=DriveFixture()
    fixture.session="https://fixture.invalid/upload?upload_id=fixture"
    source=tmp_path/"source"
    source.write_bytes(fixture.payload)
    client=fixture.client()
    try:
        with pytest.raises(Stop,match="DRIVE_UPLOAD_SESSION_UNTRUSTED"):
            client.upload(source,"output.parquet",{"size":fixture.total,"sha256":fixture.sha},tmp_path/"state")
        assert fixture.received==b""
    finally:
        client.close()


def test_upload_requires_destination_distinct_from_source_folders():
    with pytest.raises(Stop,match="DRIVE_WRITE_FOLDER_MUST_BE_ISOLATED"):
        DriveV3Uploads(lambda:"fixture",folders=["same"],write_folder="same")


def test_worker_publish_uses_native_transport_without_box(tmp_path):
    from agent37_v2.state import Journal
    from agent37_v2.worker import publish

    fixture=DriveFixture()
    fixture.lost=False
    source=tmp_path/"source"
    source.write_bytes(fixture.payload)
    journal=Journal(tmp_path/"worker.json",{"scope":"qa-fixture"})
    expected={"size":fixture.total,"sha256":fixture.sha}
    client=fixture.client()
    try:
        assert publish(client,journal,source,expected,"output.parquet")=="fixture-id"
        assert fixture.complete and fixture.post_calls==1
        source.unlink()
        assert publish(client,journal,source,expected,"output.parquet")=="fixture-id"
        assert fixture.post_calls==1
        assert journal.data["objects"]["output.parquet"]["location_confirmed"] is True
        assert "box_id" not in journal.data["objects"]["output.parquet"]
    finally:
        client.close()


def test_native_worker_refuses_production_entrypoint_before_credentials(tmp_path):
    from agent37_v2.worker import command

    with pytest.raises(Stop,match="NATIVE_MODE_NOT_AUTHORIZED"):
        command("run",tmp_path,{"transport":"drive-v3"})


@pytest.mark.parametrize("url", [
    SESSION+"&supportsAllDrives=false",
    SESSION+"&fields=name",
    SESSION+"&fields=id&fields=id",
    SESSION+"&session_crd=x&session_crd=y",
    SESSION+"&session_crd=",
    SESSION+"&session_crd=x%0Ay",
    SESSION+"&session_crd=../../invalid",
    SESSION+"&unknown=fixture",
    SESSION+"&upload_id=duplicate",
    SESSION_WITH_ECHO+"&extra=fixture",
    SESSION_WITH_ECHO.replace("https://", "http://"),
    SESSION_WITH_ECHO.replace("www.googleapis.com/", "www.googleapis.com@fixture.invalid/"),
    SESSION_WITH_ECHO.replace("/files?", "/other?"),
    SESSION_WITH_ECHO+"#fragment",
])
def test_upload_session_flags_fail_closed(url):
    with pytest.raises(Stop,match="DRIVE_UPLOAD_SESSION_UNTRUSTED"):
        _session(url)
