#!/usr/bin/env python3
"""Live isolated checks for immutable products + conditional manifest.

Runs only against an isolated Drive folder (default: a subfolder of
PL11_E2E_ISOLATED_7DAYS). Refuses official Codex reserved ids.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from futodds.parquet_master.config import CODEX_RESERVED_FOLDER_IDS
from futodds.parquet_master.drive import ConnectorBridgeBackend, GoogleDriveStore
from futodds.parquet_master.errors import DriveError, FenceError
from futodds.parquet_master.hashutil import sha256_file

DEFAULT_FOLDER = os.environ.get("FUTODDS_IMMUTABILITY_FOLDER_ID") or "1ubH6n7PEqUEnIKVGKtlAt9JCeVGczH4U"


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--folder-id", default=DEFAULT_FOLDER)
    p.add_argument("--spool", default=os.environ.get("FUTODDS_DRIVE_BRIDGE_DIR"))
    p.add_argument("--work-dir", default=None)
    p.add_argument("--report", default=None)
    args = p.parse_args(argv)
    if not args.spool:
        print("FUTODDS_DRIVE_BRIDGE_DIR / --spool is required", file=sys.stderr)
        return 2
    if args.folder_id in CODEX_RESERVED_FOLDER_IDS:
        print("refusing to run immutability E2E against a reserved Codex folder", file=sys.stderr)
        return 2
    work = Path(args.work_dir or (Path(args.spool) / "immutability_work"))
    work.mkdir(parents=True, exist_ok=True)
    store = GoogleDriveStore(
        ConnectorBridgeBackend(args.spool, timeout_sec=900),
        root_folder_id=args.folder_id,
        isolated=True,
    )
    folder = store.mkdir("PL16_IMMUTABLE_PRODUCTS")
    a = work / "sample.parquet"
    a.write_bytes(b"IMMUTE-E2E-BYTES")
    ev = store.upload_and_verify_products(
        [a], folder_id=folder.file_id, restore_dir=work / "restore",
        run_id="iso-immut:h:b", fencing_token=1,
    )
    overwrite_rejected = False
    try:
        store.upload(a, name=ev["products"][0]["name"], folder_id=folder.file_id, overwrite=True)
    except DriveError as exc:
        overwrite_rejected = "overwrite=True" in str(exc)
    stale_rejected = False
    try:
        store.publish_products_manifest(
            ev["products"], folder_id=folder.file_id, fencing_token=0,
            run_id="stale:h:b", expected_prior_token=1,
            expected_prior_id=ev["manifest"]["file_id"],
        )
    except FenceError:
        stale_rejected = True
    report = {
        "folder_id": folder.file_id,
        "parent_id": args.folder_id,
        "product": ev["products"][0],
        "manifest": {k: ev["manifest"][k] for k in ("file_id", "name", "fencing_token", "run_id") if k in ev["manifest"]},
        "overwrite_rejected": overwrite_rejected,
        "stale_manifest_rejected": stale_rejected,
        "all_passed": bool(ev["DRIVE_RESTORE_PASS"] and overwrite_rejected and stale_rejected),
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "sha256": sha256_file(a),
    }
    text = json.dumps(report, indent=2) + "\n"
    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
