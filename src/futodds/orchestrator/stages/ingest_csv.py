"""Stage: ZIP unpack, lossless CSV audit, SHA-256, ZSTD partitioning.

Wraps ``futodds.ingest.csv_audit`` (already versioned on GitHub). The ZSTD
partition helper is the box-script protocol promoted into the orchestrator.
"""

from __future__ import annotations

from pathlib import Path

import pyarrow as pa

from futodds.ingest.csv_audit import audit_zip, audit_zip_directory
from futodds.orchestrator.atomic import atomic_write_json, canonicalize_for_product


def _product_json(ctx, path, payload):
    atomic_write_json(path, canonicalize_for_product(payload, ctx.config.work_dir))
    return path

from futodds.orchestrator.stages.base import RunContext, StageResult
from futodds.orchestrator.zstd_partition import write_zstd_partitions

STAGE = "ingest-csv"


def _iter_zips(root: Path) -> list[Path]:
    if not root.exists():
        return []
    found = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".zip"]
    return sorted(found)


def input_paths(ctx: RunContext) -> list[Path]:
    return _iter_zips(Path(ctx.config.incoming_dir)) or [Path(ctx.config.incoming_dir)]


def run(ctx: RunContext) -> StageResult:
    incoming = Path(ctx.config.incoming_dir)
    out_dir = Path(ctx.config.work_dir) / "csv_normalized"
    out_dir.mkdir(parents=True, exist_ok=True)
    zips = _iter_zips(incoming)
    audits = []
    partitions: list[dict] = []
    if zips:
        for archive in zips:
            zip_audit = audit_zip(archive)
            audits.append(zip_audit.to_dict())
            # Re-open the ZIP to materialise lossless CSV cells as ZSTD parts.
            from futodds.ingest.csv_audit import iter_zip_members

            for info, raw in iter_zip_members(archive):
                name = info.filename
                if not name.lower().endswith((".csv", ".txt")):
                    continue
                # audit_csv path already ran; rebuild a string table without inventing types.
                text = raw.decode("utf-8-sig") if raw.startswith(b"\xef\xbb\xbf") else None
                if text is None:
                    try:
                        text = raw.decode("utf-8")
                    except UnicodeDecodeError:
                        text = raw.decode("latin-1")
                import csv as csv_mod
                import io as io_mod
                lines = text.splitlines()
                if not lines:
                    continue
                member = next((m for m in zip_audit.members if m.name == name or m.name.endswith(name)), None)
                delimiter = member.delimiter if member is not None else ","
                rows = list(csv_mod.reader(io_mod.StringIO(text), delimiter=delimiter))
                header = rows[0] if rows else []
                body = rows[1:] if len(rows) > 1 else []
                width = max((len(r) for r in rows), default=0)
                columns = list(header) + [f"extra_col_{i}" for i in range(len(header), width)]
                if not columns:
                    columns = [f"col_{i+1}" for i in range(width or 1)]
                arrays = {c: [] for c in columns}
                arrays["source_row_num"] = []
                for i, row in enumerate(body):
                    padded = list(row) + [""] * (len(columns) - len(row))
                    for c, value in zip(columns, padded):
                        arrays[c].append(value)
                    arrays["source_row_num"].append(i)
                fields = [pa.field("source_row_num", pa.int64())] + [pa.field(c, pa.large_string()) for c in columns]
                table = pa.table(
                    [pa.array(arrays["source_row_num"], type=pa.int64())]
                    + [pa.array(arrays[c], type=pa.large_string()) for c in columns],
                    schema=pa.schema(fields),
                )
                stem = f"{archive.stem}__{Path(name).stem}"
                parts = write_zstd_partitions(table, out_dir / archive.stem, stem)
                partitions.extend(parts)
    else:
        # Still record a directory-level audit when the incoming folder itself is a zip dir.
        if incoming.is_dir():
            for item in audit_zip_directory(incoming):
                audits.append(item.to_dict())
    report = ctx.product("ingest-csv", "csv_audit.json")
    _product_json(ctx, report,
        {
            "stage": STAGE,
            "n_zips": len(zips),
            "audits": audits,
            "partitions": partitions,
            "codex_master_written": False,
        },
    )
    outputs = [str(report), str(out_dir)]
    return StageResult(stage=STAGE, outputs=outputs, metadata={"n_zips": len(zips), "n_partitions": len(partitions)})
