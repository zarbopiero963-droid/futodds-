"""FUTODDS Agent37 Linux disaster recovery, prepare/plan only.

No normalizer, service, Drive writes, MASTER mutation, or cursor writes.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
from datetime import date, timedelta
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile

WORKER_COMMIT = "565ee5d3dfb4c200eada0279590f457abece22d2"
LOCK_SHA256 = "ebca4af59cc11bb3415af3abe926113df2a01b4971f8dcdc116ea306561c502b"
TOTAL = 437
BASELINE = 13
MAX_MANIFEST = 8_000_000
MAX_RECEIPT = 262_144
MAX_INVENTORY = 4_000_000
MAX_INDEX = 262_144
SCHEMA = "FUTODDS_DR_RECEIPTS_V1"
SHA = re.compile(r"[0-9a-f]{64}")
DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
ID = re.compile(r"[A-Za-z0-9_-]{1,256}")
WHEEL = re.compile(r"[A-Za-z0-9_.-]{1,220}\.whl")
MARKS = {"DRIVE_RESTORE_PASS", "ZIP_MEMBERS_SHA256_PASS",
         "ORIGINAL_SHA256_PASS", "MANIFEST_READBACK_PASS"}
INDEX_KEYS = {"schema", "inventory_sha256", "queue_profile_sha256", "worker_commit",
              "originals", "destination", "historic_previous_sha256", "receipts"}


class DRStop(ValueError):
    """Fixed diagnostic only; never includes paths, raw evidence, or credentials."""


def need(ok, code):
    if not ok:
        raise DRStop(code)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _is_sha(value):
    return type(value) is str and SHA.fullmatch(value) and value != "0" * 64


def _is_id(value):
    return type(value) is str and ID.fullmatch(value)


def _mapping(raw):
    def pairs(items):
        result = {}
        for k, v in items:
            need(k not in result, "DR_DUPLICATE_JSON_FIELD")
            result[k] = v
        return result

    def reject_constant(_):
        raise DRStop("DR_NONFINITE_JSON")

    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=reject_constant)
    except DRStop:
        raise
    except (ValueError, RecursionError):
        raise DRStop("DR_INVALID_JSON") from None
    need(type(value) is dict, "DR_JSON_OBJECT_REQUIRED")
    return value


def _open_regular(name, limit, *, dir_fd=None, allow_empty=False):
    fd = os.open(name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=dir_fd)
    try:
        meta = os.fstat(fd)
        minimum = 0 if allow_empty else 1
        need(stat.S_ISREG(meta.st_mode) and minimum <= meta.st_size <= limit, "DR_UNSAFE_INPUT")
        return os.fdopen(fd, "rb")
    except BaseException:
        os.close(fd)
        raise


def _bounded(path, limit, *, pin=None, dir_fd=None):
    if pin is not None:
        need(_is_sha(pin), "DR_MISSING_EXTERNAL_PIN")
    with _open_regular(path, limit, dir_fd=dir_fd) as f:
        raw = f.read(limit + 1)
    need(0 < len(raw) <= limit and (pin is None or digest(raw) == pin), "DR_PIN_OR_LENGTH_MISMATCH")
    return raw


def _private_directory(path):
    resolved = path.resolve(strict=True)
    metadata = resolved.stat()
    need(resolved == path and stat.S_ISDIR(metadata.st_mode) and metadata.st_uid == os.getuid()
         and not metadata.st_mode & 0o077, "DR_OWNER_ONLY_DIRECTORY_REQUIRED")
    return resolved


class ReceiptBackup:
    """Read the exact receipt inventory from an owner-only immutable snapshot."""
    def __init__(self, path):
        self.path = _private_directory(path)

    def days(self):
        # The backup is intentionally separate from a running worker's state;
        # unrelated files are not ignored in the root of this recovery input.
        names = {p.name for p in self.path.iterdir()}
        need(all(DAY.fullmatch(name) for name in names), "DR_RECEIPT_BACKUP_EXTRA_ENTRY")
        return names

    def read(self, day, pin):
        need(type(day) is str and DAY.fullmatch(day), "DR_INVALID_DAY")
        root = os.open(self.path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            child = os.open(day, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root)
            try:
                need(set(os.listdir(child)) == {"receipt.json"}, "DR_RECEIPT_DAY_EXTRA_ENTRY")
                return _bounded("receipt.json", MAX_RECEIPT, pin=pin, dir_fd=child)
            finally:
                os.close(child)
        finally:
            os.close(root)


def _manifest_ref(ref):
    need(type(ref) is dict and _is_id(ref.get("drive_id")) and _is_sha(ref.get("sha256"))
         and type(ref.get("size")) is int and 0 < ref["size"] <= MAX_MANIFEST,
         "DR_INVALID_MANIFEST_REFERENCE")
    return ref


def _bind_index(index, inventory_raw, expected_last_day, seed_pin, expected_profile_sha, expected_tip_receipt_sha):
    need(set(index) == INDEX_KEYS and index["schema"] == SCHEMA and index["worker_commit"] == WORKER_COMMIT,
         "DR_INDEX_SCHEMA")
    need(index["inventory_sha256"] == digest(inventory_raw) and _is_sha(seed_pin)
         and _is_sha(expected_profile_sha) and index["queue_profile_sha256"] == expected_profile_sha
         and _is_sha(index["historic_previous_sha256"]),
         "DR_INDEX_BINDING")
    need(_is_id(index["originals"]) and _is_id(index["destination"])
         and index["originals"] != index["destination"], "DR_FOLDER_ALIAS")
    entries = index["receipts"]
    need(type(entries) is list and 1 <= len(entries) <= TOTAL - BASELINE,
         "DR_EMPTY_OR_OVERSIZE_RECEIPT_PREFIX")
    for item in entries:
        need(type(item) is dict and set(item) == {"day", "sha256"} and type(item["day"]) is str
             and DAY.fullmatch(item["day"]) and _is_sha(item["sha256"]), "DR_INDEX_RECEIPT_SCHEMA")
    need(entries[0]["sha256"] == seed_pin and entries[-1]["day"] == expected_last_day,
         "DR_SEED_OR_KNOWN_COVERAGE_MISMATCH")
    need(_is_sha(expected_tip_receipt_sha) and entries[-1]["sha256"] == expected_tip_receipt_sha,
         "DR_STALE_OR_WRONG_RECEIPT_TIP")
    return entries


def reconstruct(*, inventory_raw, files, index, seed_pin, expected_last_day, expected_profile_sha,
                expected_tip_receipt_sha, expected_tip_manifest_sha, backup_days,
                receipt_reader, manifest_reader, proof):
    """Verify an anchored, externally attested backup prefix; return a plan only."""
    entries = _bind_index(index, inventory_raw, expected_last_day, seed_pin, expected_profile_sha,
                          expected_tip_receipt_sha)
    need(_is_sha(expected_tip_manifest_sha), "DR_MISSING_MANIFEST_TIP_PIN")
    need(len(files) == TOTAL, "DR_INVENTORY_SIZE")
    expected = [file["name"].removesuffix(".parquet") for file in files[BASELINE:BASELINE + len(entries)]]
    days = [item["day"] for item in entries]
    need(days == expected and set(days) == backup_days, "DR_GAP_EXTRA_OR_REORDERED_RECEIPT")
    source_ids = {row["drive_id"] for row in files}
    need(index["originals"] not in source_ids and index["destination"] not in source_ids,
         "DR_FOLDER_SOURCE_ALIAS")
    used_ids = set(source_ids) | {index["originals"], index["destination"]}
    previous = None
    for position, item in enumerate(entries, BASELINE):
        source = files[position]
        raw = receipt_reader(item["day"], item["sha256"])
        need(type(raw) is bytes and 0 < len(raw) <= MAX_RECEIPT and digest(raw) == item["sha256"],
             "DR_RECEIPT_PIN_MISMATCH")
        receipt = _mapping(raw)
        need(set(receipt) == {"status", "source", "manifest", "integrity", "certified_at"}
             and canonical(receipt) == raw and receipt["status"] == "VERIFIED"
             and receipt["source"] == source and type(receipt["integrity"]) is dict
             and set(receipt["integrity"]) == MARKS and all(v is True for v in receipt["integrity"].values())
             and type(receipt["certified_at"]) in (int, float)
             and 0 < receipt["certified_at"] < 100_000_000_000,
             "DR_RECEIPT_GATES")
        ref = _manifest_ref(receipt["manifest"])
        need(ref["drive_id"] not in used_ids, "DR_DUPLICATE_MANIFEST_ID")
        used_ids.add(ref["drive_id"])
        manifest, part_ids = manifest_reader(source, receipt)
        earlier = manifest.get("previous")
        if previous is None:
            need(type(earlier) is dict and earlier.get("kind") == "DW2_DIRECTORY"
                 and digest(canonical(earlier)) == index["historic_previous_sha256"],
                 "DR_HISTORIC_PREDECESSOR_MISMATCH")
        else:
            need(earlier == previous, "DR_STAGING_CHAIN_MISMATCH")
        need(type(part_ids) is list and all(_is_id(p) for p in part_ids)
             and len(set(part_ids)) == len(part_ids) and not used_ids.intersection(part_ids),
             "DR_DUPLICATE_OR_ALIASED_PART")
        used_ids.update(part_ids)
        previous = ref
    need(previous["sha256"] == expected_tip_manifest_sha, "DR_STALE_OR_WRONG_MANIFEST_TIP")
    next_index = BASELINE + len(entries)
    binding = digest(canonical({"profile": index["queue_profile_sha256"],
                                "inventory": index["inventory_sha256"], "seed_receipt": seed_pin}))
    candidate = {"binding": binding, "next": next_index, "predecessor_receipt": entries[-1]["sha256"]}
    return {"status": "DR_PLAN_ONLY_NOT_MASTER", "proof": proof, "worker_commit": WORKER_COMMIT,
            "resume_from_zero": False, "staging_prefix_validated": len(entries),
            "first_without_validated_evidence": files[next_index]["name"] if next_index < TOTAL else None,
            "unpublished_proven": False, "full_media_reread": False,
            "missing_tail": ("UNATTESTED_TAIL_UNKNOWN_KEEP_QUEUE_STOPPED" if next_index < TOTAL
                             else "NO_INVENTORY_TAIL_AT_PINNED_TIP"),
            "last_validated_manifest_sha256": previous["sha256"],
            "exclusive_writer_proven": False, "safe_to_start": False,
            "master_written": False, "cursor_written": False,
            "cursor_candidate": {"payload": candidate, "sha256": digest(canonical(candidate))}}


def _plan_reader(remote, destination, originals, scratch, verifier):
    """Reuse pinned staging proof and freshly compare every recorded part's metadata."""
    def read(source, receipt):
        source_meta = remote._metadata(source["drive_id"])
        need(source_meta["folder"] == originals, "DR_SOURCE_WRONG_FOLDER")
        raw = verifier(remote, qa_folder=destination, expected_source=source,
                       receipt=receipt, workspace=scratch)
        need(digest(raw) == receipt["manifest"]["sha256"]
             and len(raw) == receipt["manifest"]["size"], "DR_MANIFEST_PIN")
        manifest = _mapping(raw)
        need(manifest.get("destination") == destination and manifest.get("source") == source,
             "DR_MANIFEST_SOURCE_BINDING")
        descs = [manifest["archive"], *manifest.get("detached", [])]
        ids = []
        for obj in descs:
            need(type(obj) is dict and type(obj.get("segments")) is list
                 and 0 < len(obj["segments"]) <= 4096 and type(obj.get("size")) is int
                 and obj["size"] > 0 and _is_sha(obj.get("sha256")), "DR_ARCHIVE_PARTS_SCHEMA")
            offset = 0
            for pos, part in enumerate(obj["segments"]):
                need(type(part) is dict and type(part.get("index")) is int and part["index"] == pos
                     and type(part.get("offset")) is int and part["offset"] == offset
                     and type(part.get("size")) is int and part["size"] > 0
                     and _is_id(part.get("drive_id")) and _is_sha(part.get("sha256"))
                     and type(part.get("name")) is str, "DR_ARCHIVE_PART_ORDER")
                ids.append(part["drive_id"])
                item = remote._metadata(part["drive_id"])
                need(item.get("folder") == destination
                     and all(item.get(k) == part[k] for k in ("name", "size", "sha256")),
                     "DR_PART_METADATA_DRIFT")
                offset += part["size"]
            need(offset == obj["size"], "DR_ARCHIVE_PART_SIZE")
        return manifest, ids
    return read


