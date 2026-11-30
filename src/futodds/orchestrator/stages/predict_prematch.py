"""Stage: generate technical PRE-MATCH forecasts.

Wraps ``futodds.engines.prematch.forecast_from_lambdas``. Outputs are
technical forecasts (NOT_TRAINED / NOT_VALIDATED) and are not a signal
to stake real money. LIVE engines are intentionally absent.
"""

from __future__ import annotations

import json
from pathlib import Path

from futodds.engines.prematch import ENGINE_VERSION, STATUS, forecast_from_lambdas
from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.stages.base import RunContext, StageResult

STAGE = "predict-prematch"


def input_paths(ctx: RunContext) -> list[Path]:
    return [
        Path(ctx.config.work_dir) / "benchmark",
        Path(ctx.config.incoming_dir) / "upcoming_matches.json",
    ]


def _load_upcoming(ctx: RunContext) -> list[dict]:
    candidates = [
        Path(ctx.config.incoming_dir) / "upcoming_matches.json",
        Path(ctx.config.work_dir) / "predictions" / "upcoming_matches.json",
    ]
    for path in candidates:
        if path.is_file():
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, list):
                return payload
            if isinstance(payload, dict):
                return list(payload.get("matches") or payload.get("upcoming") or [])
    # Deterministic technical smoke forecast so the stage is executable
    # without a live fixture list (still labelled NOT_VALIDATED).
    return [{"match_id": "smoke-prematch", "lambda_home": 1.4, "lambda_away": 1.1}]


def run(ctx: RunContext) -> StageResult:
    upcoming = _load_upcoming(ctx)
    forecasts: list[dict] = []
    for row in upcoming:
        lam_h = float(row.get("lambda_home", 1.2))
        lam_a = float(row.get("lambda_away", 1.2))
        book = forecast_from_lambdas(lam_h, lam_a)
        forecasts.append(
            {
                "match_id": row.get("match_id") or row.get("id"),
                "lambda_home": lam_h,
                "lambda_away": lam_a,
                "forecast": book,
                "engine_version": ENGINE_VERSION,
                "status": STATUS,
                "money": "NO_REAL_MONEY",
            }
        )
    report = ctx.product("predict-prematch", "prematch_forecasts.json")
    payload = {
        "stage": STAGE,
        "n": len(forecasts),
        "forecasts": forecasts,
        "status": STATUS,
        "codex_master_written": False,
    }
    _product_json(ctx, report, payload)
    copy = Path(ctx.config.work_dir) / "predictions" / "prematch_forecasts.json"
    copy.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(copy, payload)
    return StageResult(stage=STAGE, outputs=[str(report), str(copy)], metadata={"n": len(forecasts)})
