"""FAST: namespace separation and Codex MASTER write refusal."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.identity import IdNamespace, IdentityError, forbid_cross_namespace_join
from futodds.orchestrator.checkpoint import CheckpointStore
from futodds.orchestrator.chronological import chronological_commit
from futodds.orchestrator.config import OrchestratorConfig
from futodds.orchestrator.errors import CodexMasterWriteError
from futodds.orchestrator.runner import run_pipeline
from futodds.reconcile.parquet_master_anomalies import MasterWriteAttemptError, refuse_master_write


def test_betfair_and_internal_ids_remain_distinct():
    with pytest.raises(IdentityError, match="id_betfair"):
        forbid_cross_namespace_join(IdNamespace.CSV_ID_BETFAIR, IdNamespace.PARQUET_EVENT_ID)
    # The legal same-namespace pair must not raise.
    forbid_cross_namespace_join(IdNamespace.PARQUET_EVENT_ID, IdNamespace.API_FIXTURE_ID)


def test_config_refuses_codex_master_target(tmp_path: Path):
    with pytest.raises(CodexMasterWriteError):
        OrchestratorConfig(work_dir=tmp_path, parquet_target="codex-master")
    with pytest.raises(CodexMasterWriteError):
        OrchestratorConfig(work_dir=tmp_path, allow_codex_master_write=True)


def test_refuse_master_write_helper():
    with pytest.raises(MasterWriteAttemptError):
        refuse_master_write("/data/MASTER/MASTER_LOCK.json")
    with pytest.raises(MasterWriteAttemptError):
        refuse_master_write("MASTER_CHECKPOINT.json")


def test_chronological_commit_refuses_master_checkpoint(tmp_path: Path):
    with pytest.raises(CodexMasterWriteError):
        chronological_commit([], tmp_path / "MASTER_CHECKPOINT.json")


def test_chronological_commit_blocks_later_days_on_failure(tmp_path: Path):
    results = [
        {"source_file": "2025-01-01.parquet", "status": "ISOLATED_PASS", "source_sha256": "a"},
        {"source_file": "2025-01-02.parquet", "status": "FAIL", "source_sha256": "b"},
        {"source_file": "2025-01-03.parquet", "status": "ISOLATED_PASS", "source_sha256": "c"},
    ]
    state = chronological_commit(results, tmp_path / "isolated_state.json")
    assert state["codex_master_written"] is False
    assert len(state["committed"]) == 1
    assert state["committed"][0]["source_file"] == "2025-01-01.parquet"
    blocked = {row["source_file"] for row in state["blocked"]}
    assert blocked == {"2025-01-02.parquet", "2025-01-03.parquet"}


def test_reconcile_stage_records_namespace_policy(seeded_env):
    report = run_pipeline(seeded_env, only=["sync-drive", "ingest-csv", "ingest-parquet", "reconcile"])
    assert report.success, report.error
    payload = (Path(seeded_env.products_dir) / "reconcile" / "reconcile_report.json").read_text(encoding="utf-8")
    assert "betfair_event_id" in payload
    assert "internal_futodds_match_id" in payload
    assert "FORBIDDEN" in payload
    assert "csv.id_betfair" in payload
