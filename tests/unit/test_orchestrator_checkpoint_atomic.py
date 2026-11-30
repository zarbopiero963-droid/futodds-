"""FAST: atomic checkpoint persistence never leaves a torn ledger."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from futodds.orchestrator.checkpoint import CheckpointStore, assert_not_codex_master_path
from futodds.orchestrator.errors import CheckpointError, CodexMasterWriteError


def test_atomic_save_is_valid_json_after_each_write(tmp_path: Path):
    store = CheckpointStore(tmp_path / "checkpoint.json")
    store.mark_running("sync-drive", "abc")
    store.mark_completed("sync-drive", outputs=[str(tmp_path / "out.txt")])
    raw = (tmp_path / "checkpoint.json").read_text(encoding="utf-8")
    payload = json.loads(raw)
    assert payload["schema"].startswith("futodds.orchestrator.checkpoint")
    assert payload["codex_master_written"] is False
    assert payload["stages"]["sync-drive"]["status"] == "completed"
    leftover_tmp = tmp_path / "checkpoint.json.tmp"
    assert not leftover_tmp.exists()


def test_leftover_tmp_is_ignored_on_load(tmp_path: Path):
    path = tmp_path / "checkpoint.json"
    store = CheckpointStore(path)
    store.mark_completed("ingest-csv", outputs=["a"], output_fingerprint="f")
    # A crashed writer left a torn temp file behind. Load must use the committed ledger.
    (tmp_path / "checkpoint.json.tmp").write_text("{not-json", encoding="utf-8")
    reloaded = CheckpointStore(path)
    rec = reloaded.get("ingest-csv")
    assert rec is not None and rec.status == "completed"


def test_corrupt_committed_ledger_raises(tmp_path: Path):
    path = tmp_path / "checkpoint.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(CheckpointError):
        CheckpointStore(path)


def test_refuses_codex_master_checkpoint_name(tmp_path: Path):
    with pytest.raises(CodexMasterWriteError):
        CheckpointStore(tmp_path / "MASTER_CHECKPOINT.json")
    with pytest.raises(CodexMasterWriteError):
        assert_not_codex_master_path(tmp_path / "MASTER_LOCK.json")


def test_replace_is_used_for_commit(tmp_path: Path, monkeypatch):
    seen: list[tuple[str, str]] = []
    real_replace = os.replace

    def wrapped(src, dst):
        seen.append((str(src), str(dst)))
        return real_replace(src, dst)

    monkeypatch.setattr(os, "replace", wrapped)
    store = CheckpointStore(tmp_path / "checkpoint.json")
    store.mark_running("verify", "fp")
    assert seen, "atomic save must call os.replace"
    assert seen[-1][1].endswith("checkpoint.json")
    assert seen[-1][0].endswith(".tmp") or seen[-1][0].endswith("checkpoint.json.tmp")
