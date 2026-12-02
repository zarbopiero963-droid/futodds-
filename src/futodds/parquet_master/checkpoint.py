"""Atomic MASTER checkpoint with mandatory positive evidence and Codex import.

``commit_day()`` records ``MASTER_PASS`` only when every applicable intra-file
gate, ``CROSS_FILE_RECONSTRUCTION_PASS`` and ``DRIVE_RESTORE_PASS`` (with
per-product remote SHA-256 evidence) are explicitly present and True.
Missing or ``None`` values raise ``EvidenceError`` (fail-closed).

Codex history is imported dynamically from the live checkpoint + LOSSLESS
manifest. Genuinely certified standard days are preserved verbatim.
``2025-09-16.parquet`` (PARTIAL / reference-only) is always queued for
full recertification. Dates before 2025-09-27 are *not* blindly skipped.
"""

from __future__ import annotations

import copy
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from futodds.parquet_master.atomic import atomic_write_json, read_json
from futodds.parquet_master.config import (
    CROSS_FILE_GATE,
    DRIVE_RESTORE_GATE,
    EXPLICIT_RECERTIFY_FILES,
    INTRA_GATES,
    RESERVED_CHECKPOINT_NAME,
    STANDARD_PACKAGE_MARKERS,
)
from futodds.parquet_master.errors import CheckpointError, EvidenceError, FenceError, IsolatedModeError

CHECKPOINT_SCHEMA = "PARQUET_MASTER_CHECKPOINT_V1"
DEFAULT_RESUME_FROM = "2025-09-27.parquet"
DEFAULT_CERTIFIED_BEFORE = 11
LAST_CODEX_CERTIFIED_DAY = "2025-09-26"


def _utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def looks_like_production_checkpoint(path: Path) -> bool:
    """Reserved production name is treated as Codex MASTER when no isolated root is set."""
    if path.name == RESERVED_CHECKPOINT_NAME:
        return True
    lowered = str(path).replace("\\", "/").lower()
    return "lossless_products" in lowered


def source_sort_key(name: str) -> str:
    return Path(name).name


def day_name(value: str) -> str:
    name = Path(value).name
    if not name.endswith(".parquet"):
        name = f"{name}.parquet"
    return name


def _as_bool(value: Any) -> bool | None:
    if value is True:
        return True
    if value is False:
        return False
    return None


def classify_lossless_day(day: str, files: list[str], *, checkpoint: dict[str, Any] | None = None) -> str:
    """Return STANDARD_MASTER_PASS, PARTIAL, IN_PROGRESS or MISSING."""
    name = day_name(day)
    stem = Path(name).stem
    if name in EXPLICIT_RECERTIFY_FILES:
        return "PARTIAL"
    markers_ok = all(any(f.startswith(m) or m.rstrip("_") in f for f in files) for m in STANDARD_PACKAGE_MARKERS)
    last = (checkpoint or {}).get("last_master_pass")
    last_key = source_sort_key(last) if last else ""
    if markers_ok and last and source_sort_key(name) <= source_sort_key(last):
        return "STANDARD_MASTER_PASS"
    if markers_ok and last and source_sort_key(name) > source_sort_key(last):
        return "IN_PROGRESS"
    if markers_ok and not last:
        # Products exist but we cannot confirm the official checkpoint advanced.
        return "IN_PROGRESS"
    if files:
        return "PARTIAL"
    return "MISSING"


