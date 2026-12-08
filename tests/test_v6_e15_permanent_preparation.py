"""Carry the E15 comparator and chronology witness into permanent V6 HARD."""
from pathlib import Path
import os
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "audit/v6_parallel_prep/e15"


@pytest.mark.hard
def test_e15_preparation_synthetic_contracts():
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"),
           "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"}
    commands = [
        (["discover", "-s", str(SUITE), "-p", "test_*.py"], 5),
        (["chronology_witness"], 1),
    ]
    for command, minimum in commands:
        proc = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", *command],
            cwd=SUITE, capture_output=True, text=True, timeout=30, check=False,
            env=env,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        count = re.search(r"^Ran ([0-9]+) tests? ", proc.stderr, re.MULTILINE)
        assert count and int(count.group(1)) >= minimum, proc.stderr
