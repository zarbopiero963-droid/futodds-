"""Stage implementations for the central PRE-MATCH orchestrator."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from futodds.orchestrator import dag
from futodds.orchestrator.stages.base import RunContext, StageResult

from futodds.orchestrator.stages import (
    build_dw,
    build_profiles,
    compute_science,
    ingest_csv,
    ingest_parquet,
    predict_prematch,
    publish_drive,
    reconcile,
    sync_drive,
    train_eval,
    verify,
)

StageFn = Callable[[RunContext], StageResult]
InputFn = Callable[[RunContext], list[Path]]

STAGE_RUNNERS: dict[str, StageFn] = {
    dag.SYNC_DRIVE: sync_drive.run,
    dag.INGEST_CSV: ingest_csv.run,
    dag.INGEST_PARQUET: ingest_parquet.run,
    dag.RECONCILE: reconcile.run,
    dag.BUILD_DW: build_dw.run,
    dag.BUILD_PROFILES: build_profiles.run,
    dag.COMPUTE_SCIENCE: compute_science.run,
    dag.TRAIN_EVAL: train_eval.run,
    dag.PREDICT_PREMATCH: predict_prematch.run,
    dag.PUBLISH_DRIVE: publish_drive.run,
    dag.VERIFY: verify.run,
}

STAGE_INPUTS: dict[str, InputFn] = {
    dag.SYNC_DRIVE: sync_drive.input_paths,
    dag.INGEST_CSV: ingest_csv.input_paths,
    dag.INGEST_PARQUET: ingest_parquet.input_paths,
    dag.RECONCILE: reconcile.input_paths,
    dag.BUILD_DW: build_dw.input_paths,
    dag.BUILD_PROFILES: build_profiles.input_paths,
    dag.COMPUTE_SCIENCE: compute_science.input_paths,
    dag.TRAIN_EVAL: train_eval.input_paths,
    dag.PREDICT_PREMATCH: predict_prematch.input_paths,
    dag.PUBLISH_DRIVE: publish_drive.input_paths,
    dag.VERIFY: verify.input_paths,
}


def get_runner(name: str) -> StageFn:
    return STAGE_RUNNERS[name]


def get_inputs(name: str) -> InputFn:
    return STAGE_INPUTS[name]
