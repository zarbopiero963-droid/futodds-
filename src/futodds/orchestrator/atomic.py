"""Atomic write-and-rename helpers (same-directory temp + os.replace)."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


def atomic_write_bytes(path: str | Path, data: bytes) -> Path:
    """Write *data* to *path* atomically.

    The temporary file lives in the same directory so ``os.replace`` is
    atomic on POSIX. A leftover ``*.tmp`` file is never used as the
    committed artefact.
    """
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".tmp")
    with tmp.open("wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, dest)
    return dest


def atomic_write_text(path: str | Path, text: str, *, encoding: str = "utf-8") -> Path:
    return atomic_write_bytes(path, text.encode(encoding))


def atomic_write_json(path: str | Path, payload: Any, *, indent: int = 2) -> Path:
    text = json.dumps(payload, indent=indent, sort_keys=True, default=str)
    if not text.endswith("\n"):
        text += "\n"
    return atomic_write_text(path, text)


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


TIMESTAMP_KEYS = frozenset({"updated_at", "created_at", "started_at", "finished_at", "acquired_at"})


def canonicalize_for_product(payload, root: str | Path):
    """Make a product document bit-stable across work directories and clocks.

    Absolute paths under *root* become POSIX-relative. Wall-clock timestamp
    keys are dropped so two equivalent runs produce the same SHA-256.
    """
    root_s = str(Path(root).resolve())

    def walk(value):
        if isinstance(value, dict):
            return {k: walk(v) for k, v in value.items() if k not in TIMESTAMP_KEYS}
        if isinstance(value, list):
            return [walk(v) for v in value]
        if isinstance(value, (str, Path)):
            text = str(value)
            # Relativise a pure path or any embedded absolute work-dir prefix
            # so product documents stay bit-stable across work directories.
            text = _relative_product_text(text, (root_s, str(root)))
            return text
        return value

    return walk(payload)


def _relative_product_text(text: str, roots: tuple[str, ...]) -> str:
    """Strip recognized work-root prefixes in pure paths and diagnostic text."""
    prefixes = {root for raw in roots if raw for root in
                (raw, raw.replace("\\", "/"), raw.replace("/", "\\"))}
    for prefix in sorted(prefixes, key=lambda p: (-len(p), p)):
        if text == prefix:
            return "."
        for sep in ("/", "\\"):
            marker = prefix + sep
            if text.startswith(marker):
                # The whole field begins with a known work path.
                return text[len(marker):].replace("\\", "/")
            text = text.replace(marker, "")
    return text