def assert_positive_evidence(result: dict[str, Any]) -> dict[str, Any]:
    """Fail-closed: every mandatory gate/restore field must be present and True."""
    source_file = day_name(result.get("source_file") or "unknown.parquet")
    cert = result.get("certification") or {}
    gates = cert.get("gates") or result.get("gates") or {}
    missing_intra = []
    false_intra = []
    for name in INTRA_GATES:
        val = _as_bool(gates.get(name))
        if val is None:
            missing_intra.append(name)
        elif val is False:
            false_intra.append(name)
    if missing_intra:
        raise EvidenceError(
            f"{source_file}: cannot record MASTER_PASS; intra-file gates missing or None: {missing_intra}"
        )
    if false_intra:
        raise EvidenceError(
            f"{source_file}: cannot record MASTER_PASS; intra-file gates failed: {false_intra}"
        )

    cross = result.get("cross_file") or {}
    cross_val = _as_bool(cross.get(CROSS_FILE_GATE) if isinstance(cross, dict) else None)
    if cross_val is None and isinstance(result.get(CROSS_FILE_GATE), bool):
        cross_val = result.get(CROSS_FILE_GATE)
    if cross_val is None:
        raise EvidenceError(
            f"{source_file}: {CROSS_FILE_GATE} is missing or None; MASTER_PASS is refuse-closed"
        )
    if cross_val is not True:
        raise EvidenceError(f"{source_file}: {CROSS_FILE_GATE} is not True")

    restore = result.get("drive_restore") or {}
    restore_val = _as_bool(restore.get(DRIVE_RESTORE_GATE) if isinstance(restore, dict) else None)
    if restore_val is None:
        raise EvidenceError(
            f"{source_file}: {DRIVE_RESTORE_GATE} is missing or None; MASTER_PASS is refuse-closed"
        )
    if restore_val is not True:
        raise EvidenceError(f"{source_file}: {DRIVE_RESTORE_GATE} is not True")
    products = restore.get("products") if isinstance(restore, dict) else None
    if not products:
        raise EvidenceError(
            f"{source_file}: {DRIVE_RESTORE_GATE} requires per-product remote SHA-256 evidence "
            "for every uploaded product"
        )
    expected_names = [p.get("name") if isinstance(p, dict) else Path(str(p)).name for p in (result.get("products") or [])]
    if expected_names:
        got = set()
        for p in products:
            if not isinstance(p, dict):
                continue
            got.add(p.get("name"))
            if p.get("logical_name"):
                got.add(p.get("logical_name"))
        missing = [n for n in expected_names if n not in got]
        if missing:
            raise EvidenceError(
                f"{source_file}: SHA-256 restore evidence missing for products: {missing}"
            )
    bad = []
    for item in products:
        if not isinstance(item, dict):
            bad.append("<non-object>")
            continue
        ok = _as_bool(item.get("DRIVE_RESTORE_PASS") if "DRIVE_RESTORE_PASS" in item else item.get("pass"))
        if ok is not True or not item.get("local_sha256") or not item.get("remote_sha256"):
            bad.append(item.get("name") or "<unnamed>")
        elif item["local_sha256"] != item["remote_sha256"]:
            bad.append(item.get("name") or "<unnamed>")
    if bad:
        raise EvidenceError(
            f"{source_file}: per-product SHA-256 restore failed or incomplete for: {bad}"
        )
    return {
        "intra_gates": {g: True for g in INTRA_GATES},
        CROSS_FILE_GATE: True,
        DRIVE_RESTORE_GATE: True,
        "n_products_verified": len(products),
    }


