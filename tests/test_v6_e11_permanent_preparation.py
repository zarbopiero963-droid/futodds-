"""Exercise exploratory E11 fixtures through the permanent Linux gates."""

from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "audit/v6_parallel_prep/e11"


@pytest.mark.hard
@pytest.mark.parametrize(
    "fixture",
    ["test_first_goal_contract.py", "test_corner_card_receipts.py"],
)
def test_e11_preparation_synthetic_contracts(fixture):
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(SUITE),
         "-p", fixture],
        cwd=ROOT, capture_output=True, text=True, timeout=30, check=False,
    )
    output = proc.stdout + proc.stderr
    assert proc.returncode == 0, output
    count = re.search(r"^Ran ([0-9]+) tests? in ", proc.stderr, re.MULTILINE)
    assert count and int(count.group(1)) >= 6, output
    assert re.search(r"^OK$", proc.stderr, re.MULTILINE), output
