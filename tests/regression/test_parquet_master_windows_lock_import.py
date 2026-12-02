"""Regression coverage for platform-safe MASTER lock imports."""
from __future__ import annotations

import ast
from pathlib import Path
import subprocess
import sys


def test_lock_module_has_no_top_level_fcntl_import() -> None:
    repository = Path(__file__).resolve().parents[2]
    source = (
        repository / "src" / "futodds" / "parquet_master" / "lock.py"
    ).read_text(encoding="utf-8")
    tree = ast.parse(source)
    top_level = [
        alias.name
        for node in tree.body
        if isinstance(node, ast.Import)
        for alias in node.names
    ]
    assert "fcntl" not in top_level
    assert "import msvcrt" in source
    assert 'sys.platform == "win32"' in source


def test_lock_module_import_succeeds_when_fcntl_is_unavailable() -> None:
    repository = Path(__file__).resolve().parents[2]
    program = r"""
import builtins
import sys

real_import = builtins.__import__
def guarded(name, *args, **kwargs):
    if name == "fcntl":
        raise ModuleNotFoundError("simulated Windows: no fcntl")
    return real_import(name, *args, **kwargs)

builtins.__import__ = guarded
import futodds.parquet_master.lock
print("IMPORT_PASS")
"""
    completed = subprocess.run(
        [sys.executable, "-c", program],
        cwd=repository,
        env={**__import__("os").environ, "PYTHONPATH": str(repository / "src")},
        check=False,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stdout.strip() == "IMPORT_PASS"
