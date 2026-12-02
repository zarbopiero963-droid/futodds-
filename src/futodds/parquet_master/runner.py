"""Autonomous archive runner: discover, lock, process, restore, certify, resume.

Production entry used by ``python -m futodds.parquet_master run``. Codex MASTER
folders are read-only unless the caller passed ``--authorize-takeover`` *and*
chose a production root; isolated E2E uses ``--isolated-root-folder-id``.
"""

from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from datetime import date, timedelta
from typing import Any, Callable

from futodds.parquet_master.checkpoint import (
    CheckpointStore,
    assert_positive_evidence,
    day_name,
    source_sort_key,
)
from futodds.parquet_master.config import (
    CODEX_CHECKPOINTS_FOLDER_ID,
    CODEX_LOSSLESS_FOLDER_ID,
    CODEX_RESERVED_FOLDER_IDS,
    CROSS_FILE_GATE,
    DRIVE_RESTORE_GATE,
    EXPLICIT_RECERTIFY_FILES,
    ORIGINAL_PARQUET_FOLDER_ID,
    RESERVED_CHECKPOINT_NAME,
    STANDARD_PACKAGE_MARKERS,
)
from futodds.parquet_master.drive import GoogleDriveStore, RemoteObject
from futodds.parquet_master.errors import (
    DriveError,
    FenceError,
    HandoverError,
    IsolatedModeError,
    ResourceSuspended,
    TakeoverRefused,
)
from futodds.parquet_master.startup import (
    authorized_startup_required,
    enforce_authorized_startup,
    resolve_successor_run_id,
)
from futodds.parquet_master.gates import run_cross_file_gate
from futodds.parquet_master.lock import MasterLock
from futodds.parquet_master.hashutil import sha256_file
from futodds.parquet_master.process import process_one
from futodds.parquet_master.promote import match_snapshot_paths
from futodds.parquet_master.workers import AdaptiveWorkerPool, file_sizes_from_paths


def no_predecessor_cross_file() -> dict[str, Any]:
    """Explicit PASS evidence when there is no previous certified day."""
    return {
        CROSS_FILE_GATE: True,
        "cross_file": {
            "reason": "NO_PREDECESSOR",
            "shared_event_ids": 0,
            "equal": True,
        },
    }


def attach_cross_file_gate(
    result: dict[str, Any],
    *,
    previous: dict[str, Any] | None,
) -> dict[str, Any]:
    """Mandatory CROSS_FILE_RECONSTRUCTION wiring before commit_day()."""
    if previous is None:
        result["cross_file"] = no_predecessor_cross_file()
        return result
    gate = run_cross_file_gate(
        Path(previous["source_path"]),
        previous["verified_match_paths"] if "verified_match_paths" in previous else
        match_snapshot_paths(previous["work_dir"], previous["source_file"]),
        Path(result["source_path"]),
        match_snapshot_paths(result["work_dir"], result["source_file"]),
    )
    result["cross_file"] = gate
    return result


def classify_from_remote_folder(name: str, children: list[RemoteObject]) -> dict[str, Any]:
    files = [c.name for c in children]
    return {"day": name, "files": files, "folder_id": None}


@dataclass
class RunConfig:
    store: GoogleDriveStore
    work_dir: Path
    originals_folder_id: str = ORIGINAL_PARQUET_FOLDER_ID
    isolated_root_folder_id: str | None = None
    authorize_takeover: bool = False
    resume: bool = True
    workers: int = 4
    selected_days: list[str] | None = None
    max_files: int | None = None
    heartbeat_sec: int = 60
    lease_seconds: int = 7200
    import_codex: bool = True
    codex_checkpoint: dict[str, Any] | None = None
    lossless_listing: list[dict[str, Any]] | None = None
    process_fn: Callable[..., dict[str, Any]] = process_one
    mode: str = "isolated"
    successor_run_id: str | None = None
    handover_path: str | Path | None = None
    handover_record: dict[str, Any] | None = None
    handover_ledger_path: str | Path | None = None
    receipt_folder_id: str | None = None
    authorized_objects: Any = None
    skip_scheduler_stop: bool = False


