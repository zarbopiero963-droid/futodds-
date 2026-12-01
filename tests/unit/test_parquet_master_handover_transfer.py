"""Isolated operational transfer simulation and production-mode handover guards."""

from __future__ import annotations

from pathlib import Path

import pytest

from futodds.parquet_master.drive import GoogleDriveStore, InMemoryDriveBackend
from futodds.parquet_master.errors import IsolatedModeError
from futodds.parquet_master.handover import ConsumedNonceLedger
from futodds.parquet_master.transfer_sim import run_isolated_transfer_simulation


def test_complete_isolated_transfer_simulation(tmp_path: Path):
    backend = InMemoryDriveBackend("iso-transfer")
    store = GoogleDriveStore(backend, root_folder_id="iso-transfer-root", isolated=True)
    ledger = ConsumedNonceLedger(tmp_path / "ledger.json")
    ev = run_isolated_transfer_simulation(store, tmp_path / "work", ledger=ledger)
    assert ev["all_passed"] is True
    assert ev["steps"]["handover_issued"]["successor_run_id"]
    assert ev["official_codex_written"] is False
    assert ev["steps"]["full_reconciliation"]["lost_certified"] == []
    assert ev["steps"]["reuse_prevented"]["same_run_id_refused"] is True
    assert ev["steps"]["controlled_rollback"]["previous_product_intact"] is True
    assert ev["steps"]["controlled_rollback"]["successor_product_intact"] is True
    assert ev["steps"]["controlled_rollback"]["after_new_certified_commit"] is True
    assert ev["steps"]["verified_stop"]["scheduler_disabled"] is True
    assert ev["steps"]["single_writer_started"]["checksums_not_signatures"] is True


def test_production_store_refuses_handover_without_live_env(tmp_path: Path):
    backend = InMemoryDriveBackend("prod")
    with pytest.raises(IsolatedModeError, match="handover"):
        GoogleDriveStore(backend, root_folder_id="prod", isolated=False)


def test_complete_isolated_transfer_refuses_armed_scheduler(tmp_path: Path):
    backend = InMemoryDriveBackend("iso-armed")
    store = GoogleDriveStore(backend, root_folder_id="iso-armed-root", isolated=True)
    ledger = ConsumedNonceLedger(tmp_path / "ledger.json")
    ev = run_isolated_transfer_simulation(
        store, tmp_path / "work", ledger=ledger, armed_scheduler=True
    )
    assert ev["all_passed"] is True
    assert "armed_scheduler_refused" in ev["steps"]

