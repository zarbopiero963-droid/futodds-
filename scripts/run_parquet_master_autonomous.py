#!/usr/bin/env python3
"""Persistent isolated-only autonomous Parquet MASTER supervisor.

Refuses official Codex folders and refuses production/takeover. Use only
against an isolated Drive root. See docs/PARQUET_MASTER_AUTONOMOUS_RUNNER.md
and docs/PARQUET_MASTER_PHASE2_RUNBOOK.md.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from futodds.parquet_master.autonomous import AutonomousConfig, AutonomousSupervisor
from futodds.parquet_master.config import (
    CODEX_RESERVED_FOLDER_IDS, CROSS_FILE_GATE, DRIVE_RESTORE_GATE, INTRA_GATES,
    ORIGINAL_PARQUET_FOLDER_ID, RESERVED_CHECKPOINT_NAME,
)
from futodds.parquet_master.errors import IsolatedModeError
from futodds.parquet_master.workers import DEFAULT_TARGET_WORKERS



def validate_selected_checkpoint(work_dir: Path, selected_days: list[str]) -> int:
    """A bounded trial succeeds only with positive evidence for each requested day."""
    import re
    from datetime import date

    names = [name if name.endswith(".parquet") else name + ".parquet" for name in selected_days]
    if not names or len(set(names)) != len(names):
        raise ValueError("trial has no days or duplicate requested days")
    if any(not re.fullmatch(r"\d{4}-\d{2}-\d{2}\.parquet", name) for name in names):
        raise ValueError("invalid trial day name")
    dates = [date.fromisoformat(name[:-8]) for name in names]
    if any((b - a).days != 1 for a, b in zip(dates, dates[1:])):
        raise ValueError("trial days must be chronological and consecutive")
    data = json.loads((work_dir / RESERVED_CHECKPOINT_NAME).read_text(encoding="utf-8-sig"))
    if data.get("mode") != "isolated" or data.get("blocked"):
        raise ValueError("a clean isolated checkpoint is required")
    entries = [e for e in data.get("committed", []) if not e.get("preserved")]
    if [e.get("source_file") for e in entries] != names:
        raise ValueError("checkpoint does not contain exactly the requested fresh commits")
    count = 0
    is_digest = lambda s: isinstance(s, str) and re.fullmatch(r"[a-f0-9]{64}", s) is not None
    for e in entries:
        day = e["source_file"]
        gates = e.get("evidence") or {}
        if (
            e.get("status") != "MASTER_PASS"
            or not is_digest(e.get("source_sha256"))
            or e.get("official_intra_file_pass") is not True
            or any(gates.get("intra_gates", {}).get(g) is not True for g in INTRA_GATES)
            or any(e.get(g) is not True or gates.get(g) is not True for g in (CROSS_FILE_GATE, DRIVE_RESTORE_GATE))
        ):
            raise ValueError(f"{day}: required gate or source digest missing")
        restore = e.get("drive_restore") or {}
        products = restore.get("products") or []
        if restore.get(DRIVE_RESTORE_GATE) is not True or not products or gates.get("n_products_verified") != len(products):
            raise ValueError(f"{day}: missing complete restore evidence")
        if len({p.get("file_id") for p in products}) != len(products):
            raise ValueError(f"{day}: duplicate restore product id")
        for p in products:
            if (
                not p.get("file_id") or not p.get("logical_name")
                or not isinstance(p.get("bytes"), int) or p["bytes"] <= 0
                or p.get(DRIVE_RESTORE_GATE) is not True
                or not is_digest(p.get("local_sha256"))
                or p["local_sha256"] != p.get("remote_sha256")
            ):
                raise ValueError(f"{day}: invalid product restore receipt")
        count += len(products)
    return count


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Isolated autonomous Parquet MASTER supervisor")
    p.add_argument("--work-dir", required=True)
    p.add_argument("--isolated-root-folder-id", required=True)
    p.add_argument("--originals-folder-id", default=ORIGINAL_PARQUET_FOLDER_ID)
    p.add_argument("--workers", type=int, default=DEFAULT_TARGET_WORKERS)
    p.add_argument("--poll-sec", type=float, default=15.0)
    p.add_argument("--max-cycles", type=int, default=None)
    p.add_argument("--isolated-lease-seconds", type=int, default=None)
    p.add_argument("--max-files", type=int, default=None)
    p.add_argument("--days", default=None)
    p.add_argument("--handover", default=None, help="V2 handover record path (required on the production path)")
    p.add_argument("--successor-run-id", default=None, dest="successor_run_id")
    p.add_argument("--handover-ledger", default=None)
    p.add_argument("--receipt-folder-id", default=None)
    p.add_argument("--authorize-production", action="store_true", default=False,
                   help="Refused. Productive transfer is not authorized.")
    args = p.parse_args(argv)
    if args.isolated_root_folder_id in CODEX_RESERVED_FOLDER_IDS:
        print("refusing official Codex reserved folder", file=sys.stderr)
        return 2
    if args.isolated_lease_seconds is not None and (
        args.handover or args.authorize_production or not 120 <= args.isolated_lease_seconds <= 600
    ):
        p.error("--isolated-lease-seconds requires an isolated trial without handover and a value 120–600")
    selected = [s.strip() for s in args.days.split(",") if s.strip()] if args.days else None
    cfg = AutonomousConfig(
        work_dir=Path(args.work_dir),
        isolated_root_folder_id=args.isolated_root_folder_id,
        originals_folder_id=args.originals_folder_id,
        workers=args.workers,
        poll_sec=args.poll_sec,
        max_cycles=args.max_cycles,
        max_files=args.max_files,
        isolated_lease_seconds=args.isolated_lease_seconds,
        selected_days=selected,
        authorize_production=bool(args.authorize_production),
        successor_run_id=args.successor_run_id,
        handover_path=args.handover,
        handover_ledger_path=args.handover_ledger,
        receipt_folder_id=args.receipt_folder_id,
    )
    try:
        result = AutonomousSupervisor(cfg).supervise(stop_when_idle=True)
    except IsolatedModeError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2
    errors = result.get("errors") or []
    if errors:
        print(json.dumps({"ok": False, "result": result}, indent=2, default=str))
        return 2
    if selected:
        try:
            n_verified = validate_selected_checkpoint(Path(args.work_dir), selected)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            print(json.dumps({"ok": False, "error": str(exc), "result": result}, indent=2, default=str))
            return 2
        result["verified_selected_days"] = selected
        result["verified_selected_products"] = n_verified
    print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
