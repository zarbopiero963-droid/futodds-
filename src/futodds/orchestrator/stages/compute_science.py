"""Stage: incremental mathematics and indicator updates.

Wraps the 511-slot scientific catalog and scoring helpers. Does not
invent formulas or declare scientific validation.
"""

from __future__ import annotations

from pathlib import Path

from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.stages.base import RunContext, StageResult
from futodds.science.catalog import load_and_validate, status_breakdown

STAGE = "compute-science"


def input_paths(ctx: RunContext) -> list[Path]:
    return [Path(ctx.config.work_dir) / "profiles"]


def run(ctx: RunContext) -> StageResult:
    catalog = load_and_validate()
    breakdown = status_breakdown(catalog)
    out = Path(ctx.config.work_dir) / "science"
    out.mkdir(parents=True, exist_ok=True)
    report = ctx.product("compute-science", "science_status.json")
    payload = {
        "stage": STAGE,
        "catalog_slots": len(list(catalog)) if not isinstance(catalog, dict) else catalog.get("n_slots") or len(catalog.get("slots", catalog)),
        "status_breakdown": breakdown,
        "scientifically_validated": 0,
        "notes": [
            "Technical implementation is distinct from scientific validation.",
            "No superiority versus Futodds is declared.",
            "No formula is invented for UNRESOLVED slots.",
        ],
        "codex_master_written": False,
    }
    # len(catalog) may fail; compute slot count robustly.
    try:
        from futodds.science.catalog import iter_slots

        payload["catalog_slots"] = sum(1 for _ in iter_slots(catalog))
    except Exception:
        pass
    _product_json(ctx, report, payload)
    copy = out / "science_status.json"
    atomic_write_json(copy, payload)
    return StageResult(
        stage=STAGE,
        outputs=[str(report), str(copy)],
        metadata={"breakdown": breakdown},
    )
