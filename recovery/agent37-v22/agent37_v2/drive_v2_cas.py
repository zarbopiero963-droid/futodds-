"""One pinned Drive record with real v2 compare-and-swap; not a MASTER writer.

Drive v3 remains suitable for immutable blob creation and readback, not for
conditional overwrite. This adapter does not acquire a lease or grant access.
"""
from dataclasses import dataclass
import hashlib
import json
import re

import httpx

from .state import Stop, require
from .transport import identifier

_ORIGIN = "https://www.googleapis.com"
_LIMIT = 4 * 1024 * 1024
_FIELDS = "id,title,etag,parents(id),ownedByMe,fileSize,md5Checksum,labels(trashed)"
_STRONG_ETAG = re.compile(r'"[!#-~]{1,510}"', re.ASCII)


@dataclass(frozen=True)
class Snapshot:
    record_id: str
    etag: str
    body: bytes


class PinnedRecordCAS:
    def __init__(self, *, file_id, folder_id, title, access_token, transport=None):
        self._file = identifier(file_id)
        self._folder = identifier(folder_id)
        require(self._file != self._folder and isinstance(title, str)
                and 0 < len(title) <= 128 and "/" not in title and chr(92) not in title,
                "CAS_RECORD_PIN")
        self._title = title
        self._token = access_token
        self._client = httpx.Client(transport=transport, follow_redirects=False,
                                    trust_env=False, timeout=20)
        self._path = f"/drive/v2/files/{self._file}"

    def close(self):
        self._client.close()

    def _request(self, method, path, *, headers=None, **options):
        with self._client.stream(method, _ORIGIN + path,
                                 headers={"Authorization": "Bearer " + self._token(),
                                          **(headers or {})}, **options) as response:
            if response.status_code != 200:
                return response.status_code, b""
            result = bytearray()
            for chunk in response.iter_bytes(chunk_size=65536):
                require(len(result) + len(chunk) <= _LIMIT, "CAS_RECORD_TOO_LARGE")
                result.extend(chunk)
            return 200, bytes(result)

    def _metadata(self):
        status, body = self._request("GET", self._path, params={"fields": _FIELDS})
        require(status == 200 and len(body) <= 16384, "CAS_METADATA_UNAVAILABLE")
        try:
            record = json.loads(body)
        except (ValueError, UnicodeError):
            raise Stop("CAS_INVALID_METADATA") from None
        require(isinstance(record, dict) and record.get("id") == self._file
                and record.get("title") == self._title
                and record.get("parents") == [{"id": self._folder}]
                and record.get("ownedByMe") is True
                and record.get("labels") == {"trashed": False}, "CAS_RECORD_PIN_MISMATCH")
        tag, size, md5 = (record.get(k) for k in ("etag", "fileSize", "md5Checksum"))
        require(isinstance(tag, str) and _STRONG_ETAG.fullmatch(tag), "CAS_STRONG_ETAG_REQUIRED")
        require(isinstance(size, str) and re.fullmatch(r"[0-9]{1,7}", size)
                and int(size) <= _LIMIT and isinstance(md5, str)
                and re.fullmatch(r"[0-9a-f]{32}", md5), "CAS_INVALID_METADATA")
        return tag, int(size), md5

    def snapshot(self):
        before = self._metadata()
        status, content = self._request("GET", self._path, params={"alt": "media"})
        after = self._metadata()
        require(status == 200 and before == after
                and len(content) == before[1]
                and hashlib.md5(content, usedforsecurity=False).hexdigest() == before[2],
                "CAS_INCONSISTENT_READ")
        return Snapshot(self._file, before[0], content)

    def replace(self, expected, payload):
        """One conditional attempt; ambiguity requires external reconciliation."""
        require(type(expected) is Snapshot and expected.record_id == self._file and isinstance(expected.etag, str)
                and _STRONG_ETAG.fullmatch(expected.etag), "CAS_STRONG_ETAG_REQUIRED")
        require(type(payload) is bytes and 0 < len(payload) <= _LIMIT, "CAS_RECORD_SIZE")
        require(self.snapshot() == expected, "CAS_CONFLICT")
        try:
            status, _ = self._request("PUT", "/upload" + self._path,
                                      params={"uploadType": "media", "fields": "id"},
                                      headers={"If-Match": expected.etag,
                                               "Content-Type": "application/json"},
                                      content=payload)
        except (httpx.HTTPError, Stop):
            raise Stop("CAS_OUTCOME_UNKNOWN") from None
        if status == 412:
            raise Stop("CAS_CONFLICT")
        require(status == 200, "CAS_OUTCOME_UNKNOWN")
        try:
            actual = self.snapshot()
            require(actual.etag != expected.etag
                    and hashlib.sha256(actual.body).digest() == hashlib.sha256(payload).digest(),
                    "CAS_OUTCOME_UNKNOWN")
        except (httpx.HTTPError, Stop):
            raise Stop("CAS_OUTCOME_UNKNOWN") from None
        return actual