def triage_pending(*, remote, destination, expected_source, previous_ref, pending, scratch, verifier):
    """Match one independently pinned remote manifest, without certifying a receipt."""
    need(type(pending) is dict and set(pending) == {"drive_id", "size", "sha256", "source_day"}
         and pending["source_day"] + ".parquet" == expected_source["name"], "DR_PENDING_SOURCE_MISMATCH")
    _manifest_ref(pending)
    need(pending["drive_id"] not in (previous_ref["drive_id"], expected_source["drive_id"]),
         "DR_PENDING_REFERENCE_ALIAS")
    meta = remote._metadata(pending["drive_id"])
    need(meta["folder"] == destination and all(meta.get(k) == pending[k] for k in ("size", "sha256")),
         "DR_PENDING_REMOTE_METADATA_DRIFT")
    target = scratch / "pending.local-manifest"
    remote.download(pending["drive_id"], target, pending["size"])
    raw = _bounded(target, MAX_MANIFEST, pin=pending["sha256"])
    need(len(raw) == pending["size"], "DR_PENDING_MANIFEST_LENGTH")
    doc = _mapping(raw)
    need(doc.get("destination") == destination and doc.get("source") == expected_source
         and doc.get("previous") == previous_ref, "DR_PENDING_PREDECESSOR_OR_SCOPE")
    verifier(doc)
    return {"status": "DR_PENDING_MANIFEST_MATCHED_QUARANTINE",
            "next_day": pending["source_day"], "eligible_for_separate_readback_review": True,
            "original_receipt_present": False, "new_attestation_issued": False,
            "archive_media_verified_now": False, "safe_to_start": False}


