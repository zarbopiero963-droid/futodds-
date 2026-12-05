import os
from pathlib import Path

import httpx
import pytest

from agent37_v2 import archive, science, transport, worker
from agent37_v2.state import Journal, Stop, budget, fingerprint, lock, read, save
from parquet_master_fixtures import write_daily_parquet


class FixtureRemote:
    folder = "fixture"

    def __init__(self):
        self.drive = {}
        self.staged = {}
        self.uploads = 0
        self.lose_response = False
        self.downloads = []
        self.failure = None

    def stage(self, path, name, size, sha1):
        self.staged[name] = path.read_bytes()
        return name

    def find_drive(self, name):
        return [name] if name in self.drive else []

    def signed_url(self, name):
        return name

    def transfer(self, signed, name):
        self.uploads += 1
        self.drive[name] = self.staged[signed]
        if self.lose_response:
            self.lose_response = False
            raise Stop("MCP_TIMEOUT", True)
        return name

    def download(self, remote_id, destination, maximum):
        self.downloads.append(remote_id)
        if remote_id not in self.drive:
            raise Stop("REMOTE_MISSING")
        data = self.drive[remote_id]
        assert len(data) <= maximum
        destination.write_bytes(data)


def test_persistent_budget_is_precharged_and_rejects_bad_state(tmp_path):
    p = tmp_path / "call_counter.json"
    with pytest.raises(Stop, match="MISSING_OR_CORRUPT"):
        budget(p, 114)
    save(p, {"label": "composio", "calls": 3, "micros_spent": 342})
    assert budget(p, 200)["micros_spent"] == 542
    assert budget(p)["calls"] == 4
    with pytest.raises(Stop, match="EXHAUSTED"):
        budget(p, 5_000_000)
    assert budget(p)["micros_spent"] == 542
    save(p, {"label": "composio", "calls": 3, "micros_spent": 0})
    with pytest.raises(Stop, match="INCOHERENT"):
        budget(p)


@pytest.mark.parametrize("status,expected", [(413, "SIZE_LIMIT"), (401, "AUTH_OR_ACCESS"),
                                             (403, "AUTH_OR_ACCESS"), (429, "RATE_LIMIT"),
                                             (504, "TIMEOUT"), (503, "HTTP_503")])
def test_http_error_is_classified_and_reserved(tmp_path, monkeypatch, status, expected):
    save(tmp_path / "call_counter.json", {"label": "composio", "calls": 0, "micros_spent": 0})
    monkeypatch.setenv("COMPOSIO_API_KEY", "fake")
    remote = transport.Remote(tmp_path, {"drive_folder": "drive", "connected_account_id": "id",
                              "billing_reviewed": True, "max_micros_per_execute": 114,
                              "composio_base": "https://backend.composio.dev"})
    remote.client.close()
    remote.client = httpx.Client(transport=httpx.MockTransport(
        lambda _: httpx.Response(status, json={"error": "https://service.test/signed?secret=fake"})))
    with pytest.raises(Stop, match=f"^MCP_{expected}$"):
        remote.action("GOOGLEDRIVE_UPLOAD_FROM_URL", {})
    assert budget(tmp_path / "call_counter.json")["calls"] == 1
    remote.close()


def test_expired_signed_readback_url(tmp_path, monkeypatch):
    save(tmp_path / "call_counter.json", {"label": "composio", "calls": 0, "micros_spent": 0})
    monkeypatch.setenv("COMPOSIO_API_KEY", "fake")
    remote = transport.Remote(tmp_path, {"drive_folder": "drive", "connected_account_id": "id",
                              "billing_reviewed": True, "max_micros_per_execute": 114,
                              "composio_base": "https://backend.composio.dev"})
    remote.client.close()
    def response(request):
        if request.method == "GET":
            return httpx.Response(403)
        return httpx.Response(200, json={"successful": True, "data": {"s3url": "https://example.test/x"}})
    remote.client = httpx.Client(transport=httpx.MockTransport(response))
    with pytest.raises(Stop, match="URL_EXPIRED_OR_ACCESS"):
        remote.download("item", tmp_path / "file", 100)
    assert not (tmp_path / "file").exists()
    remote.close()


def test_ambiguous_upload_reconciled_without_repeat(tmp_path):
    remote = FixtureRemote()
    local = tmp_path / "data.bin"
    local.write_bytes(b"fixture")
    p = tmp_path / "journal.json"
    entry = fingerprint(local)
    remote.lose_response = True
    with pytest.raises(Stop, match="TIMEOUT"):
        worker.publish(remote, Journal(p, {}), local, entry, "object")
    assert worker.publish(remote, Journal(p, {}), local, entry, "object") == "object"
    assert remote.uploads == 1


