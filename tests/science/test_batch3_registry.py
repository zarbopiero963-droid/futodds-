"""Batch 3 registry integrity, catalog consistency and LIVE isolation (t460u)."""

from __future__ import annotations

import ast
import csv
import importlib
import json
from pathlib import Path

import pytest

from futodds.science import batch3_registry as reg
from futodds.science.batch2_registry import SLOTS as B2_SLOTS, UNRESOLVED_SLOT_IDS

pytestmark = pytest.mark.fast
ROOT = Path(__file__).resolve().parents[2]
SCI = ROOT / "src/futodds/science"


def test_registry_integrity_and_unresolved_untouched():
    reg.assert_registry_integrity()
    assert not set(reg.slot_ids()) & UNRESOLVED_SLOT_IDS
    assert len(UNRESOLVED_SLOT_IDS) == 44
    assert not set(reg.slot_ids()) & {s["slot_id"] for s in B2_SLOTS}
    assert reg.REAL_DATA_TESTED_IDS <= set(reg.slot_ids())


def test_symbols_resolve_and_are_unique_across_catalog():
    cat = json.loads((SCI / "data/catalog_511.json").read_text(encoding="utf-8"))
    pairs = [(s["implementation_module"], s["implementation_symbol"]) for s in cat["slots"]
             if s["slot_id"] in set(reg.slot_ids())]
    assert len(set(pairs)) == len(pairs) == len(reg.SLOTS)
    for mod, sym in pairs:
        assert callable(getattr(importlib.import_module(mod), sym))
    others = {(s["implementation_module"], s["implementation_symbol"]) for s in cat["slots"]
              if s["status"] == "IMPLEMENTED" and s["slot_id"] not in set(reg.slot_ids())}
    assert not set(pairs) & others


def test_catalog_and_registry_reflect_batch3_without_overclaiming():
    cat = {s["slot_id"]: s for s in json.loads((SCI / "data/catalog_511.json").read_text(encoding="utf-8"))["slots"]}
    rows = {r["slot_id"]: r for r in csv.DictReader((ROOT / "docs/science/MASTER_SCIENTIFIC_FORMULA_REGISTRY.csv").open(encoding="utf-8"))}
    for s in reg.SLOTS:
        c, r = cat[s["slot_id"]], rows[s["slot_id"]]
        assert c["status"] == "IMPLEMENTED"
        assert c["training_status"] == "NOT_TRAINED" and c["validation_status"] == "NOT_VALIDATED"
        assert r["math_equivalence_state"] == s["math_state"]
        assert r["overall_scientific_certification"] != "SCIENTIFICALLY_VALIDATED_OOS"
        assert r["predictive_oos_state"] == "NOT_RUN"
        assert "vendor formula" in s["formula_attribution"].lower()
    for sid in UNRESOLVED_SLOT_IDS:
        assert cat[sid]["status"] == "UNRESOLVED"


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module)
        elif isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
    return out


def test_live_only_modules_are_not_imported_by_prematch_code():
    live_modules = {s["implementation_module"] for s in reg.SLOTS if s["live_only"]}
    pre_modules = {s["implementation_module"] for s in reg.SLOTS if not s["live_only"]}
    assert not live_modules & pre_modules, "a module must not mix LIVE_ONLY and PRE-MATCH slots"
    src = ROOT / "src/futodds"
    for path in src.rglob("*.py"):
        mod = "futodds." + ".".join(path.relative_to(src).with_suffix("").parts)
        if mod in live_modules:
            continue
        assert not _imports(path) & live_modules, f"{mod} imports a LIVE_ONLY module"