def annotate_fallback(plan, *, selected_day, latest_day, rejected_snapshot_sha):
    """Mark a separately pinned older candidate explicitly; never auto-select it."""
    need(_is_sha(rejected_snapshot_sha) and type(selected_day) is str and DAY.fullmatch(selected_day)
         and type(latest_day) is str and DAY.fullmatch(latest_day)
         and date.fromisoformat(latest_day) > date.fromisoformat(selected_day),
         "DR_FALLBACK_REQUIRES_NEWER_REJECTED_SNAPSHOT")
    return plan | {"status": "DR_FALLBACK_REVIEW_ONLY_NOT_MASTER",
                   "fallback_selected_day": selected_day, "newer_rejected_known_day": latest_day,
                   "rejected_newer_snapshot_sha256": rejected_snapshot_sha,
                   "damage_verified_here": False, "possible_unbound_tail": True,
                   "missing_tail": "ROLLBACK_TO_OLDER_EVIDENCE_POSSIBLE_UNBOUND_TAIL_KEEP_STOPPED",
                   "safe_to_start": False}


def _command(argv, code, *, capture=False, stdout=None):
    try:
        proc = subprocess.run(argv, check=True, stdout=subprocess.PIPE if capture else stdout or subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C",
                              "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
                              "GIT_NO_REPLACE_OBJECTS": "1"}, timeout=300)
    except (OSError, subprocess.SubprocessError):
        raise DRStop(code) from None
    return proc.stdout


