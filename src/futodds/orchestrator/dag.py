"""Official PRE-MATCH pipeline DAG and stage resolution.

Stage names are stable CLI identifiers. Dependencies describe the default
``run-all`` order. ``ingest-csv`` and ``ingest-parquet`` are independent
after ``sync-drive`` and are still executed sequentially in ``run-all``
for deterministic fingerprints.
"""

from __future__ import annotations

from futodds.orchestrator.errors import UnknownStageError

# Official stage identifiers (CLI subcommands).
SYNC_DRIVE = "sync-drive"
INGEST_CSV = "ingest-csv"
INGEST_PARQUET = "ingest-parquet"
RECONCILE = "reconcile"
BUILD_DW = "build-dw"
BUILD_PROFILES = "build-profiles"
COMPUTE_SCIENCE = "compute-science"
TRAIN_EVAL = "train-eval"
PREDICT_PREMATCH = "predict-prematch"
PUBLISH_DRIVE = "publish-drive"
VERIFY = "verify"

STAGE_ORDER: tuple[str, ...] = (
    SYNC_DRIVE,
    INGEST_CSV,
    INGEST_PARQUET,
    RECONCILE,
    BUILD_DW,
    BUILD_PROFILES,
    COMPUTE_SCIENCE,
    TRAIN_EVAL,
    PREDICT_PREMATCH,
    PUBLISH_DRIVE,
    VERIFY,
)

# Declared dependencies (a stage may have more than one parent).
STAGE_DEPENDENCIES: dict[str, tuple[str, ...]] = {
    SYNC_DRIVE: (),
    INGEST_CSV: (SYNC_DRIVE,),
    INGEST_PARQUET: (SYNC_DRIVE,),
    RECONCILE: (INGEST_CSV, INGEST_PARQUET),
    BUILD_DW: (RECONCILE,),
    BUILD_PROFILES: (BUILD_DW,),
    COMPUTE_SCIENCE: (BUILD_PROFILES,),
    TRAIN_EVAL: (COMPUTE_SCIENCE,),
    PREDICT_PREMATCH: (TRAIN_EVAL,),
    PUBLISH_DRIVE: (PREDICT_PREMATCH,),
    VERIFY: (PUBLISH_DRIVE,),
}


def known_stages() -> tuple[str, ...]:
    return STAGE_ORDER


def assert_known(stage: str) -> str:
    if stage not in STAGE_DEPENDENCIES:
        raise UnknownStageError(
            f"Unknown pipeline stage {stage!r}. Valid stages: {', '.join(STAGE_ORDER)}."
        )
    return stage


def topological_order(selected: list[str] | None = None) -> list[str]:
    """Return *selected* stages in official DAG order (stable, no duplicates)."""
    wanted = set(STAGE_ORDER if selected is None else selected)
    unknown = wanted - set(STAGE_ORDER)
    if unknown:
        raise UnknownStageError(
            f"Unknown pipeline stage(s) {sorted(unknown)}. Valid stages: {', '.join(STAGE_ORDER)}."
        )
    return [name for name in STAGE_ORDER if name in wanted]


def resolve_plan(
    *,
    from_stage: str | None = None,
    only: list[str] | tuple[str, ...] | None = None,
) -> list[str]:
    """Resolve the list of stages a ``run-all`` invocation will consider.

    ``--only`` is applied first and is not automatically expanded with
    dependencies (the operator may run a single stage). ``--from-stage``
    then cuts the official order at that node (inclusive).
    """
    if only:
        names = [assert_known(s.strip()) for s in only if str(s).strip()]
        planned = topological_order(names)
    else:
        planned = list(STAGE_ORDER)
    if from_stage:
        assert_known(from_stage)
        if from_stage not in planned:
            raise UnknownStageError(
                f"--from-stage {from_stage!r} is not in the resolved plan {planned}."
            )
        idx = planned.index(from_stage)
        planned = planned[idx:]
    return planned
