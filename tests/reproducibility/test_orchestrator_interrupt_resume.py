"""HARD: mid-pipeline interruption + resume yields identical SHA-256 manifest."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.orchestrator.config import OrchestratorConfig
from futodds.orchestrator.fingerprints import manifest_for_paths
from futodds.orchestrator.runner import run_pipeline

pytestmark = pytest.mark.hard


def _product_files(work: Path) -> list[Path]:
    root = work / "products"
    return sorted(p for p in root.rglob("*") if p.is_file() and not p.name.endswith(".tmp"))


def test_interrupt_and_resume_matches_clean_run_and_has_no_duplicate_outputs(tmp_path, seeded_env):
    # Clean run on a twin work directory sharing the same Drive mirror.
    clean_cfg = OrchestratorConfig(
        work_dir=tmp_path / "clean",
        drive_mode="local-mirror",
        mirror_root=seeded_env.mirror_root,
        workers=2,
    )
    clean = run_pipeline(clean_cfg)
    assert clean.success, clean.error
    clean_manifest = manifest_for_paths(_product_files(clean_cfg.work_dir), root=clean_cfg.products_dir)

    def boom(stage, result):
        if stage == "build-profiles":
            raise RuntimeError("hard-interrupt")

    crashed = run_pipeline(seeded_env, after_outputs=boom)
    assert crashed.success is False
    assert "hard-interrupt" in (crashed.error or "")

    resumed = run_pipeline(seeded_env, resume=True)
    assert resumed.success, resumed.error
    resumed_manifest = manifest_for_paths(_product_files(seeded_env.work_dir), root=seeded_env.products_dir)

    # Zero duplicate outputs: every relative path appears once.
    rels = [rec["path"] for rec in resumed_manifest["files"]]
    assert len(rels) == len(set(rels))
    assert resumed_manifest["n_files"] == clean_manifest["n_files"]
    assert resumed_manifest["digest"] == clean_manifest["digest"]
    # Bit-exact per-file agreement with the clean run.
    clean_map = {rec["path"]: rec["sha256"] for rec in clean_manifest["files"]}
    resume_map = {rec["path"]: rec["sha256"] for rec in resumed_manifest["files"]}
    assert resume_map == clean_map


def test_windows_work_roots_do_not_leak_into_product_diagnostics():
    from futodds.orchestrator.atomic import _relative_product_text

    for root in (r"C:\work\clean", r"C:\work\resumed"):
        pure = root + r"\products\trace.json"
        note = "unavailable: " + root + r"\products\trace.json"
        assert _relative_product_text(pure, (root,)) == "products/trace.json"
        assert _relative_product_text(note, (root,)) == r"unavailable: products\trace.json"
        assert _relative_product_text(root + "-other", (root,)) == root + "-other"
