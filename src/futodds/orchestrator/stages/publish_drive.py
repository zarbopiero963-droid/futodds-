"""Stage: upload products and verify bit-exact SHA-256 restore."""

from __future__ import annotations

from pathlib import Path

from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.drive_sync import verify_restore
from futodds.orchestrator.errors import IntegrityError
from futodds.orchestrator.fingerprints import manifest_for_paths, sha256_file
from futodds.orchestrator.stages.base import RunContext, StageResult

STAGE = "publish-drive"


def input_paths(ctx: RunContext) -> list[Path]:
    root = Path(ctx.config.products_dir)
    if not root.exists():
        return [root]
    # Exclude this stage's own reports so an idempotent re-run can skip.
    # Exclude this stage and later stages (verify) so a completed DAG does
    # not invalidate the publish fingerprint on the next resume.
    ignored = {"publish-drive", "verify"}
    return sorted(p for p in root.iterdir() if p.name not in ignored) or [root]


def _product_files(ctx: RunContext) -> list[Path]:
    root = Path(ctx.config.products_dir)
    if not root.exists():
        return []
    return sorted(p for p in root.rglob("*") if p.is_file() and not p.name.endswith(".tmp"))


def run(ctx: RunContext) -> StageResult:
    files = _product_files(ctx)
    uploads: list[dict] = []
    mismatches: list[str] = []
    for path in files:
        remote = ctx.transport.upload(path, dest_folder="orchestrator_products")
        # Bit-exact restore: download into a verify directory and compare SHA-256.
        restore_dir = Path(ctx.config.work_dir) / "restore" / "orchestrator_products"
        restored = restore_dir / path.name
        # Use a unique relative name when collisions exist.
        if restored.exists() and sha256_file(restored) != sha256_file(path):
            restored = restore_dir / f"{path.parent.name}__{path.name}"
        ctx.transport.download(remote, restored)
        expected = sha256_file(path)
        try:
            actual = verify_restore(restored, expected)
        except IntegrityError as exc:
            mismatches.append(str(exc))
            continue
        uploads.append(
            {
                "local": str(path),
                "remote": remote.path,
                "sha256": actual,
                "restore_verified": True,
            }
        )
    if mismatches:
        raise IntegrityError(
            "SHA-256 restore verification failed closed:\n- " + "\n- ".join(mismatches)
        )
    manifest = manifest_for_paths(files, root=ctx.config.products_dir)
    report = ctx.product("publish-drive", "publish_report.json")
    _product_json(ctx, report,
        {
            "stage": STAGE,
            "n_uploaded": len(uploads),
            "uploads": uploads,
            "manifest_digest": manifest["digest"],
            "codex_master_written": False,
        },
    )
    state_manifest = ctx.config.state_dir / "output_manifest.json"
    atomic_write_json(state_manifest, manifest)
    return StageResult(
        stage=STAGE,
        outputs=[str(report), str(state_manifest)],
        metadata={"n_uploaded": len(uploads), "digest": manifest["digest"]},
    )
