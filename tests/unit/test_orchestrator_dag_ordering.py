"""FAST: official DAG ordering, --from-stage, --only, unknown stages."""

from __future__ import annotations

import pytest

from futodds.orchestrator.dag import STAGE_DEPENDENCIES, STAGE_ORDER, resolve_plan, topological_order
from futodds.orchestrator.errors import UnknownStageError


def test_official_order_covers_every_declared_dependency():
    assert len(STAGE_ORDER) == 11
    assert STAGE_ORDER[0] == "sync-drive"
    assert STAGE_ORDER[-1] == "verify"
    for name, deps in STAGE_DEPENDENCIES.items():
        assert name in STAGE_ORDER
        for dep in deps:
            assert STAGE_ORDER.index(dep) < STAGE_ORDER.index(name)


def test_ingest_csv_and_parquet_are_independent_after_sync():
    assert STAGE_DEPENDENCIES["ingest-csv"] == ("sync-drive",)
    assert STAGE_DEPENDENCIES["ingest-parquet"] == ("sync-drive",)


def test_from_stage_is_inclusive():
    plan = resolve_plan(from_stage="reconcile")
    assert plan[0] == "reconcile"
    assert plan[-1] == "verify"
    assert "sync-drive" not in plan
    assert "ingest-csv" not in plan


def test_only_preserves_dag_order_and_does_not_expand_deps():
    plan = resolve_plan(only=["build-dw", "sync-drive", "reconcile"])
    assert plan == ["sync-drive", "reconcile", "build-dw"]


def test_only_and_from_stage_compose():
    plan = resolve_plan(only=["ingest-csv", "reconcile", "build-dw", "verify"], from_stage="reconcile")
    assert plan == ["reconcile", "build-dw", "verify"]


def test_unknown_stage_is_rejected():
    with pytest.raises(UnknownStageError, match="not-a-stage"):
        resolve_plan(only=["not-a-stage"])
    with pytest.raises(UnknownStageError, match="nope"):
        resolve_plan(from_stage="nope")
    with pytest.raises(UnknownStageError):
        topological_order(["sync-drive", "mystery"])
