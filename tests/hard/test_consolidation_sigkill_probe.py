"""Hard failure-injection test for the persistent isolated backend."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys


def test_sigkill_probe_recovers_durable_state_receipt_and_journal() -> None:
    repository = Path(__file__).resolve().parents[2]
    script = repository / "scripts" / "run_consolidation_sigkill_probe.py"
    completed = subprocess.run(
        [sys.executable, str(script), "--timeout-seconds", "10"],
        cwd=repository,
        check=False,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert completed.returncode == 0, completed.stderr
    result = json.loads(completed.stdout)
    assert result["verdict"] == "PASS"
    assert result["official_writes"] is False
    assert result["receipt_recovered"] is True
    assert result["journal_entries_recovered"] == 1
    assert result["errors"] == []