def _wheel_pins(wheelhouse, manifest, sha):
    pins = _mapping(_bounded(manifest, MAX_INDEX, pin=sha))
    need(0 < len(pins) <= 100 and all(WHEEL.fullmatch(n) and _is_sha(h) for n, h in pins.items()),
         "DR_WHEELHOUSE_MANIFEST")
    need(set(pins) == {p.name for p in wheelhouse.iterdir()}, "DR_WHEELHOUSE_MEMBERSHIP")
    return pins


def _archive_members(path, lib):
    budget, count = 0, 0
    with tarfile.open(path, mode="r:") as bundle:
        for member in bundle:
            name = PurePosixPath(member.name)
            need(not name.is_absolute() and ".." not in name.parts and name.parts
                 and (name.parts[0] in ("src", "agent37_v2")
                      or str(name) in ("packaging", "packaging/requirements-linux-qa.lock"))
                 and (member.isdir() or member.isfile()), "DR_UNSAFE_GIT_ARCHIVE_ENTRY")
            dst = lib.joinpath(*name.parts)
            if member.isdir():
                dst.mkdir(parents=True, exist_ok=True)
                continue
            count += 1
            budget += member.size
            need(count <= 5000 and 0 <= budget <= 100_000_000, "DR_GIT_ARCHIVE_LIMIT")
            dst.parent.mkdir(parents=True, exist_ok=True)
            with bundle.extractfile(member) as f, dst.open("xb") as out:
                shutil.copyfileobj(f, out)


def _source_pins(lib):
    result = {}
    total = 0
    for p in lib.rglob("*"):
        need(not p.is_symlink() and (p.is_dir() or p.is_file()), "DR_UNSAFE_INSTALLED_SOURCE")
        if p.is_file():
            # The pinned tree can legitimately contain empty package markers.
            with _open_regular(p, 100_000_000, allow_empty=True) as f:
                raw = f.read(100_000_001)
            total += len(raw)
            need(total <= 100_000_000 and len(result) < 5000, "DR_INSTALLED_SOURCE_LIMIT")
            result[p.relative_to(lib).as_posix()] = digest(raw)
    need(bool(result), "DR_INSTALLED_SOURCE_MISSING")
    return result


