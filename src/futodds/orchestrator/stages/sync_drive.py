"""Stage: download remote files and detect new or changed artefacts."""

from __future__ import annotations

from pathlib import Path

from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.drive_sync import (
    diff_manifest,
    list_source_files,
    load_manifest,
    manifest_from_listing,
    save_manifest,
)
from futodds.orchestrator.stages.base import RunContext, StageResult

STAGE = "sync-drive"


def input_paths(ctx: RunContext) -> list[Path]:
    # Remote listing is fingerprinted by the runner. Do not include the
    # local manifest this stage writes, or an idempotent re-run would
    # never skip.
    return []


def run(ctx: RunContext) -> StageResult:
    listing = list_source_files(ctx.transport)
    current = manifest_from_listing(listing)
    manifest_path = ctx.config.state_dir / "drive_manifest.json"
    previous = load_manifest(manifest_path)
    delta = diff_manifest(previous, current)
    incoming = Path(ctx.config.incoming_dir)
    incoming.mkdir(parents=True, exist_ok=True)
    downloaded: list[str] = []
    for rel in delta["added"] + delta["changed"]:
        dest = incoming / rel
        remote = next(item for item in listing if item.path == rel)
        ctx.transport.download(remote, dest)
        downloaded.append(str(dest))
    # Unchanged files are still materialised if missing locally (first sync / resume).
    for rel in delta["unchanged"]:
        dest = incoming / rel
        if not dest.is_file():
            remote = next(item for item in listing if item.path == rel)
            ctx.transport.download(remote, dest)
            downloaded.append(str(dest))
    save_manifest(manifest_path, current)
    report = ctx.product("sync-drive", "sync_report.json")
    _product_json(ctx, report,
        {
            "stage": STAGE,
            "drive_mode": ctx.transport.mode,
            "delta": delta,
            "downloaded": downloaded,
            "n_remote": current["n_files"],
        },
    )
    return StageResult(
        stage=STAGE,
        outputs=[str(manifest_path), str(report), str(incoming)],
        metadata={"delta": delta, "downloaded": downloaded, "n_remote": current["n_files"]},
    )
