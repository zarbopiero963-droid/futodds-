#!/usr/bin/env python3
"""Real double-acquire of a free lock in the isolated Drive subfolder PL16_LOCK_CAS_E2E.

Never touches official Codex folders, and never overwrites the released
7-day E2E lock/checkpoint in PL11_E2E_ISOLATED_7DAYS.

Usage:
  export FUTODDS_DRIVE_BRIDGE_DIR=/path/to/spool
  python scripts/run_isolated_lock_cas_e2e.py \\
      --folder-id 1ubH6n7PEqUEnIKVGKtlAt9JCeVGczH4U \\
      --iterations 1 --report docs/codex_reconcile_snapshots/LOCK_CAS_E2E_REPORT.json

Two threads share a barrier and both call MasterLock.acquire() through
the connector bridge. Exactly one must win. A subsequent stale-owner
checkpoint persist must be rejected.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
from pathlib import Path

# Allow running from a fresh clone without installing the package.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from futodds.parquet_master.checkpoint import CheckpointStore
from futodds.parquet_master.drive import ConnectorBridgeBackend, GoogleDriveStore
from futodds.parquet_master.errors import FenceError, TakeoverRefused
from futodds.parquet_master.lock import MasterLock, make_run_id

ISOLATED_CAS_FOLDER = "1ubH6n7PEqUEnIKVGKtlAt9JCeVGczH4U"
CODEX_RESERVED = {
    "1YY48NyTQhXCWFpwNHZ8U3VsDfCzNvFKV",
    "19iKUW-bLjDar09JNoyhOht0BS_mzcx2X",
    "1NTC4t1tBHVl7zju91gj5fSCB9ZLM6PiF",
    "1hGLDz7Fd7oF7CGq9Cti3lyKb_3A-HZjH",
    "1oqSRTlfdgwfTgi-VYN7DaeJcNoerN3Ic",
    "10fUWKHboTXdYJHFYo9Hi3skF8tbtNXY3",
}


def run_iteration(store: GoogleDriveStore, folder_id: str, iteration: int) -> dict:
    barrier = threading.Barrier(2, timeout=180)
    results: list[str] = []
    errors: list[str] = []
    payloads: dict[str, dict] = {}

    def worker(tag: str) -> None:
        lock = MasterLock(
            store=store,
            folder_id=folder_id,
            mode="isolated",
            run_id=make_run_id(host=f"cas-{tag}", boot_id="e2e", entropy=None),
            pid=1,  # identical PID on purpose
            ticket_settle_sec=1.5,
            ticket_list_attempts=5,
        )
        # overwrite entropy uniqueness: make_run_id() already unique
        barrier.wait()
        try:
            payload = lock.acquire()
            results.append(lock.run_id)
            payloads[tag] = payload
        except TakeoverRefused as exc:
            errors.append(f"{tag}: {exc}")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{tag}-UNEXPECTED {type(exc).__name__}: {exc}")

    t1 = threading.Thread(target=worker, args=("A",))
    t2 = threading.Thread(target=worker, args=("B",))
    t1.start(); t2.start()
    t1.join(300); t2.join(300)
    return {
        "iteration": iteration,
        "winners": list(results),
        "errors": errors,
        "exactly_one_winner": len(results) == 1 and len(errors) == 1,
        "winner_token": (payloads[next(iter(payloads))]["fencing_token"] if payloads else None),
        "winner_run_id": (results[0] if results else None),
    }


def stale_commit_check(
    store: GoogleDriveStore,
    folder_id: str,
    winner_token: int,
    winner_run_id: str,
    work: Path,
) -> dict:
    """Live holder writes the first checkpoint; a lower token must then be rejected at persist."""
    ckpt = CheckpointStore(
        work / "MASTER_CHECKPOINT.json",
        mode="isolated",
        store=store,
        folder_id=folder_id,
        allow_reserved_name=True,
    )
    ckpt.persist(fencing_token=int(winner_token), run_id=winner_run_id)
    rejected = False
    message = ""
    stale = CheckpointStore(
        work / "MASTER_CHECKPOINT.json",
        mode="isolated",
        store=store,
        folder_id=folder_id,
        allow_reserved_name=True,
    )
    try:
        stale.persist(fencing_token=max(0, int(winner_token) - 1), run_id="stale-owner:e2e:cas")
    except FenceError as exc:
        rejected = True
        message = str(exc)
    except Exception as exc:  # noqa: BLE001
        message = f"{type(exc).__name__}: {exc}"
    return {"stale_commit_rejected": rejected, "message": message, "winner_token": int(winner_token)}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--folder-id", default=os.environ.get("FUTODDS_LOCK_CAS_FOLDER_ID") or ISOLATED_CAS_FOLDER)
    p.add_argument("--iterations", type=int, default=1)
    p.add_argument("--spool", default=os.environ.get("FUTODDS_DRIVE_BRIDGE_DIR"))
    p.add_argument("--report", default=None)
    p.add_argument("--work-dir", default=None)
    args = p.parse_args(argv)
    if not args.spool:
        print("FUTODDS_DRIVE_BRIDGE_DIR / --spool is required", file=sys.stderr)
        return 2
    if args.folder_id in CODEX_RESERVED:
        print("refusing to run lock CAS against a reserved Codex folder", file=sys.stderr)
        return 2
    work = Path(args.work_dir or (Path(args.spool) / "lock_cas_work"))
    work.mkdir(parents=True, exist_ok=True)
    backend = ConnectorBridgeBackend(args.spool, timeout_sec=900)
    store = GoogleDriveStore(backend, root_folder_id=args.folder_id, isolated=True)
    iterations = []
    for i in range(args.iterations):
        rec = run_iteration(store, args.folder_id, i)
        iterations.append(rec)
        if not rec["exactly_one_winner"]:
            break
    report = {
        "folder_id": args.folder_id,
        "iterations": iterations,
        "all_passed": all(r.get("exactly_one_winner") for r in iterations) and len(iterations) == args.iterations,
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    if report["all_passed"] and iterations[-1].get("winner_token") is not None:
        report["stale_commit"] = stale_commit_check(
            store, args.folder_id,
            int(iterations[-1]["winner_token"]),
            str(iterations[-1]["winner_run_id"]),
            work,
        )
        report["all_passed"] = bool(report["stale_commit"].get("stale_commit_rejected"))
    text = json.dumps(report, indent=2) + "\n"
    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
