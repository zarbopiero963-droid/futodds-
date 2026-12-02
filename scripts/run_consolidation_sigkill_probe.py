#!/usr/bin/env python3
"""Hard-kill durability probe for the isolated consolidation backend.

This script cannot discover or open official MASTER paths.  Parent mode creates
a fresh temporary isolated workspace, kills a child after durable writes, then
reopens the backend and verifies that state, receipt and journal survived.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from futodds.parquet_master.consolidation_persistent import PersistentIsolatedBackend

PROBE_OBJECT = "SIGKILL_PROBE_RECEIPT.json"
READY = "child-ready.json"
PAYLOAD = {
    "schema": "FUTODDS_CONSOLIDATION_SIGKILL_PROBE_V1",
    "official": False,
    "phase": "DURABLE_BEFORE_FORCED_TERMINATION",
}
JOURNAL_ENTRY = {
    "sequence": 1,
    "event_id": "sigkill-probe:durable",
    "event_type": "SIGKILL_PROBE_READY",
    "payload": {"official": False},
}


def _atomic_ready(path: Path) -> None:
    temporary = path.with_name(path.name + f".tmp-{os.getpid()}")
    with temporary.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump({"pid": os.getpid(), "durable": True}, handle, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def child(root: Path) -> int:
    backend = PersistentIsolatedBackend(root)
    backend.create_only(PROBE_OBJECT, PAYLOAD)
    backend.append_journal(JOURNAL_ENTRY)
    if backend.read_object(PROBE_OBJECT) != PAYLOAD:
        raise RuntimeError("probe receipt was not readable before termination")
    if backend.read_journal() != (JOURNAL_ENTRY,):
        raise RuntimeError("probe journal was not readable before termination")
    _atomic_ready(root / READY)
    while True:
        time.sleep(60)


def parent(timeout_seconds: float) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="futodds-consolidation-sigkill-") as raw:
        root = Path(raw)
        before = {"status": "BEFORE", "fencing_token": 0}
        PersistentIsolatedBackend(root, create=True, initial_state=before)
        process = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), "--child", str(root)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        deadline = time.monotonic() + timeout_seconds
        ready = root / READY
        while not ready.exists() and process.poll() is None and time.monotonic() < deadline:
            time.sleep(0.02)
        if not ready.exists():
            process.kill()
            stdout, stderr = process.communicate(timeout=5)
            raise RuntimeError(
                f"child did not reach durable boundary: rc={process.returncode} "
                f"stdout={stdout!r} stderr={stderr!r}"
            )

        process.kill()  # SIGKILL on POSIX; TerminateProcess on Windows.
        process.wait(timeout=5)
        if process.returncode == 0:
            raise RuntimeError("forced termination unexpectedly returned success")

        reopened = PersistentIsolatedBackend(root)
        state = reopened.read_state()
        receipt = reopened.read_object(PROBE_OBJECT)
        journal = reopened.read_journal()
        errors: list[str] = []
        if state.value != before or state.etag != "1":
            errors.append("state_changed_or_unreadable")
        if receipt != PAYLOAD:
            errors.append("create_only_receipt_missing_or_changed")
        if journal != (JOURNAL_ENTRY,):
            errors.append("journal_missing_or_changed")
        verdict = "PASS" if not errors else "FAIL"
        return {
            "schema": "FUTODDS_CONSOLIDATION_SIGKILL_RESULT_V1",
            "verdict": verdict,
            "official_writes": False,
            "termination": "SIGKILL" if os.name != "nt" else "TerminateProcess",
            "child_returncode": process.returncode,
            "reopened_etag": state.etag,
            "receipt_recovered": receipt == PAYLOAD,
            "journal_entries_recovered": len(journal),
            "errors": errors,
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--child", type=Path)
    parser.add_argument("--timeout-seconds", type=float, default=15.0)
    args = parser.parse_args()
    if args.child is not None:
        return child(args.child)
    result = parent(args.timeout_seconds)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
