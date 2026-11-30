"""SHA-256 fingerprints for stage inputs, outputs and manifests.

Reuses ``futodds.ingest.csv_audit.sha256_file`` / ``sha256_bytes`` so the
orchestrator does not grow a second hash implementation.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable, Mapping

from futodds.ingest.csv_audit import sha256_bytes, sha256_file

__all__ = [
    "sha256_file",
    "sha256_bytes",
    "sha256_json",
    "fingerprint_paths",
    "manifest_for_paths",
    "manifest_digest",
]


def sha256_json(payload: Any) -> str:
    canonical = json.dumps(payload, sort_keys=True, default=str, separators=(",", ":"))
    return sha256_bytes(canonical.encode("utf-8"))


def fingerprint_paths(paths: Iterable[str | Path], *, extra: Mapping[str, Any] | None = None) -> str:
    """Stable fingerprint of a set of files plus optional extra config.

    Missing paths are recorded as ``None`` so a later appearance of the
    file changes the fingerprint and prevents a false skip.
    """
    entries: list[dict[str, Any]] = []
    for raw in sorted({str(Path(p)) for p in paths}):
        path = Path(raw)
        if path.is_file():
            entries.append(
                {
                    "path": raw,
                    "sha256": sha256_file(path),
                    "size": path.stat().st_size,
                }
            )
        elif path.is_dir():
            # Fingerprint a directory by the sorted set of regular files.
            files = sorted(p for p in path.rglob("*") if p.is_file() and not p.name.endswith(".tmp"))
            entries.append(
                {
                    "path": raw,
                    "type": "directory",
                    "contents": [
                        {"path": str(f.relative_to(path)), "sha256": sha256_file(f), "size": f.stat().st_size}
                        for f in files
                    ],
                }
            )
        else:
            entries.append({"path": raw, "sha256": None, "missing": True})
    payload: dict[str, Any] = {"entries": entries}
    if extra:
        payload["extra"] = dict(extra)
    return sha256_json(payload)


def manifest_for_paths(paths: Iterable[str | Path], *, root: Path | None = None) -> dict[str, Any]:
    """Build a SHA-256 manifest of existing regular files (ignores ``*.tmp``)."""
    files: list[Path] = []
    for raw in paths:
        path = Path(raw)
        if path.is_file():
            files.append(path)
        elif path.is_dir():
            files.extend(sorted(p for p in path.rglob("*") if p.is_file() and not p.name.endswith(".tmp")))
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    for path in files:
        key = str(path.resolve())
        if key in seen:
            continue
        seen.add(key)
        rel = str(path.relative_to(root)) if root is not None else str(path)
        records.append({"path": rel, "sha256": sha256_file(path), "size": path.stat().st_size})
    records.sort(key=lambda r: r["path"])
    return {
        "files": records,
        "n_files": len(records),
        "digest": manifest_digest(records),
    }


def manifest_digest(records: list[Mapping[str, Any]] | dict[str, Any]) -> str:
    if isinstance(records, dict):
        files = records.get("files", records)
    else:
        files = records
    # Digest only path + sha256 so size-only metadata changes do not fork the id.
    payload = [{"path": r["path"], "sha256": r["sha256"]} for r in files]
    return sha256_json(payload)


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
