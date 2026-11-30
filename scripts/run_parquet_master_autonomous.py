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
from futodds.parquet_master.config import CODEX_RESERVED_FOLDER_IDS, ORIGINAL_PARQUET_FOLDER_ID
from futodds.parquet_master.errors import IsolatedModeError
from futodds.parquet_master.workers import DEFAULT_TARGET_WORKERS


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Isolated autonomous Parquet MASTER supervisor")
    p.add_argument("--work-dir", required=True)
    p.add_argument("--isolated-root-folder-id", required=True)
    p.add_argument("--originals-folder-id", default=ORIGINAL_PARQUET_FOLDER_ID)
    p.add_argument("--workers", type=int, default=DEFAULT_TARGET_WORKERS)
    p.add_argument("--poll-sec", type=float, default=15.0)
    p.add_argument("--max-cycles", type=int, default=None)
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
    selected = [s.strip() for s in args.days.split(",") if s.strip()] if args.days else None
    cfg = AutonomousConfig(
        work_dir=Path(args.work_dir),
        isolated_root_folder_id=args.isolated_root_folder_id,
        originals_folder_id=args.originals_folder_id,
        workers=args.workers,
        poll_sec=args.poll_sec,
        max_cycles=args.max_cycles,
        max_files=args.max_files,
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
    print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
