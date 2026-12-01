#!/usr/bin/env python3
"""Complete isolated transfer simulation with a fake Codex writer.

Refuses official Codex reserved folder ids. Default store is InMemory;
--folder-id plus a Drive backend is only for isolated Drive evidence.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from futodds.parquet_master.config import CODEX_RESERVED_FOLDER_IDS
from futodds.parquet_master.drive import GoogleDriveStore, InMemoryDriveBackend
from futodds.parquet_master.handover import ConsumedNonceLedger
from futodds.parquet_master.transfer_sim import run_isolated_transfer_simulation


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--work-dir", default=None)
    p.add_argument("--report", default=None)
    p.add_argument("--folder-id", default=None, help="optional isolated Drive folder; default InMemory")
    args = p.parse_args(argv)
    if args.folder_id and args.folder_id in CODEX_RESERVED_FOLDER_IDS:
        print("refusing official Codex reserved folder", file=sys.stderr)
        return 2
    work = Path(args.work_dir or "/tmp/t459u-handover-sim")
    work.mkdir(parents=True, exist_ok=True)
    backend = InMemoryDriveBackend("iso-transfer")
    store = GoogleDriveStore(backend, root_folder_id="iso-transfer-root", isolated=True)
    ledger = ConsumedNonceLedger(work / "handover-ledger.json")
    ev = run_isolated_transfer_simulation(store, work, ledger=ledger)
    ev["successor_run_id"] = ev.get("steps", {}).get("handover_issued", {}).get(
        "successor_run_id"
    )
    ev["backend"] = "InMemoryDriveBackend"
    ev["note"] = (
        "Simulation uses the latest PR code (MasterLock, immutable products, "
        "mandatory live handover verify, single-use nonce). InMemory is the "
        "default isolated store; live Drive evidence is uploaded separately "
        "and must only target an isolated folder."
    )
    text = json.dumps(ev, indent=2, default=str) + "\n"
    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0 if ev.get("all_passed") else 1


if __name__ == "__main__":
    sys.exit(main())
