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
    assert ev["official_codex_written"] is False
    assert ev["steps"]["full_reconciliation"]["lost_certified"] == []
    assert ev["steps"]["reuse_prevented"]["same_run_id_refused"] is True
    assert ev["steps"]["controlled_rollback"]["previous_product_intact"] is True
    assert ev["steps"]["single_writer_started"]["checksums_not_signatures"] is True


def test_production_store_refuses_handover_without_live_env(tmp_path: Path):
    backend = InMemoryDriveBackend("prod")
    with pytest.raises(IsolatedModeError, match="handover"):
        GoogleDriveStore(backend, root_folder_id="prod", isolated=False)
