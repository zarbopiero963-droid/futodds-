import httpx
import pytest

from agent37_v2.drive_v3_upload import DriveV3Uploads
from agent37_v2.state import Stop
from agent37_v2.worker import admit_native_day, segment_target


class Quota:
    def __init__(self, value):
        self.value = value
        self.calls = []
        self.remote = DriveV3Uploads(lambda: "fixture", folders=["fixture-read"],
                                     write_folder="fixture-write", transport=httpx.MockTransport(self.req))

    def req(self, req):
        self.calls.append(req.method)
        assert req.method == "GET"
        assert req.url.host == "www.googleapis.com"
        assert req.url.path == "/drive/v3/about"
        assert req.url.params["fields"] == "storageQuota(limit,usage)"
        return httpx.Response(200, json=self.value)


@pytest.mark.parametrize("quota", [{}, {"limit": 999, "usage": "0"},
    {"limit": "999", "usage": "-1"}, {"limit": "999"}, {"limit": "９９９", "usage": "0"}])
def test_unbounded_or_ambiguous_quota_does_not_authorize(quota):
    q = Quota({"storageQuota": quota})
    with q.remote.client, pytest.raises(Stop, match="DRIVE_QUOTA_UNKNOWN"):
        q.remote.require_storage(42)
    assert q.calls == ["GET"]


def test_quota_boundary_and_usage_over_limit():
    q = Quota({"storageQuota": {"limit": "103", "usage": "50"}})
    with q.remote.client:
        assert q.remote.require_storage(50, reserve_bytes=3) == 53
        with pytest.raises(Stop, match="DRIVE_QUOTA_INSUFFICIENT"):
            q.remote.require_storage(51, reserve_bytes=3)
        q.value["storageQuota"]["usage"] = "109"
        with pytest.raises(Stop, match="DRIVE_QUOTA_INSUFFICIENT"):
            q.remote.require_storage(0, reserve_bytes=3)


def test_resume_counts_only_proven_remote_segments(monkeypatch):
    cap = 16*1024**2
    q = Quota({"storageQuota": {"limit": str(cap+11), "usage": "1"}})
    first, second = {"index": 1, "size": 20, "sha256": "a"*64}, {"index": 2, "size": 10, "sha256": "b"*64}
    data = {"plan": [first, second], "archive": {"size": 30}, "objects": {}}
    name = segment_target("fixture", first)
    intent = {"name": name, "folder": "fixture-write", "size": 20, "sha256": "a"*64}
    with q.remote.client:
        with pytest.raises(Stop, match="DRIVE_QUOTA_INSUFFICIENT"):
            admit_native_day(q.remote, data, "fixture")
        data["objects"][name] = {"drive_id": "id", "native_intent": intent}
        monkeypatch.setattr(q.remote, "_confirmed", lambda i, d: False)
        with pytest.raises(Stop, match="DRIVE_UPLOAD_REUSE_NOT_VERIFIED"):
            admit_native_day(q.remote, data, "fixture")
        monkeypatch.setattr(q.remote, "_confirmed", lambda i, d: (i, d) == (intent, "id"))
        assert admit_native_day(q.remote, data, "fixture") == cap+10
    assert q.calls == ["GET", "GET"]


def test_archive_plan_cannot_understate_total():
    q = Quota({"storageQuota": {"limit": "100", "usage": "0"}})
    with q.remote.client, pytest.raises(Stop, match="DRIVE_QUOTA_BAD_PLAN"):
        admit_native_day(q.remote, {"plan": [{"size": 9}], "archive": {"size": 10}}, "fixture")
    assert q.calls == []