def prepare(repo, wheelhouse, wheels_manifest, wheels_sha, prefix):
    """Install exact source and externally SHA-pinned wheels into a fresh private prefix."""
    need(sys.platform == "linux" and platform.machine() == "x86_64" and
         sys.implementation.name == "cpython" and sys.version_info[:2] in ((3, 11), (3, 12)),
         "DR_LINUX_CPYTHON_ABI_REQUIRED")
    need(prefix.is_absolute() and prefix.parent.resolve(strict=True) == prefix.parent
         and not prefix.exists() and not prefix.is_symlink() and prefix.name not in ("", ".", ".."),
         "DR_NEW_INSTALL_PREFIX_REQUIRED")
    need(repo.resolve(strict=True) == repo and repo.is_dir(), "DR_ABSOLUTE_GIT_REPOSITORY_REQUIRED")
    pins = _wheel_pins(wheelhouse, wheels_manifest, wheels_sha)
    identity = _command(["git", "-C", str(repo), "rev-parse", f"{WORKER_COMMIT}^{{commit}}"],
                        "DR_PINNED_GIT_COMMIT_MISSING", capture=True)
    need(identity.rstrip() == WORKER_COMMIT.encode(), "DR_WRONG_GIT_COMMIT")
    # Exclusive mkdir; on failure leave only that private partial for diagnosis.
    prefix.mkdir(mode=0o700)
    lib, copied = prefix / "lib", prefix / "wheelhouse"
    lib.mkdir(mode=0o700)
    copied.mkdir(mode=0o700)
    archive_path = prefix / ".pinned.tar"
    with archive_path.open("xb") as out:
        _command(["git", "-C", str(repo), "archive", "--format=tar",
                  f"{WORKER_COMMIT}:recovery/agent37-v22", "agent37_v2", "src",
                  "packaging/requirements-linux-qa.lock"], "DR_GIT_ARCHIVE_FAILED", stdout=out)
    _archive_members(archive_path, lib)
    archive_path.unlink()
    lock = lib / "packaging" / "requirements-linux-qa.lock"
    _bounded(lock, 4096, pin=LOCK_SHA256)
    wheel_budget = 0
    for name, pin in sorted(pins.items()):
        h = hashlib.sha256()
        with _open_regular(wheelhouse / name, 250_000_000) as f, (copied / name).open("xb") as out:
            for block in iter(lambda: f.read(1024 * 1024), b""):
                wheel_budget += len(block)
                need(wheel_budget <= 1_000_000_000, "DR_WHEELHOUSE_SIZE")
                h.update(block)
                out.write(block)
        need(h.hexdigest() == pin, "DR_WHEEL_PIN_MISMATCH")
    _command([sys.executable, "-I", "-m", "venv", str(prefix / "venv")], "DR_VENV_FAILED")
    python = str(prefix / "venv" / "bin" / "python")
    pip = [python, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check"]
    _command(pip + ["install", "--no-index", "--no-deps", "--only-binary=:all:", "--find-links",
                    str(copied), "-r", str(lock)], "DR_PINNED_WHEEL_INSTALL_FAILED")
    _command(pip + ["check"], "DR_DEPENDENCIES_INCONSISTENT")
    shutil.copyfile(Path(__file__), prefix / "disaster_recovery.py")
    # The marker is created last and is not a service, lease, or execution authorization.
    mark = canonical({"worker_commit": WORKER_COMMIT, "wheel_manifest_sha256": wheels_sha,
                      "script_sha256": digest(_bounded(prefix / "disaster_recovery.py", MAX_INDEX)),
                      "source_pins": _source_pins(lib)})
    need(len(mark) <= MAX_INVENTORY, "DR_INSTALL_MARKER_LIMIT")
    (prefix / "PREPARED.json").write_bytes(mark)
    return {"status": "DR_INSTALLED_PLAN_ONLY", "worker_commit": WORKER_COMMIT,
            "install_manifest_sha256": digest(mark),
            "normalizer_started": False, "master_written": False, "safe_to_start": False}


class SnapshotBackup:
    """Verify an exact exporter TAR without extracting it or following member paths."""

    def __init__(self, stream, args, stack):
        need(_is_sha(args.snapshot_sha) and _is_sha(args.expected_cursor_sha)
             and hashlib.file_digest(stream, "sha256").hexdigest() == args.snapshot_sha,
             "DR_SNAPSHOT_ARTIFACT_PIN")
        stream.seek(0)
        self.archive = stack.enter_context(tarfile.open(fileobj=stream, mode="r:"))
        self.members = {}
        for member in self.archive:
            path = member.name
            accepted = path in {"profile.json", "queue-inventory.json", "staged-queue-cursor.json",
                                "snapshot-index.json"} or re.fullmatch(
                r"[0-9]{4}-[0-9]{2}-[0-9]{2}/(?:receipt\.json|evidence/manifest\.readback\.json)", path)
            need(accepted and member.isfile() and path not in self.members and len(self.members) < 1000,
                 "DR_SNAPSHOT_MEMBER")
            self.members[path] = member
        desc = _mapping(self._raw("snapshot-index.json", MAX_INDEX))
        need(desc.get("schema") == "FUTODDS_STAGED_DR_SNAPSHOT_V1"
             and desc.get("deployed_commit") == WORKER_COMMIT
             and desc.get("official_master_written") is False
             and desc.get("profile_sha256") == args.expected_profile_sha
             and desc.get("inventory_sha256") == args.inventory_sha
             and desc.get("seed_receipt_sha256") == args.seed_receipt_sha
             and desc.get("cursor_sha256") == args.expected_cursor_sha
             and desc.get("last_sealed_source") == args.known_through + ".parquet",
             "DR_SNAPSHOT_STALE_OR_WRONG_INDEX")
        self.pins = desc.get("files")
        need(type(self.pins) is dict and set(self.pins) == set(self.members) - {"snapshot-index.json"},
             "DR_SNAPSHOT_PIN_MEMBERSHIP")
        for p, pin in self.pins.items():
            need(type(pin) is dict and set(pin) == {"size", "sha256"} and type(pin["size"]) is int
                 and pin["size"] == self.members[p].size and _is_sha(pin["sha256"]),
                 "DR_SNAPSHOT_MEMBER_PIN_SCHEMA")
        self.inventory_raw = self._pinned("queue-inventory.json", MAX_INVENTORY, args.inventory_sha)
        profile = _mapping(self._pinned("profile.json", MAX_INDEX, args.expected_profile_sha))
        need(profile.get("schema") == "FUTODDS_FIRST_ARCHIVE_STAGE_V1"
             and type(profile.get("prior")) is dict and profile["prior"].get("kind") == "DW2_DIRECTORY",
             "DR_SNAPSHOT_ORIGINAL_PROFILE_SCHEMA")
        self.cursor_raw = self._pinned("staged-queue-cursor.json", 8192, args.expected_cursor_sha)
        self.cursor = _mapping(self.cursor_raw)
        self.expected_next = desc.get("next_source")
        self.expected_position = desc.get("next_inventory_index")
        found = sorted(p[:10] for p in self.pins if p.endswith("/receipt.json"))
        need(desc.get("sealed_staging_days") == len(found)
             and self.expected_position == BASELINE + len(found)
             and type(desc.get("journal_verified_sha256")) is dict
             and set(desc["journal_verified_sha256"]) == set(found)
             and all(_is_sha(pin) for pin in desc["journal_verified_sha256"].values()),
             "DR_SNAPSHOT_SEALED_PREFIX")
        receipt_paths = [f"{day}/receipt.json" for day in found]
        manifest_paths = [f"{day}/evidence/manifest.readback.json" for day in found]
        need(set(self.pins) == {"profile.json", "queue-inventory.json", "staged-queue-cursor.json",
                               *receipt_paths, *manifest_paths}, "DR_SNAPSHOT_UNPAIRED_EVIDENCE")
        entries = []
        for day in found:
            path = f"{day}/receipt.json"
            pin = self.pins[path]["sha256"]
            receipt = _mapping(self.read(day, pin))
            ref = _manifest_ref(receipt["manifest"])
            cached = self._pinned(f"{day}/evidence/manifest.readback.json", MAX_MANIFEST, ref["sha256"])
            need(len(cached) == ref["size"], "DR_SNAPSHOT_CACHE_SIZE")
            entries.append({"day": day, "sha256": pin})
        self.index = {"schema": SCHEMA, "worker_commit": WORKER_COMMIT, "inventory_sha256": args.inventory_sha,
                      "queue_profile_sha256": args.expected_profile_sha, "originals": profile["originals"],
                      "destination": profile["destination"],
                      "historic_previous_sha256": digest(canonical(profile["prior"])), "receipts": entries}

    def _raw(self, path, limit):
        member = self.members.get(path)
        need(member is not None and 0 < member.size <= limit, "DR_SNAPSHOT_MEMBER_SIZE")
        with self.archive.extractfile(member) as f:
            raw = f.read(member.size + 1)
        need(len(raw) == member.size, "DR_SNAPSHOT_TRUNCATED")
        return raw

    def _pinned(self, path, limit, pin):
        need(self.pins.get(path, {}).get("sha256") == pin, "DR_SNAPSHOT_INDEX_MEMBER_BINDING")
        raw = self._raw(path, limit)
        need(digest(raw) == pin, "DR_SNAPSHOT_MEMBER_HASH")
        return raw

    def read(self, day, pin):
        return self._pinned(f"{day}/receipt.json", MAX_RECEIPT, pin)

    def days(self):
        return {p[:10] for p in self.pins if p.endswith("/receipt.json")}

    def accept_candidate(self, plan):
        need(canonical(plan["cursor_candidate"]) == self.cursor_raw and
             plan["cursor_candidate"]["payload"]["next"] == self.expected_position and
             plan["first_without_validated_evidence"] == self.expected_next,
             "DR_SNAPSHOT_CURSOR_CONTRADICTS_REBUILT_PLAN")


def audit(args):
    installed = Path(__file__).resolve().parent
    marker = _mapping(_bounded(installed / "PREPARED.json", MAX_INVENTORY, pin=args.install_sha))
    need(marker.get("worker_commit") == WORKER_COMMIT
         and digest(_bounded(installed / "disaster_recovery.py", MAX_INDEX)) == marker.get("script_sha256"),
         "DR_INSTALL_MARKER_REQUIRED")
    need(Path(sys.prefix).resolve() == (installed / "venv").resolve(), "DR_USE_INSTALLED_VENV")
    lib = installed / "lib"
    _bounded(lib / "packaging" / "requirements-linux-qa.lock", 4096, pin=LOCK_SHA256)
    need(_source_pins(lib) == marker.get("source_pins"), "DR_INSTALLED_SOURCE_DRIFT")
    sys.path[:0] = [str(lib), str(lib / "src")]
    from agent37_v2.archive_master_checkpoint import validate_inventory
    from agent37_v2.drive_v3 import DriveV3Reads
    from agent37_v2.qa_archive_commit_runner import verify_worker_receipt
    from agent37_v2.state import Stop

    with ExitStack() as stack:
        if args.snapshot is not None:
            need(args.inventory is None and args.receipts is None and args.index_sha is None,
                 "DR_MIXED_BACKUP_INPUT_MODES")
            stream = stack.enter_context(_open_regular(args.snapshot, 2_000_000_000))
            backup = SnapshotBackup(stream, args, stack)
            index, inventory_raw = backup.index, backup.inventory_raw
            private_source = args.snapshot.resolve(strict=True).parent
        else:
            need(args.inventory is not None and args.receipts is not None and _is_sha(args.index_sha)
                 and args.snapshot_sha is None and args.expected_cursor_sha is None,
                 "DR_PINNED_LOOSE_INPUTS_REQUIRED")
            inventory_raw = _bounded(args.inventory, MAX_INVENTORY, pin=args.inventory_sha)
            index = _mapping(_bounded(args.index, MAX_INDEX, pin=args.index_sha))
            backup = ReceiptBackup(args.receipts)
            private_source = backup.path
        _bind_index(index, inventory_raw, args.known_through, args.seed_receipt_sha, args.expected_profile_sha,
                    args.expected_tip_receipt_sha)
        need(_is_sha(args.expected_tip_manifest_sha), "DR_MISSING_MANIFEST_TIP_PIN")
        scratch = _private_directory(args.scratch)
        need(not any(a == b or a in b.parents or b in a.parents
                     for a, b in ((scratch, private_source), (scratch, installed))),
             "DR_ISOLATED_SCRATCH_REQUIRED")
        need(not any(scratch.iterdir()), "DR_EMPTY_SCRATCH_REQUIRED")
        try:
            files = validate_inventory(inventory_raw, args.inventory_sha)
            token = os.environ.get("FUTODDS_DR_READONLY_TOKEN")
            need(bool(token), "DR_OWNER_READONLY_TOKEN_REQUIRED")
            remote = DriveV3Reads(lambda: token, folders=[index["originals"], index["destination"]])
            try:
                with tempfile.TemporaryDirectory(prefix="dr-read-", dir=scratch) as fresh:
                    plan = reconstruct(inventory_raw=inventory_raw, files=files, index=index,
                                       seed_pin=args.seed_receipt_sha, expected_last_day=args.known_through,
                                       expected_profile_sha=args.expected_profile_sha, backup_days=backup.days(),
                                       expected_tip_receipt_sha=args.expected_tip_receipt_sha,
                                       expected_tip_manifest_sha=args.expected_tip_manifest_sha, receipt_reader=backup.read,
                                       manifest_reader=_plan_reader(remote, index["destination"], index["originals"],
                                                                    Path(fresh), verify_worker_receipt),
                                       proof="FRESH_DRIVE_MANIFEST_BYTES_AND_PART_METADATA_NOT_FULL_MEDIA")
                    if args.pending_reference is not None or args.pending_reference_sha is not None:
                        need(args.pending_reference is not None and _is_sha(args.pending_reference_sha)
                             and plan["first_without_validated_evidence"] is not None,
                             "DR_PENDING_REFERENCE_PIN_OR_TAIL_MISSING")
                        from agent37_v2.worker import verify_manifest
                        last = _mapping(backup.read(index["receipts"][-1]["day"], args.expected_tip_receipt_sha))
                        pending = _mapping(_bounded(args.pending_reference, 16_384, pin=args.pending_reference_sha))
                        plan["pending_remote_triage"] = triage_pending(
                            remote=remote, destination=index["destination"],
                            expected_source=files[plan["cursor_candidate"]["payload"]["next"]],
                            previous_ref=last["manifest"], pending=pending, scratch=Path(fresh), verifier=verify_manifest)
                        plan["missing_tail"] = "PENDING_REMOTE_MANIFEST_QUARANTINED_NOT_A_RECEIPT"
                    if isinstance(backup, SnapshotBackup):
                        backup.accept_candidate(plan)
                    return plan
            finally:
                remote.close()
        except Stop:
            raise DRStop("DR_PINNED_WORKER_READBACK_FAILED") from None


def demo_fixture():
    """Deterministic smoke fixture, no real dataset, account, filesystem writes, or network."""
    start = date(2025, 9, 16)
    files = [{"name": (start + timedelta(days=i)).isoformat() + ".parquet",
              "size": 1, "sha256": digest(str(i).encode()), "drive_id": f"synthetic-file-{i}"}
             for i in range(TOTAL)]
    raw = canonical({"files": [{"name": f["name"], "size": f["size"],
                                "expected_sha256": f["sha256"], "file_id": f["drive_id"]}
                               for f in files]})
    historic = {"kind": "DW2_DIRECTORY", "synthetic": True}
    index = {"schema": SCHEMA, "worker_commit": WORKER_COMMIT, "inventory_sha256": digest(raw),
             "queue_profile_sha256": digest(b"synthetic-profile"), "originals": "synthetic-originals",
             "destination": "synthetic-archives", "historic_previous_sha256": digest(canonical(historic)),
             "receipts": []}
    backup, manifests = {}, {}
    previous = historic
    for i, source in enumerate(files[BASELINE:BASELINE + 2]):
        item = {"drive_id": f"synthetic-manifest-{i}", "sha256": digest(f"synthetic-{i}".encode()),
                "size": 1, "name": f"synthetic-{i}.manifest.json"}
        receipt = {"status": "VERIFIED", "source": source, "manifest": item,
                   "integrity": dict.fromkeys(MARKS, True), "certified_at": 1_000_000_000}
        day = source["name"].removesuffix(".parquet")
        backup[day] = canonical(receipt)
        index["receipts"].append({"day": day, "sha256": digest(backup[day])})
        manifests[item["drive_id"]] = ({"previous": previous}, [f"synthetic-part-{i}"])
        previous = item
    return raw, files, index, backup, manifests


def demo_plan():
    raw, files, index, backup, manifests = demo_fixture()
    return reconstruct(inventory_raw=raw, files=files, index=index,
                       seed_pin=index["receipts"][0]["sha256"], expected_last_day=index["receipts"][-1]["day"],
                       expected_profile_sha=index["queue_profile_sha256"], backup_days=set(backup),
                       expected_tip_receipt_sha=index["receipts"][-1]["sha256"],
                       expected_tip_manifest_sha=_mapping(backup[index["receipts"][-1]["day"]])["manifest"]["sha256"],
                       receipt_reader=lambda day, pin: backup[day],
                       manifest_reader=lambda source, receipt: manifests[receipt["manifest"]["drive_id"]],
                       proof="SYNTHETIC_OFFLINE_NO_DRIVE")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="offline synthetic no-write plan")
    install = commands.add_parser("prepare", help="fresh, private Linux install; never launch")
    for name in ("repo", "wheelhouse", "wheels-manifest", "prefix"):
        install.add_argument("--" + name, type=Path, required=True)
    install.add_argument("--wheels-sha", required=True)
    read = commands.add_parser("audit", help="read-only authenticated prefix and cursor plan")
    mode = read.add_mutually_exclusive_group(required=True)
    mode.add_argument("--snapshot", type=Path)
    mode.add_argument("--index", type=Path)
    read.add_argument("--scratch", type=Path, required=True)
    for name in ("inventory", "receipts"):
        read.add_argument("--" + name, type=Path)
    for name in ("index-sha", "snapshot-sha", "expected-cursor-sha"):
        read.add_argument("--" + name)
    read.add_argument("--pending-reference", type=Path)
    read.add_argument("--pending-reference-sha")
    read.add_argument("--fallback-after-damage-sha")
    read.add_argument("--damaged-newest-known-through")
    for name in ("inventory-sha", "seed-receipt-sha", "known-through",
                 "expected-profile-sha", "install-sha", "expected-tip-receipt-sha",
                 "expected-tip-manifest-sha"):
        read.add_argument("--" + name, required=True)
    try:
        args = parser.parse_args(argv)
        if args.command == "demo":
            result = demo_plan()
        elif args.command == "prepare":
            result = prepare(args.repo, args.wheelhouse, args.wheels_manifest, args.wheels_sha, args.prefix)
        else:
            result = audit(args)
        print(canonical(result).decode())
        return 0
    except DRStop as fault:
        print(canonical({"status": "DR_STOPPED_NOT_MASTER", "reason": str(fault),
                         "safe_to_start": False, "master_written": False}).decode())
    except (ImportError, OSError, ValueError, TypeError, IndexError, KeyError, tarfile.TarError):
        print(canonical({"status": "DR_STOPPED_NOT_MASTER", "reason": "DR_INPUT_OR_RUNTIME_FAILURE",
                         "safe_to_start": False, "master_written": False}).decode())
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