def discover_originals(store: GoogleDriveStore, folder_id: str) -> list[RemoteObject]:
    files = [
        o for o in store.backend.list_children(folder_id)
        if o.name.endswith(".parquet") and o.mime_type != "application/vnd.google-apps.folder"
    ]
    return sorted(files, key=lambda o: source_sort_key(o.name))


def read_only_codex_listing(store: GoogleDriveStore, folder_id: str = CODEX_LOSSLESS_FOLDER_ID) -> list[dict[str, Any]]:
    """READ-ONLY list of Codex LOSSLESS_PRODUCTS day folders. Never writes."""
    if folder_id not in CODEX_RESERVED_FOLDER_IDS and folder_id != CODEX_LOSSLESS_FOLDER_ID:
        # Still allow a fixture / isolated copy of a listing; never write.
        pass
    listing = []
    for child in store.backend.list_children(folder_id):
        if "folder" not in (child.mime_type or ""):
            continue
        files = [c.name for c in store.backend.list_children(child.file_id)]
        listing.append({"day": child.name, "files": files, "folder_id": child.file_id})
    return listing


class ArchiveRunner:
    """End-to-end autonomous pipeline with lock heartbeat and fence checks."""

    def __init__(self, config: RunConfig) -> None:
        self.cfg = config
        self.work_dir = Path(config.work_dir)
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.products_root = self.work_dir / "products"
        self.restore_dir = self.work_dir / "restore"
        self.originals_dir = self.work_dir / "originals"
        self.products_root.mkdir(exist_ok=True)
        self.restore_dir.mkdir(exist_ok=True)
        self.originals_dir.mkdir(exist_ok=True)
        ckpt_path = self.work_dir / RESERVED_CHECKPOINT_NAME
        self.checkpoint = CheckpointStore(
            ckpt_path,
            mode=config.mode,
            allow_reserved_name=bool(config.isolated_root_folder_id),
            store=config.store,
            folder_id=config.isolated_root_folder_id or config.store.root_folder_id,
        )
        folder_id = config.isolated_root_folder_id or config.store.root_folder_id
        bound = resolve_successor_run_id(config)
        if authorized_startup_required(config):
            if not bound:
                raise HandoverError(
                    "runner must use exactly the successor_run_id authorized in the "
                    "handover record; refusing to create a new run_id"
                )
            self.lock = MasterLock(
                store=config.store,
                folder_id=folder_id,
                mode=config.mode,
                lease_seconds=config.lease_seconds,
                run_id=bound,
            )
        else:
            self.lock = MasterLock(
                store=config.store,
                folder_id=folder_id,
                mode=config.mode,
                lease_seconds=config.lease_seconds,
            )
        if bound and self.lock.run_id != bound:
            raise HandoverError(
                f"MasterLock run_id {self.lock.run_id!r} is not the authorized "
                f"successor_run_id {bound!r}; refusing"
            )
        self._stop_heartbeat = threading.Event()
        self._heartbeat_thread: threading.Thread | None = None
        self.processed: list[dict[str, Any]] = []

    def _start_heartbeat(self) -> None:
        def _loop() -> None:
            while not self._stop_heartbeat.wait(self.cfg.heartbeat_sec):
                try:
                    self.lock.heartbeat()
                except Exception:
                    # The next fence check / commit will fail-closed.
                    return
        self._heartbeat_thread = threading.Thread(target=_loop, name="pm-lock-heartbeat", daemon=True)
        self._heartbeat_thread.start()

    def _stop(self) -> None:
        self._stop_heartbeat.set()
        if self._heartbeat_thread is not None:
            self._heartbeat_thread.join(timeout=5)

    def _hydrate_checkpoint_from_drive(self) -> None:
        """On --resume, load MASTER_CHECKPOINT.json from the isolated Drive root.

        A clean GitHub checkout has an empty work dir. Progress lives on Drive,
        so resume must not depend on a previous machine's local files.
        """
        if not self.cfg.resume or self.cfg.store is None:
            return
        folder_id = self.cfg.isolated_root_folder_id or self.cfg.store.root_folder_id
        if not folder_id:
            return
        matches = self.cfg.store.list_by_name(RESERVED_CHECKPOINT_NAME, folder_id)
        if len(matches) > 1:
            raise DriveError(
                f"duplicate {RESERVED_CHECKPOINT_NAME} in isolated root {folder_id}: "
                f"{[m.file_id for m in matches]}. Fail-closed."
            )
        if not matches:
            return
        dest = self.work_dir / RESERVED_CHECKPOINT_NAME
        dest.parent.mkdir(parents=True, exist_ok=True)
        self.cfg.store.download(matches[0].file_id, dest)
        self.checkpoint = CheckpointStore(
            dest,
            mode=self.cfg.mode,
            allow_reserved_name=bool(self.cfg.isolated_root_folder_id),
            store=self.cfg.store,
            folder_id=folder_id,
        )

    def _import_codex_if_needed(self) -> None:
        if not self.cfg.import_codex:
            return
        checkpoint = self.cfg.codex_checkpoint
        listing = self.cfg.lossless_listing
        if checkpoint is None:
            return
        self.checkpoint.import_codex_state(checkpoint, lossless_listing=listing)

    def _product_paths(self, result: dict[str, Any]) -> list[Path]:
        work = Path(result["work_dir"])
        norm = work / "warehouse" / "normalized"
        if not norm.exists():
            return []
        return sorted(p for p in norm.glob("*.parquet") if p.is_file())

    def _process_and_commit(self, source: Path, previous: dict[str, Any] | None) -> dict[str, Any]:
        day = source.stem
        day_work = self.work_dir / "work" / day
        result = self.cfg.process_fn(source, day_work, force=True)
        return self._commit_processed(result, previous)

    def _commit_processed(self, result: dict[str, Any], previous: dict[str, Any] | None) -> dict[str, Any]:
        # Fence first: a stale owner must not upload or publish anything.
        self.lock.assert_fence()
        token = self.lock.fencing_token
        run_id = self.lock.run_id
        if token is None:
            raise FenceError("commit refused: lock has no fencing_token")
        day = Path(result["source_file"]).stem
        products_folder = self.cfg.store.mkdir(f"products_{day}")
        product_paths = self._product_paths(result)
        restore = self.cfg.store.upload_and_verify_products(
            product_paths,
            folder_id=products_folder.file_id,
            restore_dir=self.restore_dir / day,
            run_id=run_id,
            fencing_token=int(token),
            lock_run_id=run_id,
            lock_fencing_token=int(token),
        )
        result["products"] = [
            {"name": p.name, "logical_name": p.name, "path": str(p)} for p in product_paths
        ]
        result["drive_restore"] = restore
        attach_cross_file_gate(result, previous=previous)
        assert_positive_evidence(result)
        self.checkpoint.commit_day(
            result,
            previous_required=previous["source_file"] if previous else None,
            fencing_token=int(token),
            run_id=run_id,
        )
        return result


    def _restore_isolated_predecessor(
        self, first_name: str, originals: list[RemoteObject]
    ) -> dict[str, Any] | None:
        """Rehydrate a committed predecessor instead of mislabeling a resume as day one."""
        first_date = date.fromisoformat(Path(first_name).stem)
        predecessor = f"{(first_date - timedelta(days=1)).isoformat()}.parquet"
        entries = [
            entry for entry in self.checkpoint.data.get("committed", [])
            if not entry.get("preserved") and entry.get("status") == "MASTER_PASS"
        ]
        if not entries:
            return None
        matched = [entry for entry in entries if entry.get("source_file") == predecessor]
        if len(matched) != 1:
            raise DriveError(f"cannot resume {first_name}: no unique certified predecessor {predecessor}")
        entry = matched[0]
        if entry.get(DRIVE_RESTORE_GATE) is not True:
            raise DriveError(f"cannot resume {first_name}: predecessor had no restore PASS")
        actual = [obj for obj in originals if obj.name == predecessor]
        if len(actual) != 1:
            raise DriveError(f"cannot resume {first_name}: original {predecessor} is not unambiguous")
        restored = self.restore_dir / "_predecessor" / Path(predecessor).stem
        restored.mkdir(parents=True, exist_ok=True)
        source = self.cfg.store.download(actual[0].file_id, restored / predecessor)
        if sha256_file(source) != entry.get("source_sha256"):
            raise DriveError(f"cannot resume {first_name}: predecessor source SHA-256 mismatch")
        items = (entry.get("drive_restore") or {}).get("products") or []
        products = [item for item in items if str(item.get("logical_name", "")).startswith("match_snapshots__")]
        if not products or len({item.get("logical_name") for item in products}) != len(products):
            raise DriveError(f"cannot resume {first_name}: predecessor snapshots absent or duplicated")
        paths = []
        for item in sorted(products, key=lambda x: x["logical_name"]):
            name = item["logical_name"]
            digest = item.get("local_sha256")
            if (
                Path(name).name != name or not name.endswith(".parquet")
                or not item.get("file_id") or not digest
                or item.get("remote_sha256") != digest or item.get(DRIVE_RESTORE_GATE) is not True
            ):
                raise DriveError(f"cannot resume {first_name}: predecessor receipt invalid")
            target = self.cfg.store.download(item["file_id"], restored / name)
            if target.stat().st_size != item.get("bytes") or sha256_file(target) != digest:
                raise DriveError(f"cannot resume {first_name}: predecessor product SHA-256 mismatch")
            paths.append(target)
        return dict(source_file=predecessor, source_path=source, verified_match_paths=paths)

    def run(self) -> dict[str, Any]:
        cfg = self.cfg
        if cfg.isolated_root_folder_id and cfg.isolated_root_folder_id in CODEX_RESERVED_FOLDER_IDS:
            raise IsolatedModeError("isolated root cannot be a Codex MASTER folder")
        if cfg.authorize_takeover and cfg.mode == "isolated" and not cfg.isolated_root_folder_id:
            raise IsolatedModeError("refusing unauthorized Codex takeover")
        folder_id = cfg.isolated_root_folder_id or cfg.store.root_folder_id
        if authorized_startup_required(cfg):
            # Verify handover, bind run_id, require scheduler stop, and
            # consume the nonce receipt BEFORE lock.acquire or any other write.
            started = enforce_authorized_startup(
                cfg.store, cfg, folder_id=folder_id, work_dir=self.work_dir
            )
            if self.lock.run_id != started.successor_run_id:
                raise HandoverError(
                    f"MasterLock run_id {self.lock.run_id!r} is not the authorized "
                    f"successor_run_id {started.successor_run_id!r}; refusing"
                )
            self.startup = started
        else:
            self.startup = None
        self._hydrate_checkpoint_from_drive()
        self._import_codex_if_needed()
        all_originals = discover_originals(cfg.store, cfg.originals_folder_id)
        originals = all_originals
        if cfg.selected_days:
            wanted = {day_name(d) for d in cfg.selected_days}
            originals = [o for o in originals if o.name in wanted]
        # Autonomous discovery of the full 437-file archive (or the requested slice).
        def _isolated_master_pass(name: str) -> bool:
            """True only if THIS isolated checkpoint already recorded a fresh MASTER_PASS."""
            for e in self.checkpoint.data.get("committed", []):
                if day_name(e.get("source_file")) != name:
                    continue
                if e.get("status") == "MASTER_PASS" and not e.get("preserved"):
                    return True
            return False

        if cfg.selected_days and cfg.mode == "isolated":
            # Isolated E2E / explicit day window recertifies even Codex-preserved
            # days into the isolated root. They are not skipped unless this
            # isolated run already committed them.
            queue = [o for o in originals if not _isolated_master_pass(o.name)]
        else:
            queue = [o for o in originals if not self.checkpoint.should_skip(o.name)]
        # Explicit recertification of 2025-09-16 first when present.
        def _prio(obj: RemoteObject) -> tuple[int, str]:
            name = obj.name
            if name in EXPLICIT_RECERTIFY_FILES or name in self.checkpoint.recertify_queue():
                return (0, source_sort_key(name))
            return (1, source_sort_key(name))
        queue = sorted(queue, key=_prio)
        if cfg.max_files is not None:
            queue = queue[: int(cfg.max_files)]

        acquired = self.lock.acquire(
            authorize_takeover=cfg.authorize_takeover,
            target_file=queue[0].name if queue else None,
            master_pass_files_before=len(self.checkpoint.preserved_standard_files()),
        )
        self._start_heartbeat()
        committed: list[str] = []
        errors: list[dict[str, Any]] = []
        previous: dict[str, Any] | None = None
        try:
            if queue and cfg.mode == "isolated" and cfg.selected_days:
                previous = self._restore_isolated_predecessor(queue[0].name, all_originals)
            with AdaptiveWorkerPool(
                self.cfg.process_fn, requested=cfg.workers, work_dir=self.work_dir
            ) as _pool:
                # The heavy CPU work is inside process_fn; we still consult the
                # pool planner (and may suspend) before each file.
                for i, remote in enumerate(queue):
                    sizes = [remote.size]
                    plan = _pool.wait_for_capacity(sizes)
                    dest = self.originals_dir / remote.name
                    if not dest.exists() or dest.stat().st_size != remote.size:
                        cfg.store.download(remote.file_id, dest)
                    # Real pool execution (not just the planner): process_one
                    # runs in the AdaptiveWorkerPool process. Commit stays
                    # on this thread so cross-file + fence stay chronological.
                    day_work = self.work_dir / "work" / dest.stem
                    proc_fut = _pool.submit(dest, day_work, True, file_sizes=sizes)
                    processed = proc_fut.result()
                    result = self._commit_processed(processed, previous)
                    committed.append(result["source_file"])
                    previous = result
                    self.processed.append(result)
                    # Optional prefetch of the next original overlapping CPU/upload.
                    if i + 1 < len(queue):
                        nxt = queue[i + 1]
                        nxt_dest = self.originals_dir / nxt.name
                        if not nxt_dest.exists():
                            try:
                                cfg.store.download(nxt.file_id, nxt_dest)
                            except Exception:
                                pass
        except ResourceSuspended as exc:
            errors.append({"reason": "suspended", "error": str(exc)})
        except Exception as exc:
            errors.append({"reason": "failed", "error": str(exc)})
            raise
        finally:
            self._stop()
            try:
                self.lock.release()
            except Exception:
                pass
        return {
            "committed": committed,
            "resume_from": self.checkpoint.next_resume_file(),
            "checkpoint": str(self.checkpoint.path),
            "lock_run_id": self.lock.run_id,
            "successor_run_id": self.lock.run_id,
            "authorized_startup": None if self.startup is None else {
                "resumed": self.startup.resumed,
                "successor_run_id": self.startup.successor_run_id,
                "receipt_name": (self.startup.receipt or {}).get("receipt_name"),
            },
            "fencing_token": self.lock.fencing_token,
            "errors": errors,
            "recertify_queue": self.checkpoint.recertify_queue(),
            "preserved_codex_days": self.checkpoint.preserved_standard_files(),
            "plan": plan.to_dict() if "plan" in locals() else None,
        }
