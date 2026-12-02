"""Adversarial tests: immutable products, conditional manifests, handover, weak backends."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from futodds.parquet_master.drive import GoogleDriveStore, InMemoryDriveBackend, ConnectorBridgeBackend
from futodds.parquet_master.errors import DriveError, FenceError, HandoverError, IsolatedModeError, TakeoverRefused
from futodds.parquet_master.handover import (
    CHECKSUMS_KEY,
    HANDOVER_SCHEMA,
    HANDOVER_SCHEMA_V1,
    AuthorizedHandoverObjects,
    ConsumedNonceLedger,
    build_integrity_checksums,
    consume_handover,
    issue_handover_record,
    official_authorized_objects,
    pin_isolated_authorized_objects,
    verify_handover,
    verify_handover_live,
)
from futodds.parquet_master.lock import MasterLock, make_run_id
from futodds.parquet_master.manifest import content_addressed_name, elect_by_created_time_id


def _store(root="iso-root"):
    backend = InMemoryDriveBackend(root)
    return GoogleDriveStore(backend, root_folder_id=root, isolated=True), backend


def _product(path: Path, data: bytes) -> Path:
    path.write_bytes(data)
    return path


def test_upload_refuses_overwrite_flag(tmp_path: Path):
    store, _ = _store()
    p = _product(tmp_path / "a.parquet", b"AAAA")
    with pytest.raises(DriveError, match="refuses overwrite=True"):
        store.upload(p, overwrite=True)


def test_content_addressed_create_only_never_clobbers_previous_owner(tmp_path: Path):
    store, backend = _store()
    folder = store.mkdir("products")
    src = _product(tmp_path / "odds.parquet", b"CERTIFIED")
    ev1 = store.upload_and_verify(
        src, folder_id=folder.file_id, restore_dir=tmp_path / "r1", run_id="owner-1:h:b"
    )
    first_id = ev1["file_id"]
    first_name = ev1["name"]
    assert "sha256_" in first_name and "run_owner-1" in first_name
    # Previous owner tries a late overwrite of the same file id.
    with pytest.raises(DriveError, match="refuses overwrite=True"):
        store.upload(src, name=first_name, folder_id=folder.file_id, overwrite=True)
    # Re-upload as a stale owner with a different run_id creates a NEW file.
    ev2 = store.upload_and_verify(
        src, folder_id=folder.file_id, restore_dir=tmp_path / "r2", run_id="stale-owner:h:b"
    )
    assert ev2["file_id"] != first_id
    # Original bytes are untouched.
    dest = tmp_path / "check.parquet"
    store.download(first_id, dest)
    assert dest.read_bytes() == b"CERTIFIED"
    # There are two distinct content-addressed objects, not an overwrite.
    kids = [c for c in store.list_folder(folder.file_id) if "sha256_" in c.name]
    assert len(kids) == 2


def test_stale_listing_post_create_election_fail_closed():
    """An earlier same-generation ticket hidden by a stale list must still win
    once a later re-list reveals it; the later writer fails closed."""
    store, backend = _store("stale-root")
    earlier = store.create_exclusive_json(
        {"run_id": "earlier:h:b", "issued_at": "1970-01-01T00:00:00Z"},
        "MASTER_LOCK_ACQUIRE__earlier:h:b.json",
        folder_id=store.root_folder_id,
    )
    # Omit the earlier ticket for the first few lists (inspect + early election),
    # then reveal it so the post-create / post-write re-list fail-closes.
    backend.stale_omit_ids = {earlier.file_id}
    backend.stale_omit_calls = 4
    later = MasterLock(
        store=store, folder_id=store.root_folder_id, mode="isolated",
        run_id="later:h:b", ticket_settle_sec=0.0, ticket_list_attempts=2,
    )
    with pytest.raises(TakeoverRefused, match="ticket election|post-write re-list|post-create"):
        later.acquire()
    # The earlier ticket is the elected one; no unambiguous later ownership.
    view = later.inspect()
    assert (not view.exists) or (view.run_id != "later:h:b") or (not view.active_non_expired)


def test_equal_tokens_different_run_ids_are_rejected(tmp_path: Path):
    store, backend = _store()
    folder = store.mkdir("products")
    src = _product(tmp_path / "odds.parquet", b"XXXX")
    ev = store.upload_and_verify_products(
        [src], folder_id=folder.file_id, restore_dir=tmp_path / "r",
        run_id="run-A:h:b", fencing_token=3,
    )
    # Inject a second manifest with the same token but a different run_id.
    payload = dict(ev["manifest"]["payload"])
    payload["run_id"] = "run-B:h:b"
    store.create_exclusive_json(payload, "PRODUCTS_MANIFEST__token_3__run_run-B.h.b__sha256_deadbeefdeadbeef.json", folder_id=folder.file_id)
    with pytest.raises(FenceError, match="different run_ids"):
        store.elect_products_manifest(folder.file_id)


def test_interrupted_manifest_publish_is_deterministic(tmp_path: Path):
    store, _ = _store()
    folder = store.mkdir("products")
    src = _product(tmp_path / "odds.parquet", b"YYYY")
    ev = store.upload_and_verify_products(
        [src], folder_id=folder.file_id, restore_dir=tmp_path / "r1",
        run_id="run-A:h:b", fencing_token=1,
    )
    first_id = ev["manifest"]["file_id"]
    # A second publish at the same token + run_id (retry after interrupt) is
    # allowed only if it elects deterministically; the earliest created wins
    # and the later publisher must fail closed.
    with pytest.raises(FenceError, match="lost the election|equal fencing_token|prior manifest"):
        store.publish_products_manifest(
            ev["products"],
            folder_id=folder.file_id,
            fencing_token=1,
            run_id="run-A:h:b",
            expected_prior_token=None,  # pretends the first publish was not visible
        )
    # Readers still elect the first complete manifest.
    obj, payload = store.elect_products_manifest(folder.file_id, lock_run_id="run-A:h:b", lock_fencing_token=1)
    assert obj.file_id == first_id
    assert payload["run_id"] == "run-A:h:b"


def test_stale_token_cannot_publish_manifest(tmp_path: Path):
    store, _ = _store()
    folder = store.mkdir("products")
    src = _product(tmp_path / "odds.parquet", b"ZZZZ")
    ev = store.upload_and_verify_products(
        [src], folder_id=folder.file_id, restore_dir=tmp_path / "r1",
        run_id="live:h:b", fencing_token=2,
    )
    with pytest.raises(FenceError, match="stale owner cannot publish manifest"):
        store.publish_products_manifest(
            ev["products"],
            folder_id=folder.file_id,
            fencing_token=1,
            run_id="stale:h:b",
            expected_prior_token=2,
            expected_prior_id=ev["manifest"]["file_id"],
        )


def test_duplicate_name_create_elects_and_loser_fails_closed(tmp_path: Path):
    store, backend = _store()
    folder = store.mkdir("tickets")
    a = _product(tmp_path / "t.json", b'{"n":1}')
    first = store.create_exclusive_file(a, "SAME_NAME.json", folder_id=folder.file_id)
    b = _product(tmp_path / "t2.json", b'{"n":2}')
    with pytest.raises(DriveError, match="lost post-create election"):
        store.create_exclusive_file(b, "SAME_NAME.json", folder_id=folder.file_id)
    # Both files exist (Drive-faithful); election is deterministic.
    peers = [c for c in store.list_folder(folder.file_id) if c.name == "SAME_NAME.json"]
    assert len(peers) == 2
    winner = elect_by_created_time_id(peers)
    assert winner.file_id == first.file_id


def test_connector_backend_refused_in_production_without_handover(tmp_path: Path):
    spool = tmp_path / "spool"
    backend = ConnectorBridgeBackend(spool)
    with pytest.raises(IsolatedModeError, match="handover"):
        GoogleDriveStore(backend, root_folder_id="prod-root", isolated=False)
    # Isolated is allowed.
    store = GoogleDriveStore(backend, root_folder_id="iso-root", isolated=True)
    assert store.isolated is True


def test_inmemory_backend_refused_in_production_without_handover():
    backend = InMemoryDriveBackend("prod")
    with pytest.raises(IsolatedModeError, match="handover"):
        GoogleDriveStore(backend, root_folder_id="prod", isolated=False)


def _ledger(tmp_path: Path) -> ConsumedNonceLedger:
    return ConsumedNonceLedger(tmp_path / "handover-ledger.json")


def _live_pair(store, tmp_path: Path, *, exec_id="EXEC-1", sha_payload=None):
    folder = store.mkdir("official-sim")
    lock = {
        "status": "RELEASED",
        "owner": "CODEX_FUTODDS_MASTER",
        "execution_id": exec_id,
        "released_at": "2026-11-30T18:24:10Z",
        "run_id": "codex:h:b",
    }
    ckpt = {
        "schema": "PARQUET_MASTER_CHECKPOINT_V1",
        "last_master_pass": "2025-09-28.parquet",
        "master_pass_files": 13,
        "payload": sha_payload or "final",
    }
    lock_obj = store.upload_json(lock, "MASTER_LOCK.json", folder_id=folder.file_id)
    ckpt_obj = store.upload_json(ckpt, "MASTER_CHECKPOINT.json", folder_id=folder.file_id)
    sha = __import__("hashlib").sha256(store.read_bytes(ckpt_obj.file_id)).hexdigest()
    rec = issue_handover_record(
        official_lock=lock,
        official_lock_file_id=lock_obj.file_id,
        official_checkpoint=ckpt,
        official_checkpoint_file_id=ckpt_obj.file_id,
        official_checkpoint_sha256=sha,
        codex_run_id="codex:h:b",
        successor_run_id="grok-successor:h:b",
        successor_holder="GROK_PARQUET_MASTER",
        issued_at="2026-11-30T19:00:00Z",
        expires_at="2026-11-30T21:00:00Z",
    )
    receipts = store.mkdir("handover-receipts")
    authorized = pin_isolated_authorized_objects(
        store, folder.file_id,
        lock_file_id=lock_obj.file_id,
        checkpoint_file_id=ckpt_obj.file_id,
    )
    return rec, lock_obj, ckpt_obj, sha, folder, authorized, receipts


def _vk(store, authorized, receipts, ledger, *, now=None, successor="grok-successor:h:b"):
    d = dict(
        authorized=authorized,
        successor_run_id=successor,
        ledger=ledger,
        receipt_store=store,
        receipt_folder_id=receipts.file_id,
    )
    if now is not None:
        d["now"] = now
    return d


def test_handover_requires_live_lock_and_checkpoint(tmp_path: Path):
    rec_stub = {"schema": HANDOVER_SCHEMA, "official_lock_file_id": "x", "official_checkpoint_file_id": "y"}
    with pytest.raises(HandoverError, match="allowlist|mandatory|missing store"):
        verify_handover(rec_stub)
    store, _ = _store()
    rec, lock_obj, ckpt_obj, sha, folder, authorized, receipts = _live_pair(store, tmp_path)
    ledger = _ledger(tmp_path)
    from datetime import datetime, timezone
    now = datetime(2026, 11, 30, 19, 30, tzinfo=timezone.utc)
    ok = verify_handover_live(rec, store, **_vk(store, authorized, receipts, ledger, now=now))
    assert ok["_verified"] is True
    assert ok["_not_an_authenticated_signature"] is True
    assert "signature" not in rec[CHECKSUMS_KEY]["kind"] or "not_a_signature" in rec[CHECKSUMS_KEY]["kind"]
    with pytest.raises(HandoverError, match="checkpoint SHA-256"):
        verify_handover(
            rec,
            official_lock={"status": "RELEASED", "execution_id": rec["official_lock_execution_id"]},
            official_checkpoint_sha256="b" * 64,
            successor_run_id="grok-successor:h:b",
            ledger=ledger,
            now=now,
            authorized=authorized,
            receipt_store=store,
            receipt_folder_id=receipts.file_id,
        )
    with pytest.raises(HandoverError, match="not RELEASED"):
        verify_handover(
            rec,
            official_lock={"status": "ACTIVE", "execution_id": rec["official_lock_execution_id"]},
            official_checkpoint_sha256=sha,
            successor_run_id="grok-successor:h:b",
            ledger=ledger,
            now=now,
            authorized=authorized,
            receipt_store=store,
            receipt_folder_id=receipts.file_id,
        )


def test_handover_refuses_unavailable_live_state(tmp_path: Path):
    store, _ = _store()
    rec, lock_obj, ckpt_obj, sha, folder, authorized, receipts = _live_pair(store, tmp_path)
    ledger = _ledger(tmp_path)

    class Dead:
        def read_bytes(self, file_id: str) -> bytes:
            raise RuntimeError("network down")

    with pytest.raises(HandoverError, match="mandatory and unavailable"):
        verify_handover_live(rec, Dead(), **_vk(store, authorized, receipts, ledger))


def test_integrity_checksums_are_not_signatures(tmp_path: Path):
    """Anyone who knows the payload and run_ids can recompute the checksums."""
    store, _ = _store()
    rec, lock_obj, ckpt_obj, sha, folder, authorized, receipts = _live_pair(store, tmp_path)
    recomputed = build_integrity_checksums(rec)
    assert recomputed["codex"] == rec[CHECKSUMS_KEY]["codex"]
    assert recomputed["kind"] == "sha256_integrity_checksum_not_a_signature"
    # Legacy attestations field is rejected, not treated as a signature.
    rec_legacy = dict(rec)
    rec_legacy["attestations"] = rec[CHECKSUMS_KEY]
    rec_legacy.pop(CHECKSUMS_KEY)
    ledger = _ledger(tmp_path)
    from datetime import datetime, timezone
    now = datetime(2026, 11, 30, 19, 30, tzinfo=timezone.utc)
    with pytest.raises(HandoverError, match="not authenticated signatures"):
        verify_handover_live(rec_legacy, store, **_vk(store, authorized, receipts, ledger, now=now))


def test_handover_nonce_expiry_run_id_and_single_use(tmp_path: Path):
    from datetime import datetime, timezone

    store, _ = _store()
    rec, lock_obj, ckpt_obj, sha, folder, authorized, receipts = _live_pair(store, tmp_path)
    ledger = _ledger(tmp_path)
    now = datetime(2026, 11, 30, 19, 30, tzinfo=timezone.utc)
    verify_handover_live(rec, store, **_vk(store, authorized, receipts, ledger, now=now))
    with pytest.raises(HandoverError, match="another run_id"):
        verify_handover_live(rec, store, **_vk(store, authorized, receipts, ledger, now=now, successor="someone-else:h:b"))
    with pytest.raises(HandoverError, match="expired"):
        verify_handover_live(
            rec, store, **_vk(store, authorized, receipts, ledger,
                              now=datetime(2026, 11, 30, 22, 0, tzinfo=timezone.utc)),
        )
    v1 = dict(rec)
    v1["schema"] = HANDOVER_SCHEMA_V1
    with pytest.raises(HandoverError, match="V1"):
        verify_handover_live(v1, store, **_vk(store, authorized, receipts, ledger, now=now))
    consume_handover(rec, ledger, receipt_store=store, receipt_folder_id=receipts.file_id)
    with pytest.raises(HandoverError, match="receipt|already consumed"):
        verify_handover_live(rec, store, **_vk(store, authorized, receipts, ledger, now=now))
    with pytest.raises(HandoverError, match="receipt|already consumed"):
        consume_handover(rec, ledger, receipt_store=store, receipt_folder_id=receipts.file_id)


def test_source_has_no_production_overwrite_true():
    """Guardrail: production Drive upload paths must not pass overwrite=True."""
    root = Path(__file__).resolve().parents[2] / "src" / "futodds" / "parquet_master"
    offenders = []
    for path in root.glob("*.py"):
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "overwrite=True" in line and "refuses overwrite=True" not in line and line.strip()[:1] != "#":
                offenders.append(f"{path.name}:{i}:{line.strip()}")
    assert offenders == []



def test_fresh_empty_environment_refuses_replay(tmp_path: Path):
    """Replay must be refused from a brand-new process with an empty local ledger."""
    from datetime import datetime, timezone

    backend = InMemoryDriveBackend("shared-receipts")
    env_a = GoogleDriveStore(backend, root_folder_id="shared-root", isolated=True)
    rec, lock_obj, ckpt_obj, sha, folder, authorized, receipts = _live_pair(env_a, tmp_path)
    now = datetime(2026, 11, 30, 19, 30, tzinfo=timezone.utc)
    ledger_a = ConsumedNonceLedger(tmp_path / "env-a-ledger.json")
    verify_handover_live(rec, env_a, **_vk(env_a, authorized, receipts, ledger_a, now=now))
    consume_handover(rec, ledger_a, receipt_store=env_a, receipt_folder_id=receipts.file_id)

    env_b = GoogleDriveStore(backend, root_folder_id="shared-root", isolated=True)
    ledger_b = ConsumedNonceLedger(tmp_path / "env-b-empty-ledger.json")
    assert ledger_b._read().get("consumed") == {}
    with pytest.raises(HandoverError, match="receipt|already consumed|refusing reuse"):
        verify_handover_live(rec, env_b, **_vk(env_b, authorized, receipts, ledger_b, now=now))


def test_handover_refuses_file_ids_not_on_trusted_allowlist(tmp_path: Path):
    from datetime import datetime, timezone

    store, _ = _store("allow-root")
    rec, lock_obj, ckpt_obj, sha, folder, authorized, receipts = _live_pair(store, tmp_path)
    ledger = _ledger(tmp_path)
    now = datetime(2026, 11, 30, 19, 30, tzinfo=timezone.utc)
    verify_handover_live(rec, store, **_vk(store, authorized, receipts, ledger, now=now))
    official = official_authorized_objects()
    assert official.source == "official_trusted_config"
    assert official.lock_file_id != rec["official_lock_file_id"]
    with pytest.raises(HandoverError, match="authorized official object"):
        verify_handover_live(rec, store, **_vk(store, official, receipts, ledger, now=now))
