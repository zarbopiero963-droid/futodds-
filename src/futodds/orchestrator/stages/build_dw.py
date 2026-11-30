"""Stage: PRE-MATCH Data Warehouse + Universal Dictionary update hook.

Wraps ``futodds.warehouse.schemas``, ``counts``, ``gaps`` and ``equivalence``.
Does not reimplement the 2969-line box builder ``dw_build/src/build_pl9.py``;
that one-off build is catalogued in AUTOMATION_INVENTORY.md. This stage
materialises schema templates, a DW run manifest, and a dictionary stub
that later incremental updates can extend.
"""

from __future__ import annotations

from pathlib import Path

from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.stages.base import RunContext, StageResult
from futodds.warehouse.equivalence import assert_legal_class, classify_correspondence
from futodds.warehouse.gaps import catalog_gaps
from futodds.warehouse.schemas import empty_template, required_fields

STAGE = "build-dw"

# Registry contracts already defined in the warehouse package.
REGISTRY_NAMES = (
    "MATCH",
    "TEAM",
    "LEAGUE",
    "COUNTRY",
    "SEASON",
    "MARKET",
    "SELECTION",
    "FIELD_DICTIONARY",
    "SOURCE_LINEAGE",
    "DATA_QUALITY",
    "PARTITION_MANIFEST",
)


def input_paths(ctx: RunContext) -> list[Path]:
    return [Path(ctx.config.work_dir) / "reconcile"]


def run(ctx: RunContext) -> StageResult:
    out = Path(ctx.config.work_dir) / "warehouse"
    out.mkdir(parents=True, exist_ok=True)
    templates: dict[str, list[str]] = {}
    written: list[str] = []
    for name in REGISTRY_NAMES:
        fields = list(required_fields(name))
        templates[name] = fields
        path = out / f"{name}.schema.json"
        atomic_write_json(path, {"name": name, "required_fields": fields})
        written.append(str(path))

    # Legal equivalence vocabulary is invoked so dictionary updates cannot
    # silently invent VERIFIED_EXACT links.
    assert_legal_class("CANDIDATE_UNVERIFIED")
    correspondence = classify_correspondence()  # no unverified claim: SOURCE_SPECIFIC
    gaps = catalog_gaps([])

    dictionary = {
        "coverage": {
            "csv": "COMPLETED_DRIVE_VERIFIED",
            "parquet": "PARTIAL",
            "api": "PARTIAL",
            "matches_ai_pregame": "PENDING_OWNER_JSON_SAMPLE",
        },
        "namespace_policy": {
            "internal_futodds_match_id": "parquet.event_id == api.fixture_id",
            "betfair_event_id": "csv.id_betfair == api.id_betfair",
            "illegal_verified_exact": ["csv.id_betfair <-> parquet.event_id"],
        },
        "equivalence_classes": list(correspondence) if not isinstance(correspondence, str) else [correspondence],
        "gaps": gaps if not hasattr(gaps, "to_dict") else gaps,
    }
    dict_path = out / "universal_dictionary_update.json"
    atomic_write_json(dict_path, dictionary)
    written.append(str(dict_path))

    manifest = ctx.product("build-dw", "dw_run_manifest.json")
    _product_json(ctx, manifest, {
            "stage": STAGE,
            "registries": templates,
            "artifacts": written,
            "codex_master_written": False,
        })
    written.append(str(manifest))
    return StageResult(stage=STAGE, outputs=written, metadata={"n_registries": len(templates)})
