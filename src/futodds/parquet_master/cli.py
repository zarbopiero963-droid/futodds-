"""CLI for ``python -m futodds.parquet_master``.

Default mode is isolated / read-only with respect to Codex MASTER. Production
lock acquisition requires ``--authorize-takeover`` and will still refuse an
active non-expired or corrupt Codex lock. The autonomous ``run`` command uses
``GoogleDriveStore`` (never a silent LocalDirStore fallback).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from futodds.parquet_master.checkpoint import (
    DEFAULT_RESUME_FROM,
    CheckpointStore,
)
from futodds.parquet_master.config import ORIGINAL_PARQUET_FOLDER_ID, RESERVED_CHECKPOINT_NAME
from futodds.parquet_master.lock import MasterLock, inspect_lock
from futodds.parquet_master.process import process_one
from futodds.parquet_master.workers import DEFAULT_TARGET_WORKERS, plan_workers, file_sizes_from_paths


def _dumps(payload: object) -> str:
    return json.dumps(payload, indent=2, default=str)


def cmd_inspect_lock(args: argparse.Namespace) -> int:
    view = inspect_lock(Path(args.lock))
    print(_dumps(view.to_dict()))
    return 1 if view.corrupt else 0



def cmd_reconcile_codex(args: argparse.Namespace) -> int:
    """Read-only dry-run import of an official Codex checkpoint snapshot."""
    ckpt = json.loads(Path(args.checkpoint_json).read_text(encoding="utf-8"))
    listing = _load_listing(args.lossless_listing)
    dest = Path(args.output_checkpoint) if args.output_checkpoint else Path(args.checkpoint_json).with_name(
        "RECONCILE_DRY_RUN_CHECKPOINT.json"
    )
    store = CheckpointStore(dest, mode="isolated", allow_reserved_name=True)
    summary = store.import_codex_state(ckpt, lossless_listing=listing, dry_run=True)
    if args.report:
        Path(args.report).write_text(_dumps(summary) + "\n", encoding="utf-8")
    print(_dumps(summary))
    if summary.get("lost_certified"):
        return 2
    return 0

def cmd_plan_workers(args: argparse.Namespace) -> int:
    sizes = []
    if args.file:
        sizes = file_sizes_from_paths(Path(p) for p in args.file)
    elif args.size:
        sizes = [int(s) for s in args.size]
    plan = plan_workers(
        sizes,
        requested=args.workers,
        available_ram=args.available_ram,
        free_disk=args.free_disk,
    )
    print(_dumps(plan.to_dict()))
    return 0 if not plan.suspended else 3


def cmd_process(args: argparse.Namespace) -> int:
    result = process_one(Path(args.source), Path(args.work_dir), force=args.force)
    print(_dumps({
        "source_file": result["source_file"],
        "status": result["status"],
        "official_intra_file_pass": result["official_intra_file_pass"],
        "gates": result["certification"]["gates"],
        "codex_master_written": result.get("codex_master_written"),
    }))
    return 0 if result.get("official_intra_file_pass") else 2


def _load_listing(path: str | None):
    if not path:
        return None
    listing = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(listing, dict):
        listing = listing.get("days") or listing.get("listing") or listing
    return listing


def cmd_resume(args: argparse.Namespace) -> int:
    store = CheckpointStore(
        Path(args.checkpoint),
        mode=args.mode,
        allow_reserved_name=args.allow_reserved_name,
    )
    if args.import_codex:
        ckpt = json.loads(Path(args.import_codex).read_text(encoding="utf-8"))
        listing = _load_listing(args.lossless_listing)
        summary = store.import_codex_state(
            ckpt, lossless_listing=listing, dry_run=bool(getattr(args, "dry_run", False)),
        )
        print(_dumps(summary))
        return 0
    if args.seed_codex_history:
        store.seed_codex_history()
    print(_dumps({
        "checkpoint": str(store.path),
        "mode": store.mode,
        "resume_from": store.next_resume_file(),
        "committed": store.committed_files(),
        "recertify_queue": store.recertify_queue(),
        "codex_certified_days_preserved": store.data.get("codex_certified_days_preserved"),
    }))
    return 0


def cmd_acquire_lock(args: argparse.Namespace) -> int:
    lock = MasterLock(
        Path(args.lock),
        mode=args.mode,
        holder=args.holder,
        lease_seconds=args.lease_seconds,
    )
    payload = lock.acquire(
        authorize_takeover=args.authorize_takeover,
        target_file=args.target_file,
        master_pass_files_before=args.master_pass_files_before,
    )
    print(_dumps(payload))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    from futodds.parquet_master.drive import GoogleDriveStore
    from futodds.parquet_master.runner import ArchiveRunner, RunConfig

    isolated_id = args.isolated_root_folder_id
    authorize = bool(args.authorize_takeover)
    mode = "takeover" if authorize and not isolated_id else "isolated"
    store = GoogleDriveStore.from_env(
        isolated_id or args.root_folder_id,
        isolated=mode == "isolated",
        authorize_codex=authorize and not isolated_id,
    )
    checkpoint_doc = None
    listing = None
    if args.import_codex:
        checkpoint_doc = json.loads(Path(args.import_codex).read_text(encoding="utf-8"))
    if args.lossless_listing:
        raw = json.loads(Path(args.lossless_listing).read_text(encoding="utf-8"))
        listing = raw.get("days") if isinstance(raw, dict) else raw
    selected = None
    if args.days:
        selected = [s.strip() for s in args.days.split(",") if s.strip()]
    cfg = RunConfig(
        store=store,
        work_dir=Path(args.work_dir),
        originals_folder_id=args.originals_folder_id,
        isolated_root_folder_id=isolated_id,
        authorize_takeover=authorize,
        resume=args.resume,
        workers=args.workers,
        selected_days=selected,
        max_files=args.max_files,
        import_codex=bool(checkpoint_doc is not None),
        codex_checkpoint=checkpoint_doc,
        lossless_listing=listing,
        mode=mode,
        successor_run_id=getattr(args, "successor_run_id", None),
        handover_path=getattr(args, "handover", None),
        handover_ledger_path=getattr(args, "handover_ledger", None),
        receipt_folder_id=getattr(args, "receipt_folder_id", None),
    )
    result = ArchiveRunner(cfg).run()
    print(_dumps(result))
    return 0 if not result.get("errors") else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m futodds.parquet_master",
        description="10-gate adaptive Parquet MASTER certification pipeline. "
        "Default mode is isolated and will not touch Codex MASTER.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("inspect-lock", help="Read-only inspection of a MASTER_LOCK.json")
    s.add_argument("--lock", required=True)
    s.set_defaults(func=cmd_inspect_lock)

    s = sub.add_parser("plan-workers", help="Print the RAM- and disk-safe worker plan")
    s.add_argument("--workers", type=int, default=DEFAULT_TARGET_WORKERS)
    s.add_argument("--available-ram", type=int, default=None, help="Override available RAM in bytes")
    s.add_argument("--free-disk", type=int, default=None, help="Override free disk in bytes")
    s.add_argument("--file", action="append", default=[], help="Local source file to measure")
    s.add_argument("--size", action="append", default=[], help="Explicit file size in bytes")
    s.set_defaults(func=cmd_plan_workers)

    s = sub.add_parser("process", help="Ingest + certify one local daily Parquet (isolated work dir)")
    s.add_argument("--source", required=True)
    s.add_argument("--work-dir", required=True)
    s.add_argument("--force", action="store_true", default=True)
    s.set_defaults(func=cmd_process)

    s = sub.add_parser("resume", help="Show the next file to process from a checkpoint")
    s.add_argument("--checkpoint", required=True)
    s.add_argument("--mode", default="isolated", choices=("isolated", "takeover"))
    s.add_argument("--allow-reserved-name", action="store_true")
    s.add_argument("--seed-codex-history", action="store_true")
    s.add_argument("--import-codex", default=None, help="Path to a read-only Codex MASTER_CHECKPOINT.json snapshot")
    s.add_argument("--lossless-listing", default=None, help="Path to a read-only LOSSLESS_PRODUCTS listing JSON")
    s.add_argument("--dry-run", action="store_true", help="Import Codex state without persisting a checkpoint")
    s.set_defaults(func=cmd_resume)

    s = sub.add_parser(
        "acquire-lock",
        help="Acquire a lock. Production MASTER_LOCK.json requires --authorize-takeover "
        "and still refuses an active non-expired or corrupt lock.",
    )
    s.add_argument("--lock", required=True)
    s.add_argument("--mode", default="isolated", choices=("isolated", "takeover"))
    s.add_argument("--authorize-takeover", action="store_true", default=False)
    s.add_argument("--holder", default="GROK_PARQUET_MASTER")
    s.add_argument("--lease-seconds", type=int, default=7200)
    s.add_argument("--target-file", default="2025-09-16.parquet")
    s.add_argument("--master-pass-files-before", type=int, default=11)
    s.set_defaults(func=cmd_acquire_lock)

    s = sub.add_parser(
        "run",
        aliases=["run-archive"],
        help="Autonomous archive run: discover originals, import Codex history, "
        "acquire a distributed Drive lock, process with an adaptive pool, "
        "upload + SHA-256 restore every product, enforce all 10 gates, "
        "commit chronologically and resume after interruption.",
    )
    s.add_argument("--work-dir", required=True)
    s.add_argument("--isolated-root-folder-id", default=None,
                   help="Isolated Drive folder for lock, checkpoint and products (E2E).")
    s.add_argument("--root-folder-id", default=None,
                   help="Production Drive root (requires --authorize-takeover).")
    s.add_argument("--originals-folder-id", default=ORIGINAL_PARQUET_FOLDER_ID)
    s.add_argument("--authorize-takeover", action="store_true", default=False)
    s.add_argument("--resume", action="store_true", default=True)
    s.add_argument("--workers", type=int, default=DEFAULT_TARGET_WORKERS)
    s.add_argument("--days", default=None, help="Comma-separated YYYY-MM-DD.parquet subset")
    s.add_argument("--max-files", type=int, default=None)
    s.add_argument("--handover", default=None, help="Path to the V2 Codex handover record (required on the production path)")
    s.add_argument("--successor-run-id", default=None, dest="successor_run_id",
                   help="Must match successor_run_id in the handover record; the runner will not invent a new run_id")
    s.add_argument("--handover-ledger", default=None, help="Local consumed-nonce ledger path")
    s.add_argument("--receipt-folder-id", default=None, help="Shared store folder for create-only nonce receipts")
    s.add_argument("--import-codex", default=None, help="Local read-only snapshot of Codex MASTER_CHECKPOINT.json")
    s.add_argument("--lossless-listing", default=None, help="Local read-only LOSSLESS_PRODUCTS listing JSON")
    s.set_defaults(func=cmd_run)

    s = sub.add_parser(
        "reconcile-codex",
        help="Read-only dry-run import of official Codex checkpoint + LOSSLESS listing. Never writes Drive.",
    )
    s.add_argument("--checkpoint-json", required=True, help="Local snapshot of official MASTER_CHECKPOINT.json")
    s.add_argument("--lossless-listing", required=True, help="Local snapshot of the official LOSSLESS listing")
    s.add_argument("--output-checkpoint", default=None, help="Local path used only as an in-memory store name")
    s.add_argument("--report", default=None, help="Write the dry-run JSON report here")
    s.set_defaults(func=cmd_reconcile_codex)

    return p


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