class CheckpointStore:
    """Atomic JSON ledger of certified days, Codex import and the next work item."""

    def __init__(
        self,
        path: str | Path,
        *,
        mode: str = "isolated",
        resume_from: str | None = None,
        certified_before: int = DEFAULT_CERTIFIED_BEFORE,
        allow_reserved_name: bool = False,
        store=None,
        folder_id: str | None = None,
    ) -> None:
        self.path = Path(path)
        self.mode = mode
        self.default_resume_from = resume_from
        self.certified_before = int(certified_before)
        self.allow_reserved_name = allow_reserved_name
        self.store = store
        self.folder_id = folder_id
        if self.path.exists():
            self._data = read_json(self.path)
            if not isinstance(self._data, dict):
                raise CheckpointError(f"unreadable checkpoint at {self.path}")
        else:
            self._data = self._empty()

    def _empty(self) -> dict[str, Any]:
        return {
            "schema": CHECKPOINT_SCHEMA,
            "created_at": _utc(),
            "updated_at": _utc(),
            "mode": self.mode,
            "codex_certified_days_preserved": 0,
            "codex_checkpoint_verbatim": None,
            "recertify_queue": list(EXPLICIT_RECERTIFY_FILES),
            "in_progress_codex_days": [],
            "resume_from": self.default_resume_from,
            "committed": [],
            "blocked": [],
            "status": "READY",
        }

    @property
    def data(self) -> dict[str, Any]:
        return self._data

    def committed_files(self) -> list[str]:
        return [day_name(e["source_file"]) for e in self._data.get("committed", [])]

    def recertify_queue(self) -> list[str]:
        return [day_name(x) for x in self._data.get("recertify_queue") or []]

    def preserved_standard_files(self) -> list[str]:
        return [
            day_name(e["source_file"])
            for e in self._data.get("committed", [])
            if e.get("preserved") and e.get("kind") == "STANDARD_MASTER_PASS"
        ]

    def next_work_file(self, discovered: list[str] | None = None) -> str | None:
        """Earliest discovered file that is not already standard-committed."""
        if discovered:
            ordered = sorted((day_name(x) for x in discovered), key=source_sort_key)
        else:
            # Fall back to queued recertifications then calendar successor.
            queued = [q for q in self.recertify_queue() if not self.should_skip(q)]
            if queued:
                return sorted(queued, key=source_sort_key)[0]
            committed = [c for c in self.committed_files() if source_sort_key(c) >= "2025-09-27.parquet" or True]
            if not committed:
                return self._data.get("resume_from") or DEFAULT_RESUME_FROM
            last = max(committed, key=source_sort_key)
            try:
                y, m, d = (int(p) for p in Path(last).stem.split("-"))
                return f"{(date(y, m, d) + timedelta(days=1)).isoformat()}.parquet"
            except ValueError:
                return DEFAULT_RESUME_FROM
        for name in ordered:
            if not self.should_skip(name):
                return name
        return None

    def next_resume_file(self) -> str:
        nxt = self.next_work_file()
        return nxt or (self._data.get("resume_from") or DEFAULT_RESUME_FROM)

    def should_skip(self, source_file: str) -> bool:
        """Skip only genuinely committed standard days, never a recertify target."""
        name = day_name(source_file)
        if name in self.recertify_queue() and name not in self.committed_files():
            return False
        if name in self.committed_files():
            # A preserved PARTIAL entry should not skip recertification.
            for e in self._data.get("committed", []):
                if day_name(e["source_file"]) == name:
                    if e.get("kind") == "PARTIAL" or e.get("status") == "QUEUED_RECERTIFICATION":
                        return False
                    return True
        return False

    def _guard_write(self) -> None:
        if self.mode == "isolated" and looks_like_production_checkpoint(self.path) and not self.allow_reserved_name:
            raise IsolatedModeError(
                f"isolated mode refuses to write production checkpoint {self.path}"
            )

    def persist(
        self,
        *,
        fencing_token: int | None = None,
        run_id: str | None = None,
        expected_etag: str | None = None,
    ) -> None:
        """Write the checkpoint locally and, if a Drive store is attached, with If-Match CAS.

        A remote checkpoint whose stored ``fencing_token`` is greater than the
        writer's token is rejected at the write itself (not only by a pre-check).
        """
        self._guard_write()
        self._data["updated_at"] = _utc()
        self._data["resume_from"] = self.next_resume_file()
        if fencing_token is not None:
            self._data["fencing_token"] = int(fencing_token)
            if run_id:
                self._data["run_id"] = run_id
        atomic_write_json(self.path, self._data)
        if self.store is None:
            return
        existing = self.store.require_unique(self.path.name, self.folder_id)
        writer = fencing_token if fencing_token is not None else self._data.get("fencing_token")
        if writer is None:
            raise FenceError("checkpoint persist on Drive requires a fencing_token at the write itself")
        if existing:
            remote = self.store.read_json(existing.file_id)
            stored = remote.get("fencing_token")
            if stored is not None and int(stored) > int(writer):
                raise FenceError(
                    f"stale owner cannot persist checkpoint: stored fencing_token {stored} > writer {writer}"
                )
            etag = expected_etag or existing.etag
            if not etag:
                raise FenceError("checkpoint persist requires etag for If-Match CAS")
            self.store.update_json_if_match(
                self._data, self.path.name, file_id=existing.file_id, etag=etag, folder_id=self.folder_id
            )
        else:
            self.store.create_exclusive_json(self._data, self.path.name, folder_id=self.folder_id)

    def import_codex_state(
        self,
        checkpoint: dict[str, Any],
        *,
        lossless_listing: list[dict[str, Any]] | None = None,
        recertify: tuple[str, ...] = EXPLICIT_RECERTIFY_FILES,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Dynamically import Codex checkpoint + LOSSLESS manifest.

        Preserves every original checkpoint field verbatim. Standard
        MASTER_PASS days are recorded as preserved commits. PARTIAL days
        (including 2025-09-16) go on the recertify queue. IN_PROGRESS days
        (products on Drive but not yet in last_master_pass) are noted and
        not overwritten, and not skipped as certified.
        """
        if not isinstance(checkpoint, dict):
            raise CheckpointError("Codex checkpoint is not a JSON object")
        verbatim = copy.deepcopy(checkpoint)
        self._data["codex_checkpoint_verbatim"] = verbatim
        # Keep a live mirror of every Codex field (without dropping any).
        self._data["codex_fields"] = copy.deepcopy(checkpoint)

        listing = list(lossless_listing or [])
        classified: list[dict[str, Any]] = []
        last = checkpoint.get("last_master_pass")
        for entry in listing:
            day = day_name(entry.get("day") or entry.get("source_file") or entry.get("name") or "")
            files = list(entry.get("files") or [])
            kind = entry.get("kind") or classify_lossless_day(day, files, checkpoint=checkpoint)
            listing_incomplete = False
            # Fail-safe: a LOSSLESS day folder that official last_master_pass
            # already covers must be preserved even if the live listing is
            # missing standard package markers (e.g. a thin or split folder).
            if (
                day not in recertify
                and last
                and source_sort_key(day) <= source_sort_key(last)
                and kind in {"PARTIAL", "MISSING"}
            ):
                listing_incomplete = True
                kind = "STANDARD_MASTER_PASS"
            if day in recertify:
                kind = "PARTIAL"
                listing_incomplete = False
            classified.append({
                "source_file": day, "kind": kind, "files": files,
                "folder_id": entry.get("folder_id"),
                "listing_incomplete": listing_incomplete,
            })

        # Always queue explicit recertify days even if the listing omitted them.
        seen = {c["source_file"] for c in classified}
        for name in recertify:
            if day_name(name) not in seen:
                classified.append({"source_file": day_name(name), "kind": "PARTIAL", "files": [], "folder_id": None})

        recertify_q = []
        in_progress = []
        existing = {day_name(e["source_file"]): e for e in self._data.get("committed", [])}
        previously_certified = {
            day_name(e["source_file"])
            for e in self._data.get("committed", [])
            if e.get("kind") == "STANDARD_MASTER_PASS"
            or e.get("status") in {"MASTER_PASS", "CODEX_MASTER_PASS_PRESERVED"}
        }
        preserved = 0
        for item in sorted(classified, key=lambda x: source_sort_key(x["source_file"])):
            name = item["source_file"]
            if item["kind"] == "STANDARD_MASTER_PASS":
                record = {
                    "source_file": name,
                    "status": "CODEX_MASTER_PASS_PRESERVED",
                    "kind": "STANDARD_MASTER_PASS",
                    "preserved": True,
                    "committed_at": checkpoint.get("updated_at") or self._data.get("created_at"),
                    "codex_last_master_pass": checkpoint.get("last_master_pass"),
                    "lossless_files": item.get("files") or [],
                    "folder_id": item.get("folder_id"),
                    "listing_incomplete": bool(item.get("listing_incomplete")),
                }
                if name in existing:
                    # Do not drop or overwrite extra Codex metadata already stored.
                    merged = dict(existing[name])
                    for k, v in record.items():
                        if k not in merged or merged[k] in (None, [], ""):
                            merged[k] = v
                    existing[name] = merged
                else:
                    existing[name] = record
                preserved += 1
            elif item["kind"] == "PARTIAL":
                recertify_q.append(name)
            elif item["kind"] == "IN_PROGRESS":
                in_progress.append(name)

        self._data["committed"] = [existing[k] for k in sorted(existing, key=source_sort_key)]
        self._data["recertify_queue"] = sorted(set(recertify_q), key=source_sort_key)
        self._data["in_progress_codex_days"] = sorted(set(in_progress), key=source_sort_key)
        self._data["codex_certified_days_preserved"] = preserved
        self._data["last_codex_certified_day"] = checkpoint.get("last_master_pass") or LAST_CODEX_CERTIFIED_DAY
        # Resume is the earliest work item (typically 2025-09-16), not a blind 09-27 skip.
        self._data["resume_from"] = self.next_work_file() or checkpoint.get("next_file") or DEFAULT_RESUME_FROM
        after_certified = {
            day_name(e["source_file"])
            for e in self._data.get("committed", [])
            if e.get("kind") == "STANDARD_MASTER_PASS"
            or e.get("status") in {"MASTER_PASS", "CODEX_MASTER_PASS_PRESERVED"}
        }
        lost_certified = sorted(previously_certified - after_certified, key=source_sort_key)
        listing_incomplete_days = sorted(
            {c["source_file"] for c in classified if c.get("listing_incomplete")},
            key=source_sort_key,
        )
        if not dry_run:
            self.persist()
        return {
            "preserved": self.preserved_standard_files(),
            "recertify_queue": self.recertify_queue(),
            "in_progress": self._data["in_progress_codex_days"],
            "resume_from": self._data["resume_from"],
            "codex_fields_preserved": sorted(verbatim.keys()),
            "lost_certified": lost_certified,
            "listing_incomplete_days": listing_incomplete_days,
            "certified_after": sorted(after_certified, key=source_sort_key),
            "dry_run": dry_run,
            "last_master_pass": checkpoint.get("last_master_pass") or self._data.get("last_codex_certified_day"),
        }

    def seed_codex_history(self, certified_days: list[str] | None = None) -> None:
        """Deprecated helper kept for older callers; prefer import_codex_state()."""
        listing = []
        if certified_days:
            for name in certified_days:
                listing.append({"day": name, "kind": "STANDARD_MASTER_PASS", "files": list(STANDARD_PACKAGE_MARKERS)})
        # Without a dynamic listing, do not invent a skip of every pre-09-27 day.
        checkpoint = {
            "checkpoint_version": "MASTER_UNIFIED_V2",
            "last_master_pass": LAST_CODEX_CERTIFIED_DAY + ".parquet" if not str(LAST_CODEX_CERTIFIED_DAY).endswith(".parquet") else LAST_CODEX_CERTIFIED_DAY,
            "next_file": DEFAULT_RESUME_FROM,
            "master_pass_files": self.certified_before,
            "total_files": 437,
        }
        self.import_codex_state(checkpoint, lossless_listing=listing or None)

    def commit_day(
        self,
        result: dict[str, Any],
        *,
        previous_required: str | None = None,
        fencing_token: int | None = None,
        run_id: str | None = None,
        expected_etag: str | None = None,
    ) -> dict[str, Any]:
        """Append one certified day in calendar order after mandatory evidence checks."""
        source_file = day_name(result["source_file"])
        evidence = assert_positive_evidence(result)
        committed = self.committed_files()
        # Recertified days may replace a prior PARTIAL / queued / Codex-preserved record.
        existing_idx = None
        for i, e in enumerate(self._data.get("committed", [])):
            if day_name(e["source_file"]) == source_file:
                # Idempotent only for a fresh isolated MASTER_PASS already recorded here.
                # A Codex-preserved entry MUST be replaceable by isolated recertification
                # (evidence, SHA-256 restore, preserved=False).
                if (
                    e.get("kind") == "STANDARD_MASTER_PASS"
                    and e.get("status") == "MASTER_PASS"
                    and not e.get("preserved")
                ):
                    return {"source_file": source_file, "status": "ALREADY_COMMITTED"}
                existing_idx = i
                break
        later = [
            e["source_file"]
            for e in self._data.get("committed", [])
            if not e.get("preserved")
            and e.get("kind") != "PARTIAL"
            and e.get("status") == "MASTER_PASS"
            and source_sort_key(e["source_file"]) > source_sort_key(source_file)
        ]
        if later:
            raise CheckpointError(
                f"refusing out-of-order commit of {source_file}; later days already committed: {later}"
            )
        if previous_required and previous_required not in committed and not self.should_skip(previous_required):
            # previous_required may itself be a just-recertified or preserved day
            if day_name(previous_required) not in committed:
                raise CheckpointError(
                    f"cannot commit {source_file}: required previous {previous_required} is not committed"
                )
        entry = {
            "source_file": source_file,
            "status": "MASTER_PASS",
            "kind": "STANDARD_MASTER_PASS",
            "source_sha256": result.get("source_sha256"),
            "official_intra_file_pass": True,
            "cross_file": True,
            CROSS_FILE_GATE: True,
            DRIVE_RESTORE_GATE: True,
            "evidence": evidence,
            "drive_restore": result.get("drive_restore"),
            "committed_at": _utc(),
            "preserved": False,
        }
        if existing_idx is not None:
            self._data["committed"][existing_idx] = entry
        else:
            self._data.setdefault("committed", []).append(entry)
        self._data["committed"] = sorted(self._data["committed"], key=lambda e: source_sort_key(e["source_file"]))
        # Drop from recertify queue once it has a real MASTER_PASS.
        self._data["recertify_queue"] = [q for q in self.recertify_queue() if q != source_file]
        self._data["status"] = "READY"
        self._data["resume_from"] = self.next_resume_file()
        if fencing_token is not None:
            entry["fencing_token"] = int(fencing_token)
            entry["run_id"] = run_id
        self.persist(fencing_token=fencing_token, run_id=run_id, expected_etag=expected_etag)
        return entry
