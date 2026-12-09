"""Run the isolated, synthetic E17 checks in approved V6 HARD/REGRESSION."""
from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "audit/v6_parallel_prep/e17"


@pytest.mark.hard
def test_e17_preparation_synthetic_contracts():
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(SUITE),
         "-p", "test_e17*.py"],
        cwd=ROOT, capture_output=True, text=True, timeout=30, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    count = re.search(r"^Ran ([0-9]+) tests? ", proc.stderr, re.MULTILINE)
    assert count and int(count.group(1)) >= 25, proc.stderr

    result = subprocess.run(
        [sys.executable, "-B", str(SUITE / "e17_replay.py"), "--demo",
         "--lookup", "SYNTHETIC-DEMO", "1X2_FT", "2025-01-03T14:59:00Z"],
        cwd=ROOT, capture_output=True, text=True, timeout=5, check=False,
    )
    assert result.returncode == 0 and result.stdout.strip(), result.stderr
