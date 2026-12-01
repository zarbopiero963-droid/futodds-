"""Deterministic, storage-agnostic dry-run planner for 2025-09-16..18.

This module never opens Drive, SQLite, checkpoints or MASTER_LOCK.  It only
validates supplied metadata snapshots and emits a machine-readable plan.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

PLAN_SCHEMA = "FUTODDS_MASTER_CONSOLIDATION_PLAN_V1"
TARGET_DAYS = ("2025-09-16", "2025-09-17", "2025-09-18")
REQUIRED_ARTIFACT_FIELDS = (
    "logical_name", "physical_name", "drive_file_id", "drive_url",
    "logical_path", "size_bytes", "sha256", "rows", "schema_version",
    "schema", "provenance", "role", "dependencies", "verification_status",
)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
RUN_ID_RE = re.compile(r"^successor:[a-zA-Z0-9._-]+:[0-9a-f-]{36}$")


class ConsolidationPlanError(ValueError):
    """The snapshot cannot safely produce an applicable plan."""


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def _utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ConsolidationPlanError(f"{field} must be an RFC3339 UTC timestamp ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ConsolidationPlanError(f"{field} is not a valid RFC3339 timestamp") from exc
    if parsed.tzinfo != timezone.utc:
        raise ConsolidationPlanError(f"{field} is not UTC")
    return parsed


def make_successor_run_id(holder: str, *, nonce: uuid.UUID | None = None) -> str:
    """Create an identifier; generation alone never authorises apply."""
    if not holder or not re.fullmatch(r"[a-zA-Z0-9._-]+", holder):
        raise ConsolidationPlanError("successor holder is empty or unsafe")
    return f"successor:{holder}:{nonce or uuid.uuid4()}"


def validate_successor_run_id(run_id: str, previous_run_id: str) -> None:
    if not isinstance(run_id, str) or not RUN_ID_RE.fullmatch(run_id):
        raise ConsolidationPlanError("successor_run_id is empty or malformed")
    if not previous_run_id or run_id == previous_run_id:
        raise ConsolidationPlanError("successor_run_id must be linked to and distinct from previous_run_id")


def _artifact_errors(artifact: Mapping[str, Any], day: str) -> list[str]:
    logical = artifact.get("logical_name", "<unnamed>")
    errors = [
        f"{day}:{logical}:missing:{field}"
        for field in REQUIRED_ARTIFACT_FIELDS
        if field not in artifact or artifact[field] in (None, "")
    ]
    digest = artifact.get("sha256")
    if digest and (not isinstance(digest, str) or not SHA256_RE.fullmatch(digest)):
        errors.append(f"{day}:{logical}:invalid:sha256")
    if artifact.get("verification_status") != "VERIFIED":
        errors.append(f"{day}:{logical}:not-verified")
    if not isinstance(artifact.get("schema"), Mapping):
        errors.append(f"{day}:{logical}:invalid:schema")
    if not isinstance(artifact.get("dependencies"), list):
        errors.append(f"{day}:{logical}:invalid:dependencies")
    return errors


def build_dry_run_plan(
    snapshot: Mapping[str, Any],
    *,
    as_of_utc: str,
    clock_skew_tolerance_seconds: int = 300,
) -> dict[str, Any]:
    """Return a deterministic no-write plan; incomplete evidence is BLOCKED."""
    as_of = _utc(as_of_utc, "as_of_utc")
    if clock_skew_tolerance_seconds < 0:
        raise ConsolidationPlanError("clock skew tolerance cannot be negative")
    validate_successor_run_id(
        str(snapshot.get("successor_run_id") or ""),
        str(snapshot.get("previous_run_id") or ""),
    )
    errors: list[str] = []
    days = snapshot.get("days")
    if not isinstance(days, Mapping):
        raise ConsolidationPlanError("days must be an object")
    errors.extend(f"unexpected-day:{day}" for day in sorted(set(days) - set(TARGET_DAYS)))
    errors.extend(f"missing-day:{day}" for day in sorted(set(TARGET_DAYS) - set(days)))

    normalized_days: list[dict[str, Any]] = []
    for day in TARGET_DAYS:
        record = days.get(day)
        if not isinstance(record, Mapping):
            continue
        artifacts = record.get("artifacts")
        if not isinstance(artifacts, Sequence) or isinstance(artifacts, (str, bytes)):
            errors.append(f"{day}:artifacts-not-array")
            artifacts = []
        if day == "2025-09-17" and len(artifacts) != 16:
            errors.append(f"{day}:expected-16-artifacts:actual-{len(artifacts)}")
        ordered = sorted(
            (dict(item) for item in artifacts if isinstance(item, Mapping)),
            key=lambda item: (str(item.get("logical_name")), str(item.get("drive_file_id"))),
        )
        if len(ordered) != len(artifacts):
            errors.append(f"{day}:non-object-artifact")
        seen: set[str] = set()
        for artifact in ordered:
            errors.extend(_artifact_errors(artifact, day))
            logical = str(artifact.get("logical_name"))
            if logical in seen:
                errors.append(f"{day}:duplicate-logical-name:{logical}")
            seen.add(logical)
        normalized_days.append({
            "day": day,
            "source_tier": record.get("source_tier"),
            "artifacts": ordered,
        })

    times = snapshot.get("timestamps") or {}
    if not isinstance(times, Mapping):
        errors.append("timestamps-not-object")
        times = {}
    parsed_times: dict[str, str] = {}
    for name in ("payload_time", "drive_modified_time", "commit_time"):
        try:
            stamp = _utc(str(times.get(name) or ""), name)
            parsed_times[name] = stamp.isoformat().replace("+00:00", "Z")
            if abs((stamp - as_of).total_seconds()) > clock_skew_tolerance_seconds:
                errors.append(f"clock-skew:{name}")
        except ConsolidationPlanError as exc:
            errors.append(str(exc))

    preconditions = {
        "official_checkpoint_sha256": snapshot.get("official_checkpoint_sha256"),
        "official_sqlite_sha256": snapshot.get("official_sqlite_sha256"),
        "official_manifest_set_sha256": snapshot.get("official_manifest_set_sha256"),
        "previous_run_id": snapshot.get("previous_run_id"),
        "successor_run_id": snapshot.get("successor_run_id"),
        "pr16_approved_required": True,
        "authorised_vps_required": True,
        "valid_lock_required_at_apply": True,
    }
    for name in (
        "official_checkpoint_sha256",
        "official_sqlite_sha256",
        "official_manifest_set_sha256",
    ):
        if not isinstance(preconditions[name], str) or not SHA256_RE.fullmatch(preconditions[name]):
            errors.append(f"invalid-precondition:{name}")
    verdict = "PASS" if not errors else "BLOCKED"
    body = {
        "schema": PLAN_SCHEMA,
        "mode": "dry-run",
        "official_writes": False,
        "as_of_utc": as_of_utc,
        "clock_skew_tolerance_seconds": clock_skew_tolerance_seconds,
        "verdict": verdict,
        "errors": sorted(set(errors)),
        "expected": {"days": list(TARGET_DAYS), "artifacts_2025_09_17": 16},
        "actual": {"days": normalized_days, "timestamps": parsed_times},
        "preconditions": preconditions,
        "precondition_hash": sha256_json(preconditions),
        "mutations": [] if verdict != "PASS" else [
            "stage-self-contained-manifests",
            "rebuild-artifact-commits",
            "compare-manifest-sqlite-checkpoint",
            "atomic-promote-staged-state",
        ],
        "rollback_plan": [
            "verify-journal-tail",
            "restore-precondition-state-by-hash",
            "verify-rollback-hash",
        ],
        "apply_enabled": False,
    }
    body["plan_sha256"] = sha256_json(body)
    return body
