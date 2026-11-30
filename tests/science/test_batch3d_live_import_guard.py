"""Import guard for the LIVE_ONLY quarantine (Batch 3D).

PRE-MATCH code must never import futodds.science.live_only. Checked three ways:
static AST scan of every src module, a dependency check on the live package
itself, and a fresh-interpreter import of every PRE-MATCH module followed by an
inspection of sys.modules.
"""

from __future__ import annotations

import ast
import json
import os
import pathlib
import subprocess
import sys

import pytest

from futodds.science import batch3_registry as reg

pytestmark = pytest.mark.fast
ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
PKG = SRC / "futodds"
LIVE_PKG = "futodds.science.live_only"
LIVE_DIR = PKG / "science" / "live_only"


def _module_name(path: pathlib.Path) -> str:
    rel = path.relative_to(SRC).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _imported_names(path: pathlib.Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    mod = _module_name(path)
    pkg_parts = mod.split(".") if path.name == "__init__.py" else mod.split(".")[:-1]
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = pkg_parts[: len(pkg_parts) - node.level + 1]
                target = ".".join(base + ([node.module] if node.module else []))
            else:
                target = node.module or ""
            out.add(target)
            out.update(f"{target}.{a.name}" for a in node.names)
        elif isinstance(node, ast.Call):  # importlib.import_module("…") / __import__("…")
            fn = node.func
            name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")
            if name in {"import_module", "__import__"} and node.args and isinstance(node.args[0], ast.Constant):
                out.add(str(node.args[0].value))
    return out


def _prematch_files() -> list[pathlib.Path]:
    return [p for p in PKG.rglob("*.py") if LIVE_DIR not in p.parents]


def _is_live(name: str) -> bool:
    return name == LIVE_PKG or name.startswith(LIVE_PKG + ".")


def test_no_prematch_module_imports_live_only():
    offenders = {str(p.relative_to(ROOT)): sorted(n for n in _imported_names(p) if _is_live(n))
                 for p in _prematch_files()}
    offenders = {k: v for k, v in offenders.items() if v}
    assert not offenders, f"PRE-MATCH code imports the LIVE_ONLY package: {offenders}"


def test_no_prematch_source_mentions_live_package_path():
    # catches dynamic/string-built imports the AST scan could miss
    hits = [str(p.relative_to(ROOT)) for p in _prematch_files()
            if LIVE_PKG in p.read_text(encoding="utf-8") and p.name != "batch3_registry.py"]
    assert not hits, hits


def test_live_package_depends_only_on_numeric_helpers():
    allowed_internal = {"futodds.science.b3_common"}
    for p in LIVE_DIR.rglob("*.py"):
        for n in _imported_names(p):
            if n.startswith("futodds"):
                base = n if n in allowed_internal or _is_live(n) else n.rsplit(".", 1)[0]
                assert base in allowed_internal or _is_live(base), f"{p.name} imports {n}"


def test_registry_live_rows_point_into_quarantine():
    for s in reg.SLOTS:
        in_live = _is_live(s["implementation_module"])
        assert in_live == bool(s["live_only"]), s["slot_id"]
        if s["batch"] == "3D":
            assert s["live_only"] and s["scope"] == "LIVE_ONLY"


def test_importing_every_prematch_module_never_loads_live_only():
    mods = sorted({_module_name(p) for p in _prematch_files()})
    code = (
        "import importlib, json, sys\n"
        f"mods = {json.dumps(mods)}\n"
        "failed = []\n"
        "for m in mods:\n"
        "    try:\n"
        "        importlib.import_module(m)\n"
        "    except Exception as e:\n"
        "        failed.append([m, type(e).__name__])\n"
        f"live = sorted(k for k in sys.modules if k == {LIVE_PKG!r} or k.startswith({LIVE_PKG!r} + '.'))\n"
        "import futodds\n"
        "print(json.dumps({'live': live, 'failed': failed, 'n': len(mods), 'pkg': futodds.__file__}))\n"
    )
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(SRC), str(ROOT)])}
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, timeout=600, check=True,
                         env=env)
    res = json.loads(out.stdout.strip().splitlines()[-1])
    assert res["live"] == [], f"LIVE_ONLY loaded by PRE-MATCH imports: {res['live']}"
    assert pathlib.Path(res["pkg"]).resolve().is_relative_to(SRC), res["pkg"]  # this clone, not another install
    assert res["n"] >= 20 and res["failed"] == [], res["failed"]
