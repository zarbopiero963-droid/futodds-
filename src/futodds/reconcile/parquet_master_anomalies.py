"""Read-only Parquet MASTER anomaly inventory and verification plan.

HARD RULES
- This module must not write MASTER_LOCK.json, MASTER_CHECKPOINT.json,
  ingest_state.json, or any file in Drive MASTER.
- Physical absence of a duplicate product is not automatically a MASTER
  failure: referenced artefacts must be completeness-checked first.
- Independent verification runs only when the exclusive Parquet MASTER
  lock is free (and not renewed).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Iterable, Literal, Mapping

Severity = Literal["INFO", "WARNING", "ANOMALY"]
Action = Literal["VERIFY_WHEN_LOCK_FREE", "DOCUMENT_ONLY", "DO_NOT_MUTATE"]


@dataclass(frozen=True)
class Anomaly:
    anomaly_id: str
    title: str
    severity: Severity
    observed: str
    interpretation: str
    planned_action: str
    action_class: Action
    writes_master: bool = False


# Inventory from the Phase 1 reconnaissance (2026-11-30, Europe/Rome),
# verified on real artefacts, without re-running MASTER gates.
ANOMALIES: tuple[Anomaly, ...] = (
    Anomaly(
        anomaly_id="A1_2025_09_16_REFERENCE_CERTIFICATION",
        title="2025-09-16 certified by reference, not by a standard LOSSLESS package",
        severity="ANOMALY",
        observed=(
            "MASTER_CHECKPOINT.json declared 11 MASTER PASS files, last "
            "2025-09-26.parquet. Ten days (2025-09-17..2025-09-26) have a "
            "standard LOSSLESS + Codex manifest package. 2025-09-16 is only "
            "a REFERENCE_GROK_PRODUCTS_NO_PHYSICAL_DUPLICATION pointer into "
            "NORMALIZED products. Absence of a physical duplicate is not by "
            "itself a MASTER failure."
        ),
        interpretation=(
            "Reclassify 2025-09-16 only after an independent completeness "
            "check of the referenced products (row counts, schema, SHA-256, "
            "lossless round-trip, remote presence). Until then keep the "
            "status as reference-certified / PARTIAL, not as a silent FAIL."
        ),
        planned_action=(
            "When the exclusive MASTER lock is free: read the 2025-09-16 "
            "reference manifest, locate the NORMALIZED artefacts, verify "
            "hashes and completeness, and only then decide PASS / PARTIAL / "
            "FAIL. Do not copy or rewrite MASTER products in the same step "
            "as the verification unless a later authorised plan says so."
        ),
        action_class="VERIFY_WHEN_LOCK_FREE",
    ),
    Anomaly(
        anomaly_id="A2_INGEST_STATE_INCONSISTENT",
        title="ingest_state.json disagrees with MASTER_CHECKPOINT.json",
        severity="ANOMALY",
        observed=(
            "INDEXES/ingest_state.json (mtime 2026-11-30 11:14 Europe/Rome) "
            "contained only the 2025-09-26 entry and still reported "
            "audit_status=MASTER_AUDIT_PENDING and drive_verified=NOT_STARTED, "
            "contradicting the checkpoint and the 2025-09-26 manifest."
        ),
        interpretation=(
            "ingest_state is not a reliable restart cursor today. The "
            "authoritative live files are MASTER_CHECKPOINT.json and "
            "MASTER_LOCK.json. Do not 'fix' ingest_state while Codex is writing."
        ),
        planned_action=(
            "When the lock is free: snapshot ingest_state.json, "
            "MASTER_CHECKPOINT.json and the day manifests; produce a "
            "reconciliation diff; propose a single-writer repair. No in-place "
            "edit in this module."
        ),
        action_class="VERIFY_WHEN_LOCK_FREE",
    ),
    Anomaly(
        anomaly_id="A3_DUPLICATE_INDEX_FILENAMES",
        title="Duplicate filenames inside INDEXES",
        severity="ANOMALY",
        observed=(
            "INDEXES contains files with the same name (legacy day indexes "
            "mixed with current registries). Registries such as "
            "match_registry / team_registry / field_paths.json were updated "
            "on 2026-11-30 11:14 Europe/Rome and coexist with older copies."
        ),
        interpretation=(
            "Name collisions make it unsafe to treat INDEXES as a unique key "
            "space. Downstream readers may open the wrong generation."
        ),
        planned_action=(
            "When the lock is free: inventory every INDEXES object by "
            "id, name, size, mtime and sha256; group duplicates; keep all "
            "objects; recommend a disambiguation layout (e.g. generation "
            "prefix) without deleting legacy files."
        ),
        action_class="VERIFY_WHEN_LOCK_FREE",
    ),
    Anomaly(
        anomaly_id="A4_LEGACY_MIXED_WITH_MASTER",
        title="Legacy / derived products mixed with MASTER products",
        severity="WARNING",
        observed=(
            "NORMALIZED/PARTITIONS, 03_LEGACY, GROK_VPS_HANDOVER artefacts, "
            "and DW CHECKPOINTS/*.parquet.json.gz (including non-contiguous "
            "sampled dates such as 2025-10-01, 10-05, 12-25, 2026-11-25) "
            "coexist with PREMATCH_INTELLIGENCE/MASTER lossless products. "
            "Issue #7 and STATUS_SNAPSHOT from 28/11/2026 are stale relative "
            "to the live checkpoint (they stopped at five DRIVE_VERIFIED days)."
        ),
        interpretation=(
            "Legacy artefacts are potentially reusable (DERIVED_NOT_MASTER) "
            "but must not be confused with MASTER PASS certification."
        ),
        planned_action=(
            "Document lineage (source folder, sha256, role) for every mixed "
            "artefact. Do not promote legacy products to MASTER PASS without "
            "a full gate. Do not delete originals."
        ),
        action_class="DOCUMENT_ONLY",
    ),
)


PLAN_STEPS: tuple[dict[str, Any], ...] = (
    {
        "step": 1,
        "name": "Confirm the exclusive Parquet MASTER lock is free",
        "detail": (
            "Re-read MASTER_LOCK.json and MASTER_CHECKPOINT.json. Proceed only "
            "if there is no active foreign lease (including a renewed Codex "
            "lock). Never acquire a Grok lock on the Parquet MASTER in the "
            "CSV/API/science pipeline."
        ),
    },
    {
        "step": 2,
        "name": "Snapshot, do not mutate",
        "detail": (
            "Copy identifiers, sizes, mtimes and checksums of checkpoint, "
            "lock, ingest_state, manifests, INDEXES and the 2025-09-16 "
            "reference into a Grok-owned reconciliation report (CSV_MASTER "
            "AUDIT or GitHub docs). No writes under Drive MASTER."
        ),
    },
    {
        "step": 3,
        "name": "Verify 2025-09-16 referenced products for completeness",
        "detail": (
            "Follow REFERENCE_GROK_PRODUCTS_NO_PHYSICAL_DUPLICATION to the "
            "NORMALIZED artefacts. Check presence, row counts, schema, "
            "SHA-256 and lossless completeness BEFORE any reclassification."
        ),
    },
    {
        "step": 4,
        "name": "Diff ingest_state against the checkpoint and manifests",
        "detail": "Produce a field-level inconsistency report. Repair is a later, authorised, single-writer change.",
    },
    {
        "step": 5,
        "name": "Inventory INDEXES duplicates and legacy/MASTER mixing",
        "detail": "Group by filename, keep all objects, recommend disambiguation, do not delete.",
    },
    {
        "step": 6,
        "name": "Publish the reconciliation report",
        "detail": "Update GitHub documentation / issue #7. Leave Codex checkpoints untouched.",
    },
)


class MasterWriteAttemptError(RuntimeError):
    """Raised if a caller tries to use this module to write MASTER artefacts."""


FORBIDDEN_MASTER_NAMES = frozenset(
    {
        "MASTER_LOCK.json",
        "MASTER_CHECKPOINT.json",
        "MASTER_STATE.sqlite",
        "ingest_state.json",
    }
)


def anomalies() -> list[dict[str, Any]]:
    return [asdict(item) for item in ANOMALIES]


def plan() -> list[dict[str, Any]]:
    return list(PLAN_STEPS)


def refuse_master_write(path: str) -> None:
    """Guard used by tests and callers: this verifier is read-only."""
    name = path.replace("\\", "/").split("/")[-1]
    lowered = path.replace("\\", "/").lower()
    if name in FORBIDDEN_MASTER_NAMES or "/master/" in lowered or lowered.endswith("/master"):
        raise MasterWriteAttemptError(
            f"Refusing to write {path!r}: Parquet MASTER artefacts are off-limits "
            "to the Grok CSV/API/science pipeline."
        )


def evaluate_snapshot(snapshot: Mapping[str, Any]) -> dict[str, Any]:
    """Pure evaluation of a caller-provided snapshot (no I/O, no writes).

    Expected optional keys: lock_active, lock_owner, checkpoint_last,
    checkpoint_declared_pass, ingest_state_status, reference_only_days,
    standard_lossless_days, indexes_duplicate_names.
    """
    findings: list[str] = []
    if snapshot.get("lock_active"):
        findings.append(
            f"Lock is active (owner={snapshot.get('lock_owner')}). "
            "Verification must wait."
        )
    ref_days = list(snapshot.get("reference_only_days") or [])
    if "2025-09-16" in ref_days or "2025-09-16.parquet" in ref_days:
        findings.append(
            "2025-09-16 is still reference-certified; completeness of "
            "referenced products is not yet independently verified."
        )
    ingest = snapshot.get("ingest_state_status")
    if ingest and ingest != snapshot.get("checkpoint_status"):
        findings.append(
            "ingest_state status does not match the checkpoint status "
            f"({ingest!r} vs {snapshot.get('checkpoint_status')!r})."
        )
    dupes = snapshot.get("indexes_duplicate_names") or []
    if dupes:
        findings.append(f"INDEXES still has duplicate names: {list(dupes)}")
    return {
        "ready_to_verify": not bool(snapshot.get("lock_active")),
        "findings": findings,
        "anomalies": anomalies(),
        "plan": plan(),
        "writes_master": False,
    }
