"""Install-free, no private data smoke gates for the E08 worker."""
from pathlib import Path
import os
import subprocess
import sys

import pytest

ROOT=Path(__file__).resolve().parents[2]


@pytest.mark.fast
@pytest.mark.parametrize("module,expected",[
    ("test_certification_controller",10),("test_e08_id34_period_ratio",4),
    ("test_e08_id128_archive_tail",3),("test_e08_parquet_footer",3),
])
def test_e08_certification_worker_contracts(module,expected):
    worker=ROOT/"scripts/e08_master_control"
    child=subprocess.run([sys.executable,"-B","-m","unittest","-v",module],
                        cwd=worker,env={**os.environ,"PYTHONPATH":str(ROOT/"src")},
                        capture_output=True,text=True,timeout=60)
    if child.returncode or f"Ran {expected} tests" not in child.stderr:
        pytest.fail(child.stderr)
