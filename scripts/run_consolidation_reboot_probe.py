#!/usr/bin/env python3
"""Persist an isolated staged consolidation and verify it after host reboot."""
from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from futodds.parquet_master.consolidation import (  # noqa: E402
    build_dry_run_plan,
    make_successor_run_id,
    sha256_json,
)
from futodds.parquet_master.consolidation_persistent import PersistentIsolatedBackend  # noqa: E402
from futodds.parquet_master.consolidation_transaction import (  # noqa: E402
    IsolatedConsolidationTransaction,
    TransactionConflict,
)

NOW = "2026-12-01T00:00:00Z"
PRECONDITION_SHA = "a" * 64
FENCING_TOKEN = 71


def _artifact(day: str, number: int) -> dict[str, Any]:
    return {
        "logical_name": f"product-{number:02d}",
        "physical_name": f"{day}-{number:02d}.parquet",
        "drive_file_id": f"isolated-fixture-{day}-{number}",
        "drive_url": f"https://drive.google.com/file/d/isolated-fixture-{day}-{number}/view",
        "logical_path": f"ISOLATED_FIXTURE/{day}",
        "size_bytes": 100 + number,
        "sha256": f"{number:064x}",
        "rows": 10 + number,
        "schema_version": "fixture-v1",
        "schema": {"x": {"type": "int64", "nullable": False}},
        "layout": {"format": "parquet", "partitioning": ["day"]},
        "semantics": {"grain": "one-row-per-isolated-fixture", "units": {}},
        "provenance": {"source": "generated-isolated-reboot-probe"},
        "role": "isolated-test-product",
        "dependencies": [],
        "verification_status": "VERIFIED",
        "verification_evidence": {
            "reference_reachable": True,
            "remote_readback": True,
            "sha256_verified": f"{number:064x}",
            "size_bytes_verified": 100 + number,
            "rows_verified": 10 + number,
            "verified_at_utc": NOW,
            "method": "generated-isolated-reboot-probe-readback",
        },
    }


def _snapshot() -> dict[str, Any]:
    return {
        "previous_run_id": "isolated:reboot-probe:previous",
        "successor_run_id": make_successor_run_id(
            "isolated-reboot-probe", nonce=uuid.UUID(int=71)
        ),
        "official_checkpoint_sha256": PRECONDITION_SHA,
        "official_sqlite_sha256": PRECONDITION_SHA,
        "official_manifest_set_sha256": PRECONDITION_SHA,
        "timestamps": {
            "payload_time": NOW,
            "drive_modified_time": NOW,
            "commit_time": NOW,
        },
        "days": {
            "2025-09-16": {
                "source_tier": "isolated-recertification-fixture",
                "artifacts": [_artifact("2025-09-16", 1)],
            },
            "2025-09-17": {
                "source_tier": "isolated-official-fixture",
                "artifacts": [_artifact("2025-09-17", i) for i in range(1, 17)],
            },
            "2025-09-18": {
                "source_tier": "isolated-normalized-lossless-fixture",
                "artifacts": [_artifact("2025-09-18", 1)],
            },
        },
    }


def _plan() -> dict[str, Any]:
    plan = build_dry_run_plan(_snapshot(), as_of_utc=NOW)
    if plan.get("verdict") != "PASS":
        raise TransactionConflict("deterministic isolated plan did not pass")
    return plan


def _write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _descriptor(workspace: Path, plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": "FUTODDS_ISOLATED_REBOOT_PROBE_V1",
        "phase": "PREPARED",
        "workspace": str(workspace.resolve()),
        "plan_sha256": plan["plan_sha256"],
        "precondition_hash": plan["precondition_hash"],
        "successor_run_id": _snapshot()["successor_run_id"],
        "fencing_token": FENCING_TOKEN,
        "official_master_written": False,
        "master_lock_acquired": False,
    }


def prepare(workspace: Path, descriptor_path: Path, report_path: Path) -> dict[str, Any]:
    plan = _plan()
    backend = PersistentIsolatedBackend(
        workspace, create=True,
        initial_state={"status": "BEFORE_REBOOT", "official": False},
    )
    transaction = IsolatedConsolidationTransaction(
        plan=plan, backend=backend, fencing_token=FENCING_TOKEN, timestamp_utc=NOW
    )
    transaction.stage(current_preconditions=plan["preconditions"])
    recovery = transaction.recover()
    if recovery != {"status": "STAGED", "next_action": "commit"}:
        raise TransactionConflict(f"expected STAGED before reboot, got {recovery}")
    descriptor = _descriptor(workspace, plan)
    _write(descriptor_path, descriptor)
    report = {**descriptor, "verdict": "PASS", "recovery": recovery}
    _write(report_path, report)
    return report


def verify(workspace: Path, descriptor_path: Path, report_path: Path) -> dict[str, Any]:
    descriptor = json.loads(descriptor_path.read_text(encoding="utf-8"))
    plan = _plan()
    expected = _descriptor(workspace, plan)
    if descriptor != expected:
        raise TransactionConflict("reboot probe descriptor mismatch")
    backend = PersistentIsolatedBackend(workspace)
    transaction = IsolatedConsolidationTransaction(
        plan=plan, backend=backend, fencing_token=FENCING_TOKEN, timestamp_utc=NOW
    )
    before = transaction.recover()
    if before != {"status": "STAGED", "next_action": "commit"}:
        raise TransactionConflict(f"expected persisted STAGED state, got {before}")
    committed = transaction.commit()
    reopened = PersistentIsolatedBackend(workspace)
    resumed = IsolatedConsolidationTransaction(
        plan=plan, backend=reopened, fencing_token=FENCING_TOKEN, timestamp_utc=NOW
    )
    after = resumed.recover()
    state = reopened.read_state().value
    if after.get("status") != "COMMITTED" or state.get("status") != "CONSOLIDATED":
        raise TransactionConflict("post-reboot commit verification failed")
    if len(state.get("manifests", [])) != 3 or len(state.get("artifact_commits", [])) != 18:
        raise TransactionConflict("post-reboot consolidated inventory mismatch")
    report = {
        **expected,
        "phase": "VERIFIED_AFTER_REBOOT",
        "verdict": "PASS",
        "before_recovery": before,
        "commit": committed,
        "after_recovery": after,
        "state_sha256": sha256_json(state),
        "manifest_count": 3,
        "artifact_commit_count": 18,
    }
    _write(report_path, report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "verify"))
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--descriptor", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        result = (
            prepare(args.workspace, args.descriptor, args.report)
            if args.phase == "prepare"
            else verify(args.workspace, args.descriptor, args.report)
        )
    except (OSError, ValueError, json.JSONDecodeError, TransactionConflict) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
