"""Run synthetic E20 checks in the approved permanent HARD/REGRESSION path."""
from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "audit/v6_parallel_prep/e20"


@pytest.mark.hard
def test_e20_preparation_synthetic_contracts():
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(SUITE),
         "-p", "test_*.py"],
        cwd=ROOT, capture_output=True, text=True, timeout=75, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    count = re.search(r"^Ran ([0-9]+) tests? ", proc.stderr, re.MULTILINE)
    assert count and int(count.group(1)) >= 20, proc.stderr
    assert re.search(r"^OK$", proc.stderr, re.MULTILINE), proc.stderr
