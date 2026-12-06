import hashlib

import httpx
import pytest

from agent37_v2.drive_v2_cas import PinnedRecordCAS, Snapshot
from agent37_v2.state import Stop


class Fake:
    def __init__(self):
        self.body = b'{"revision":1}'
        self.tag = '"initial"'
        self.parent = "folder123"
        self.read_race = False
        self.write_race = False
        self.timeout = False
        self.writes = 0

    def request(self, req):
        assert req.headers["authorization"] == "Bearer data"
        assert req.url.host == "www.googleapis.com"
        if req.method == "GET":
            assert req.url.path == "/drive/v2/files/file123"
            if req.url.params.get("alt") == "media":
                if self.read_race:
                    self.tag = '"new"'
                return httpx.Response(200, content=self.body)
            return httpx.Response(200, json=dict(id="file123", title="checkpoint.json",
                ownedByMe=True, parents=[{"id": self.parent}], labels={"trashed": False},
                fileSize=str(len(self.body)), etag=self.tag,
                md5Checksum=hashlib.md5(self.body, usedforsecurity=False).hexdigest()))
        assert req.method == "PUT" and req.url.path == "/upload/drive/v2/files/file123"
        self.writes += 1
        if self.write_race:
            self.tag = '"other-writer"'
        if req.headers["if-match"] != self.tag:
            return httpx.Response(412)
        self.body, self.tag = req.content, '"replaced"'
        if self.timeout:
            raise httpx.ReadTimeout("response lost", request=req)
        return httpx.Response(200, json={"id": "file123"})

    def cas(self):
        return PinnedRecordCAS(file_id="file123", folder_id="folder123",
                               title="checkpoint.json", access_token=lambda: "data",
                               transport=httpx.MockTransport(self.request))


def test_write_and_confirm_exact_bytes():
    fake = Fake()
    cas = fake.cas()
    try:
        assert cas.replace(cas.snapshot(), b'{"revision":2}') == Snapshot(
            "file123", '"replaced"', b'{"revision":2}')
        assert fake.writes == 1
    finally:
        cas.close()


@pytest.mark.parametrize("attribute,value,error", [
    ("parent", "lookalike456", "CAS_RECORD_PIN_MISMATCH"),
    ("tag", 'W/"weak"', "CAS_STRONG_ETAG_REQUIRED"),
    ("tag", "*", "CAS_STRONG_ETAG_REQUIRED"),
    ("read_race", True, "CAS_INCONSISTENT_READ"),
])
def test_bad_identity_or_read(attribute, value, error):
    fake = Fake()
    setattr(fake, attribute, value)
    cas = fake.cas()
    try:
        with pytest.raises(Stop, match=error):
            cas.snapshot()
        assert fake.writes == 0
    finally:
        cas.close()


def test_writer_changes_between_read_and_put():
    fake = Fake()
    fake.write_race = True
    cas = fake.cas()
    try:
        with pytest.raises(Stop, match="CAS_CONFLICT"):
            cas.replace(cas.snapshot(), b'{"revision":2}')
        assert fake.writes == 1 and fake.body == b'{"revision":1}'
    finally:
        cas.close()


def test_timeout_after_commit_requires_reconciliation_no_retry():
    fake = Fake()
    fake.timeout = True
    cas = fake.cas()
    try:
        with pytest.raises(Stop, match="CAS_OUTCOME_UNKNOWN"):
            cas.replace(cas.snapshot(), b'{"revision":2}')
        assert fake.writes == 1
        assert cas.snapshot().body == b'{"revision":2}'
    finally:
        cas.close()
