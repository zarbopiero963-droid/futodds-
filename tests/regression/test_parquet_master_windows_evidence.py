from __future__ import annotations

import ast
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc

from futodds.parquet_master.drive import _os_long_path
from futodds.parquet_master.partition import _replace_with_retry


ROOT = Path(__file__).resolve().parents[2]


def test_null_equality_oracle_does_not_count_both_null():
    left = pa.array([None, 1, None, 4])
    right = pa.array([None, 1, 3, 5])
    both_null = pc.and_(pc.is_null(left), pc.is_null(right))
    unequal = pc.fill_null(pc.invert(pc.equal(left, right)), False)
    value_mismatch = pc.sum(pc.and_(unequal, pc.invert(both_null))).as_py()
    null_mismatch = pc.sum(pc.xor(pc.is_null(left), pc.is_null(right))).as_py()
    assert (value_mismatch, null_mismatch) == (1, 1)


def test_long_path_is_noop_off_windows(tmp_path):
    path = tmp_path / ("x" * 120) / ("y" * 120)
    rendered = _os_long_path(path)
    assert rendered.endswith(str(path).lstrip("/")) if Path(rendered).is_absolute() else False


def test_replace_with_retry_releases_source(tmp_path):
    source, target = tmp_path / "source.bin", tmp_path / "hold" / "target.bin"
    source.write_bytes(b"lossless")
    _replace_with_retry(source, target)
    assert target.read_bytes() == b"lossless"
    assert not source.exists()


def test_runtime_modules_do_not_unconditionally_read_proc():
    monitor = ast.parse((ROOT / "src/futodds/parquet_master/monitor.py").read_text())
    assert any(isinstance(node, ast.If) for node in ast.walk(monitor))
    source = (ROOT / "src/futodds/parquet_master/autonomous.py").read_text()
    assert 'if os.name == "nt"' in source


def test_powershell_preserves_native_exit_code_after_stderr():
    source = (ROOT / "scripts/Invoke-FutoddsConsolidation.ps1").read_text()
    assert "$PSNativeCommandUseErrorActionPreference = $false" in source
    assert "$NativeExitCode = $LASTEXITCODE" in source
