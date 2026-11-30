"""Stage: training, calibration and walk-forward backtesting hook.

Calls the shared scoring library (``futodds.science.scoring``) on any
available prediction/outcome tables. Does not invoke the full historical
walk-forward laboratory unless a prepared dataset is present, and never
declares superiority versus Futodds.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.stages.base import RunContext, StageResult
from futodds.science.scoring import mean_brier, mean_log_loss

STAGE = "train-eval"


def input_paths(ctx: RunContext) -> list[Path]:
    paths = [
        Path(ctx.config.work_dir) / "science",
        Path(ctx.config.work_dir) / "profiles",
        Path(ctx.config.incoming_dir) / "train_eval_input.json",
        Path(ctx.config.work_dir) / "predictions" / "train_eval_input.json",
    ]
    return paths


def _load_optional_arrays(path: Path) -> tuple[np.ndarray, np.ndarray] | None:
    if not path.is_file():
        return None
    import json

    payload = json.loads(path.read_text(encoding="utf-8"))
    probs = payload.get("probabilities") or payload.get("p")
    outcomes = payload.get("outcomes") or payload.get("y")
    if probs is None or outcomes is None:
        return None
    return np.asarray(probs, dtype=float), np.asarray(outcomes, dtype=float)


def run(ctx: RunContext) -> StageResult:
    out = Path(ctx.config.work_dir) / "benchmark"
    out.mkdir(parents=True, exist_ok=True)
    candidates = [
        Path(ctx.config.work_dir) / "predictions" / "train_eval_input.json",
        Path(ctx.config.incoming_dir) / "train_eval_input.json",
    ]
    arrays = None
    source = None
    for path in candidates:
        arrays = _load_optional_arrays(path)
        if arrays is not None:
            source = str(path)
            break
    metrics: dict = {"source": source, "evaluated": False, "superiority_vs_futodds": "NOT_DECLARED"}
    if arrays is not None:
        probs, outcomes = arrays
        metrics.update(
            {
                "evaluated": True,
                "n": int(len(outcomes)),
                "mean_log_loss": float(mean_log_loss(probs, outcomes)),
                "mean_brier": float(mean_brier(probs, outcomes)),
                "scorer": "futodds.science.scoring",
            }
        )
    report = ctx.product("train-eval", "train_eval_report.json")
    payload = {
        "stage": STAGE,
        "metrics": metrics,
        "notes": [
            "Benchmark V1 remains a SUPERSEDED historical artefact when a V2 run exists.",
            "No scientific superiority versus Futodds is declared.",
            "Slots previously marked TRAINED+VALIDATED stay pending temporal recertification until Gate 1 is closed.",
        ],
        "codex_master_written": False,
    }
    _product_json(ctx, report, payload)
    copy = out / "train_eval_report.json"
    atomic_write_json(copy, payload)
    return StageResult(stage=STAGE, outputs=[str(report), str(copy)], metadata=metrics)
