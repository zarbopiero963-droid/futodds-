"""Stage: HARD TEST + fail-closed REAL_DATA TEST runner hook.

Invokes ``futodds.benchmark.certification.require_all_mandatory`` when
``FUTODDS_STRICT_DATA=1`` (or ``config.strict_data``). A missing mandatory
dataset is a failure, never a skip. This stage also records the SHA-256
output manifest for the current work directory.
"""

from __future__ import annotations

from pathlib import Path

from futodds.benchmark.certification import CertificationError, require_all_mandatory
from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.errors import StageError
from futodds.orchestrator.fingerprints import manifest_for_paths
from futodds.orchestrator.stages.base import RunContext, StageResult

STAGE = "verify"


def input_paths(ctx: RunContext) -> list[Path]:
    root = Path(ctx.config.products_dir)
    if not root.exists():
        return [root]
    return sorted(p for p in root.iterdir() if p.name != "verify") or [root]


def run(ctx: RunContext) -> StageResult:
    science_dir = ctx.config.science_outputs_dir
    cert: dict = {"checked": False, "strict": bool(ctx.config.strict_data)}
    if ctx.config.strict_data:
        try:
            found = require_all_mandatory(mode="FULL", outputs_dir=science_dir or Path(ctx.config.work_dir) / "profiles")
            cert = {"checked": True, "strict": True, "datasets": {k: str(v) for k, v in found.items()}}
        except (KeyboardInterrupt, SystemExit, GeneratorExit):
            raise
        except BaseException as exc:
            # pytest.fail raises an OutcomeException that may not subclass Exception.
            # The orchestrator must still fail closed (never skip) and surface StageError.
            raise StageError(f"Fail-closed REAL_DATA / FULL certification failed: {exc}") from exc

    products = Path(ctx.config.products_dir)
    manifest = manifest_for_paths([products], root=products) if products.exists() else {"files": [], "n_files": 0, "digest": None}
    report = ctx.product("verify", "verify_report.json")
    payload = {
        "stage": STAGE,
        "certification": cert,
        "product_manifest": manifest,
        "codex_master_written": False,
        "notes": [
            "HARD and REAL_DATA suites are executed with make test-hard / make test-real-data / make test-full.",
            "Absence of a mandatory dataset in STRICT/FULL mode is a failure, never a skip.",
        ],
    }
    _product_json(ctx, report, payload)
    return StageResult(stage=STAGE, outputs=[str(report)], metadata=cert)
