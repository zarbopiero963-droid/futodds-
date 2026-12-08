"""Run the isolated, synthetic E13 checks in approved V6 HARD/REGRESSION."""
from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "tools/v6_parallel_prep"


@pytest.mark.hard
def test_e13_preparation_synthetic_contracts():
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(SUITE),
         "-p", "test_e13*.py"],
        cwd=ROOT, capture_output=True, text=True, timeout=30, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    count = re.search(r"^Ran ([0-9]+) tests? ", proc.stderr, re.MULTILINE)
    assert count and int(count.group(1)) >= 44, proc.stderr