def test_unresolved_upload_and_duplicate_drive_block(tmp_path, monkeypatch):
    remote = FixtureRemote()
    local = tmp_path / "data.bin"
    local.write_bytes(b"fixture")
    path = tmp_path / "journal.json"
    monkeypatch.setattr(remote, "transfer", lambda *_: (_ for _ in ()).throw(Stop("TIMEOUT")))
    with pytest.raises(Stop, match="TIMEOUT"):
        worker.publish(remote, Journal(path, {}), local, fingerprint(local), "object")
    with pytest.raises(Stop, match="UNRESOLVED"):
        worker.publish(remote, Journal(path, {}), local, fingerprint(local), "object")
    monkeypatch.setattr(remote, "find_drive", lambda _: ["id1", "id2"])
    with pytest.raises(Stop, match="DUPLICATE"):
        worker.publish(remote, Journal(path, {}), local, fingerprint(local), "object")


def test_corrupt_checkpoint_and_concurrency(tmp_path):
    path = tmp_path / "checkpoint.json"
    Journal(path, {}).record("fixture")
    changed = read(path)
    changed["data"]["events"] = []
    save(path, changed)
    with pytest.raises(Stop, match="CHECKPOINT_INVALID"):
        Journal(path, {})
    with lock(tmp_path / "lock"), pytest.raises(Stop, match="ALREADY_RUNNING"), lock(tmp_path / "lock"):
        pytest.fail("unexpected second owner")


def test_real_science_gate_and_lossless_restore_with_fake_remote(tmp_path, monkeypatch):
    remote = FixtureRemote()
    source_path = write_daily_parquet(tmp_path / "2025-09-16.parquet",
                                     day="2025-09-16", event_ids=[1, 2])
    remote.drive["source-id"] = source_path.read_bytes()
    source = {"name": source_path.name, "drive_id": "source-id", **fingerprint(source_path)}
    # Exercise the actual Arrow/DuckDB gates as well as persisted receipts.
    receipt = worker.process(remote, tmp_path / "job", source, 10_000, first=True)
    assert receipt["status"] == "VERIFIED"
    path = tmp_path / "manifest.json"
    remote.download(receipt["manifest"]["drive_id"], path, receipt["manifest"]["size"])
    manifest = read(path)
    worker.restore(remote, manifest, tmp_path / "recovery", extract=True)
    recovered = tmp_path / "recovery" / "contents" / source["name"]
    assert recovered.read_bytes() == source_path.read_bytes()
    from copy import deepcopy
    altered = deepcopy(manifest)
    altered["gates"]["intra"]["gates"].pop("READ_PASS")
    with pytest.raises(Stop, match="SCIENTIFIC_GATE_FAILED"):
        worker.verify_manifest(altered)
    for artifact in manifest["members"]:
        assert fingerprint(tmp_path / "recovery" / "contents" / artifact["name"]) == {
            k: artifact[k] for k in ("size", "sha256")}
    prior_cache = tmp_path / "predecessor"
    previous_source, previous_normalized = worker.prior_from_manifest(remote, receipt["manifest"], prior_cache, source)
    assert previous_source.read_bytes() == source_path.read_bytes()
    assert list(previous_normalized.glob("match_snapshots__*.parquet"))
    assert not list(previous_normalized.glob("nested_fields__*.parquet"))
    assert not (prior_cache / "restored.zip").exists()
    downloads = list(remote.downloads)
    worker.prior_from_manifest(remote, receipt["manifest"], prior_cache, source)
    assert remote.downloads == downloads
    uploads = remote.uploads
    worker.process(remote, tmp_path / "job", source, 10_000, first=True)
    assert uploads == remote.uploads


def test_native_uses_v1_without_api_key_and_reserves_before_call(tmp_path, monkeypatch):
    from agent37_v2 import native
    monkeypatch.delenv("COMPOSIO_API_KEY", raising=False)
    save(tmp_path / "call_counter.json", {"label": "composio", "calls": 0, "micros_spent": 0})

    class Managed:
        def call(self, tool, args):
            assert budget(tmp_path / "call_counter.json")["calls"] == 1
            return {"successful": True, "data": {"files": []}}

        def close(self):
            pass

    monkeypatch.setattr(native, "runtime_classes", lambda _: (Managed, object))
    remote = native.create_remote(tmp_path, {"drive_folder": "drive", "box_folder": "box",
                                  "billing_reviewed": True, "max_micros_per_execute": 114})
    try:
        assert remote.find_drive("test") == []
    finally:
        remote.close()


