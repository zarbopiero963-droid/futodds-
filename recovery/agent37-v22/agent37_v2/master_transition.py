"""Read-only rehearsal of the legacy MASTER to archive-catalog boundary.

This is not a writer or a way to turn QA evidence into production commits.
The legacy readers retain their original checkpoint and immutable SQLite.
"""
import base64
from contextlib import closing
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from .state import Stop, require

_HASH = re.compile(r"[0-9a-f]{64}")
_ID = re.compile(r"[A-Za-z0-9_-]{1,256}")
_NAME = re.compile(r"\d{4}-\d{2}-\d{2}\.parquet")


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _pinned(raw, pin, limit):
    return (type(raw) is bytes and 0 < len(raw) <= limit
            and type(pin) is str and _HASH.fullmatch(pin) and _digest(raw) == pin)


def _mapping(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "TRANSITION_DUPLICATE_KEY")
            result[key] = value
        return result

    try:
        value = json.loads(raw, object_pairs_hook=pairs)
    except (ValueError, UnicodeError):
        raise Stop("TRANSITION_INVALID_JSON") from None
    require(type(value) is dict, "TRANSITION_INVALID_JSON")
    return value


def inspect_transition(checkpoint_raw, *, checkpoint_sha, sqlite_snapshot,
                       inventory, staged_raw, staged_sha, predecessor_sha):
    """Prove prefix/ordering and return a non-authoritative index, never mutate."""
    require(type(inventory) in (tuple, list) and len(inventory) == 437
            and all(type(n) is str and _NAME.fullmatch(n) for n in inventory),
            "TRANSITION_INVALID_INVENTORY")
    try:
        dates = [date.fromisoformat(n[:-8]) for n in inventory]
    except ValueError:
        raise Stop("TRANSITION_INVALID_INVENTORY") from None
    require(all((b-a).days == 1 for a,b in zip(dates, dates[1:])),
            "TRANSITION_INVALID_INVENTORY")
    require(_pinned(checkpoint_raw, checkpoint_sha, 1_048_576)
            and _pinned(staged_raw, staged_sha, 8_000_000),
            "TRANSITION_RECORD_PIN")
    checkpoint, staged = _mapping(checkpoint_raw), _mapping(staged_raw)
    require(checkpoint.get("checkpoint_version") == "MASTER_UNIFIED_V2"
            and checkpoint.get("master_pass_files") == 13
            and checkpoint.get("total_files") == 437
            and checkpoint.get("last_master_pass") == inventory[12]
            and checkpoint.get("next_file") == inventory[13]
            and checkpoint.get("processing_state") == "STOPPED_CONTROLLED"
            and "in_progress_parquet" in checkpoint and checkpoint["in_progress_parquet"] is None
            and checkpoint.get("new_parquet_started") is False,
            "TRANSITION_LEGACY_STATE")
    state = Path(sqlite_snapshot)
    sql_sha = checkpoint.get("state_sqlite_sha256")
    require(not state.is_symlink() and state.is_file() and 0 < state.stat().st_size <= 16_777_216
            and _pinned(state.read_bytes(), sql_sha, 16_777_216), "TRANSITION_SQLITE_PIN")
    try:
        with closing(sqlite3.connect(state.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
            require(db.execute("PRAGMA quick_check").fetchall() == [("ok",)], "TRANSITION_SQLITE_INVALID")
            rows = db.execute(
                "SELECT source_file, status, information_loss, unresolved_discrepancies, manifest_drive_id "
                "FROM master_files ORDER BY chronological_order").fetchall()
            artifacts = db.execute("SELECT source_file, drive_id, sha256 FROM artifact_commits").fetchall()
    except sqlite3.Error:
        raise Stop("TRANSITION_SQLITE_INVALID") from None
    # Guard against an accidental local snapshot replacement during read.
    require(_pinned(state.read_bytes(), sql_sha, 16_777_216), "TRANSITION_SQLITE_PIN")
    require([r[0] for r in rows] == list(inventory[:13])
            and all(r[1:4] == ("MASTER_PASS", 0, 0) and type(r[4]) is str and _ID.fullmatch(r[4]) for r in rows)
            and rows[-1][4] == checkpoint.get("last_manifest_drive_id"),
            "TRANSITION_LEGACY_CHAIN")
    indexed_days = {r[0] for r in artifacts}
    require(bool(artifacts) and indexed_days <= set(inventory[:13])
            and all(type(r[1]) is str and _ID.fullmatch(r[1]) and type(r[2]) is str
                    and _HASH.fullmatch(r[2]) for r in artifacts),
            "TRANSITION_DIRECT_ARTIFACTS")
    try:
        baseline = base64.b64decode(staged["base"], validate=True)
    except (KeyError, ValueError, TypeError):
        raise Stop("TRANSITION_QA_BASE") from None
    require(staged.get("schema") == "FUTODDS_MASTER_TX_QA_V1"
            and staged.get("base_sha256") == checkpoint_sha and baseline == checkpoint_raw
            and staged.get("inventory_sha256") == _digest(json.dumps(
                list(inventory), separators=(",", ":"), ensure_ascii=True).encode())
            and type(predecessor_sha) is str and _HASH.fullmatch(predecessor_sha)
            and staged.get("predecessor_sha256") == predecessor_sha, "TRANSITION_QA_BASE")
    entries = staged.get("pending_commits")
    require(type(entries) is list and len(entries) <= 424, "TRANSITION_QA_CHAIN")
    reserved = {r[4] for r in rows} | {r[1] for r in artifacts}
    for i, entry in enumerate(entries, 13):
        require(type(entry) is dict and entry.get("source") == inventory[i]
                and entry.get("status") == "CLONE_STAGED"
                and type(entry.get("manifest_id")) is str and _ID.fullmatch(entry["manifest_id"])
                and entry["manifest_id"] not in reserved
                and type(entry.get("manifest_sha256")) is str and _HASH.fullmatch(entry["manifest_sha256"]),
                "TRANSITION_QA_CHAIN")
        reserved.add(entry["manifest_id"])
    return {
        "status": "READ_ONLY_REHEARSAL", "production_write_authorized_by_report": False,
        "legacy_master_pass": 13, "legacy_artifact_count": len(artifacts),
        "legacy_indexed_days": len(indexed_days),
        "legacy_days_without_direct_index": [n for n in inventory[:13] if n not in indexed_days],
        "legacy_catalog_coverage": "INCOMPLETE_DIRECT_INDEX" if len(indexed_days) < 13 else "DIRECT_INDEX_PRESENT",
        "legacy_next_file": inventory[13], "staged_only_count": len(entries),
        "qa_next_file": inventory[13+len(entries)] if len(entries) < 424 else None,
        "legacy_route": "DIRECT_OBJECT", "staged_route": "VERIFIED_ARCHIVE_REQUIRED",
    }
