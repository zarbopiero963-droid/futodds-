"""Run the isolated, synthetic E18 checks in approved V6 HARD/REGRESSION."""
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "audit/v6_parallel_prep/e18"
UPSTREAM = ROOT / "audit/v6_parallel_prep/e17"


@pytest.mark.hard
def test_e18_preparation_synthetic_contracts():
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(SUITE),
         "-p", "test_e18*.py"],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(UPSTREAM)},
        capture_output=True, text=True, timeout=30, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    count = re.search(r"^Ran ([0-9]+) tests? ", proc.stderr, re.MULTILINE)
    assert count and int(count.group(1)) >= 10, proc.stderr
    assert re.search(r"^OK$", proc.stderr, re.MULTILINE), proc.stderr