def test_authoritative_inventory_uses_drive_blob_digests(tmp_path):
    from datetime import date, timedelta
    from agent37_v2 import discovery

    class Listing:
        def action(self, tool, args):
            assert tool == "GOOGLEDRIVE_LIST_FILES"
            assert "fixture-originals" in args["q"]
            return {"files": [{"id": f"orig-{index}", "size": "32",
                               "name": f"{date(2025, 9, 16) + timedelta(days=index)}.parquet",
                               "parents": ["fixture-originals"], "trashed": False,
                               "sha256Checksum": "a" * 64} for index in range(437)]}

    path = tmp_path / "inventory.json"
    discovery.recover_inventory(Listing(), path, "fixture-originals")
    assert len(worker.inventory({"inventory": str(path), "inventory_sha256": fingerprint(path)["sha256"]})) == 437


def test_native_box_uses_existing_client_and_refuses_wrong_scope(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from agent37_v2 import native
    staged = tmp_path / "payload"
    staged.write_bytes(b"fixture")
    digest = worker.sha1_file(staged)

    class Box:
        def __init__(self):
            self.files = {}

        def find_file(self, name, folder):
            assert folder == "isolated"
            return "boxid" if name in self.files else None

        def upload_file(self, path, remote_name, folder_id):
            self.files[remote_name] = path.read_bytes()
            return SimpleNamespace(file_id="boxid")

        def get_file_metadata(self, file_id):
            return {"id": file_id, "name": "segment", "parent": {"id": "isolated"},
                    "size": 7, "sha1": digest}

        def delete_and_purge(self, file_id):
            del self.files["segment"]

    monkeypatch.setattr(native, "runtime_classes", lambda _: (object, Box))
    remote = native.create_remote(tmp_path, {"drive_folder": "drive", "box_folder": "isolated",
                                  "billing_reviewed": True, "max_micros_per_execute": 114})
    try:
        assert remote.stage(staged, "segment", 7, digest) == "boxid"
        assert remote.stage(staged, "segment", 7, digest) == "boxid"
        with pytest.raises(Stop, match="BOX_OBJECT_MISMATCH"):
            remote.purge_staging("boxid", "unrelated", 7, digest)
        remote.purge_staging("boxid", "segment", 7, digest)
        assert not remote.box_client.files
    finally:
        remote.close()


def test_chronological_discovery_matches_immediate_original(tmp_path):
    from datetime import date, timedelta
    from agent37_v2 import discovery
    from agent37_v2.state import canonical
    files = [{"file_id": f"id-{index}", "size": 20,
              "name": f"{date(2025, 9, 16) + timedelta(days=index)}.parquet",
              "expected_sha256": "a" * 64} for index in range(437)]
    inv = tmp_path / "census.json"
    save(inv, {"files": files})
    previous = worker.source_entry(next(item for item in files if item["name"] == "2025-10-01.parquet"))
    manifest = {"schema": worker.VERSION, "source": previous, "members": [previous],
                "gates": {"intra": {"status": "MASTER_PASS_INTRA", "gates": dict.fromkeys(science.INTRA, True)},
                          "specialized": dict.fromkeys(science.SPECIAL, True),
                          "cross": {"CROSS_FILE_RECONSTRUCTION_PASS": True}},
                "integrity": dict.fromkeys(("DRIVE_RESTORE_PASS", "ZIP_MEMBERS_SHA256_PASS", "ORIGINAL_SHA256_PASS"), True)}
    data = canonical(manifest)
    import hashlib
    digest = hashlib.sha256(data).hexdigest()

    class Listing(FixtureRemote):
        def action(self, tool, args):
            assert "2025-10-01.manifest.json" in args["q"]
            return {"files": [{"id": "manifest", "size": str(len(data)), "sha256Checksum": digest,
                               "parents": ["evidence"], "trashed": False}]}

    remote = Listing()
    remote.drive["manifest"] = data
    discovery.recover_predecessor(remote, tmp_path, {"inventory": str(inv),
        "inventory_sha256": fingerprint(inv)["sha256"], "chronological_manifest_folder": "evidence",
        "chronological_manifest_name": "2025-10-01.manifest.json"})
    evidence = read(tmp_path / "predecessor-candidate.json")
    assert evidence["predecessor_source"] == previous
    assert evidence["previous"]["sha256"] == digest


def test_agent37_real_box_signatures_and_explicit_scope(tmp_path, monkeypatch):
    from agent37_v2 import native
    path = tmp_path / "payload"
    path.write_bytes(b"fixture")
    digest = worker.sha1_file(path)
    auth, posts, purges = [], [], []

    class InstalledBox:
        def get_token(self, *, force_refresh=False):
            auth.append(force_refresh)
            return "existing-ccg-token"

        def get_file_info(self, file_id):
            return {"id": file_id, "name": "segment", "parent": {"id": "42"},
                    "size": 7, "sha1": digest}

        def upload_file(self, local_path, *, remote_name=None):
            pytest.fail("native upload has implicit parent")

        def get_signed_download_url(self, file_id):
            return "https://example.test/temporary"

        def delete_and_purge(self, file_id):
            purges.append(file_id)

    monkeypatch.setattr(native, "runtime_classes", lambda _: (object, InstalledBox))
    remote = native.create_remote(tmp_path, {"drive_folder": "drive", "box_folder": "42",
                                  "billing_reviewed": True, "max_micros_per_execute": 114})
    def response(req):
        assert req.headers["authorization"] == "Bearer existing-ccg-token"
        if req.method == "POST":
            assert b'"parent": {"id": "42"}' in req.read()
            posts.append(req.url.path)
            if len(posts) == 1:
                return httpx.Response(201, json={"entries": [{"id": "11"}]})
            return httpx.Response(409, json={"code": "item_name_in_use",
                                  "context_info": {"conflicts": {"id": "11"}}})
        if auth[-1] is False and len(posts) == 1:
            return httpx.Response(401)
        return httpx.Response(200, json={"id": "11", "name": "segment", "parent": {"id": "42"},
                                        "size": 7, "sha1": digest})

    remote.client.close()
    remote.client = httpx.Client(transport=httpx.MockTransport(response))
    try:
        assert remote.stage(path, "segment", 7, digest) == "11"
        assert True in auth
        assert remote.stage(path, "segment", 7, digest) == "11"
        remote.purge_staging("11", "segment", 7, digest)
        assert purges == ["11"]
        remote.box_folder = "0"
        with pytest.raises(Stop, match="BOX_STAGING_REQUIRES_DEDICATED_FOLDER"):
            remote.stage(path, "segment", 7, digest)
        remote.box_folder = "43"
        with pytest.raises(Stop, match="BOX_OBJECT_MISMATCH"):
            remote.purge_staging("11", "segment", 7, digest)
        assert purges == ["11"]
    finally:
        remote.close()


def test_memory_cgroup_v1_and_v2(tmp_path):
    from agent37_v2.state import memory_cgroup
    memory = tmp_path / "memory"
    memory.mkdir()
    (memory / "memory.usage_in_bytes").write_text("536870912")
    (memory / "memory.limit_in_bytes").write_text("4294967296")
    assert memory_cgroup(tmp_path) == (536870912, 4294967296, 1)
    (memory / "memory.limit_in_bytes").write_text("9223372036854771712")
    assert memory_cgroup(tmp_path) == (536870912, None, 1)
    (tmp_path / "memory.current").write_text("33554432")
    (tmp_path / "memory.max").write_text("max")
    assert memory_cgroup(tmp_path) == (33554432, None, 2)


def test_managed_diagnostic_one_read_and_reconcile(tmp_path, monkeypatch):
    from agent37_v2 import mcp_diagnostic
    before = {"calls": 90, "micros_spent": 10260}
    counter = tmp_path / "call_counter.json"
    save(counter, {"label": "composio", **before})
    (tmp_path / "FUTODDS_V2_SUSPENDED").touch()
    executed = []
    class Remote:
        folder, box_folder = "drive", "box"

        def action(self, tool, args):
            assert tool == "GOOGLEDRIVE_LIST_FILES"
            executed.append(args)
            budget(counter, 114)
            return {"files": []}

        def close(self):
            pass

    monkeypatch.setattr(mcp_diagnostic, "create_remote", lambda *_: Remote())
    config = {"diagnostic_approved": True}
    with pytest.raises(Stop, match="MCP_BASELINE_MISMATCH"):
        mcp_diagnostic.execute(tmp_path, config, {"calls": 89, "micros_spent": 10146})
    mcp_diagnostic.execute(tmp_path, config, before)
    with pytest.raises(Stop, match="MCP_CALL_COUNT_DISCREPANCY"):
        mcp_diagnostic.reconcile(tmp_path, {"calls": 92, "micros_spent": 10488})
    with pytest.raises(Stop, match="MCP_COST_DISCREPANCY"):
        mcp_diagnostic.reconcile(tmp_path, {"calls": 91, "micros_spent": 10488})
    mcp_diagnostic.reconcile(tmp_path, {"calls": 91, "micros_spent": 10374})
    assert read(tmp_path / "V2_2_MCP_DIAGNOSTIC.json")["status"] == "RECONCILED"
    with pytest.raises(Stop):
        mcp_diagnostic.execute(tmp_path, config, {"calls": 91, "micros_spent": 10374})
    assert len(executed) == 1
