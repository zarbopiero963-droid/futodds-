"""Permanent content-addressed response cache.

Identical consultant queries are never billed twice. The cache is a
directory of JSON documents keyed by SHA-256 of a canonical request
payload and is safe to sync onto Google Drive (no credentials stored).
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def canonical_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def request_fingerprint(
    *,
    model_id: str,
    messages: list[dict[str, Any]],
    extra: dict[str, Any] | None = None,
) -> str:
    document = {
        "model_id": model_id,
        "messages": messages,
        "extra": extra or {},
    }
    digest = hashlib.sha256(canonical_json(document).encode("utf-8")).hexdigest()
    return digest


@dataclass(frozen=True)
class CacheHit:
    fingerprint: str
    path: Path
    payload: dict[str, Any]


class ResponseCache:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "objects").mkdir(parents=True, exist_ok=True)
        (self.root / "index").mkdir(parents=True, exist_ok=True)

    def path_for(self, fingerprint: str) -> Path:
        return self.root / "objects" / fingerprint[:2] / f"{fingerprint}.json"

    def get(
        self,
        *,
        model_id: str,
        messages: list[dict[str, Any]],
        extra: dict[str, Any] | None = None,
    ) -> CacheHit | None:
        fingerprint = request_fingerprint(model_id=model_id, messages=messages, extra=extra)
        path = self.path_for(fingerprint)
        if not path.exists():
            return None
        payload = json.loads(path.read_text(encoding="utf-8"))
        return CacheHit(fingerprint=fingerprint, path=path, payload=payload)

    def put(
        self,
        *,
        model_id: str,
        messages: list[dict[str, Any]],
        response: dict[str, Any],
        extra: dict[str, Any] | None = None,
        tokens: dict[str, int] | None = None,
        cost_usd: str | None = None,
    ) -> CacheHit:
        fingerprint = request_fingerprint(model_id=model_id, messages=messages, extra=extra)
        path = self.path_for(fingerprint)
        path.parent.mkdir(parents=True, exist_ok=True)
        document = {
            "fingerprint": fingerprint,
            "model_id": model_id,
            "messages": messages,
            "extra": extra or {},
            "response": response,
            "tokens": tokens or {},
            "cost_usd": cost_usd or "0",
            "cached_at": datetime.now(timezone.utc).isoformat(),
        }
        self._atomic_write(path, document)
        index_path = self.root / "index" / f"{fingerprint}.json"
        self._atomic_write(
            index_path,
            {
                "fingerprint": fingerprint,
                "model_id": model_id,
                "object_path": str(path.relative_to(self.root)),
                "cached_at": document["cached_at"],
                "cost_usd": document["cost_usd"],
            },
        )
        return CacheHit(fingerprint=fingerprint, path=path, payload=document)

    def contains_secret(self, secret: str) -> list[Path]:
        """Return cache files that unexpectedly contain ``secret`` (should be empty)."""
        if not secret:
            return []
        hits: list[Path] = []
        for path in self.root.rglob("*"):
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            if secret in text:
                hits.append(path)
        return hits

    def _atomic_write(self, path: Path, payload: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=".cache.", suffix=".tmp", dir=str(path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2, ensure_ascii=False)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_name, path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
