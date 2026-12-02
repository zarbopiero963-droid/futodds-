"""Authoritative, conditionally published product manifests.

Readers trust only an elected PRODUCTS_MANIFEST. Product bytes are immutable
and content-addressed; this module never overwrites a published manifest
or a product file.
"""

from __future__ import annotations

import json
import re
from typing import Any, Iterable

from futodds.parquet_master.errors import DriveError, FenceError

MANIFEST_PREFIX = "PRODUCTS_MANIFEST__"
MANIFEST_SCHEMA = "PARQUET_MASTER_PRODUCTS_MANIFEST_V1"
# Drive-safe run_id (colons are legal but we normalise for names).
_UNSAFE = re.compile(r"[^A-Za-z0-9._-]+")


def sanitize_run_id(run_id: str) -> str:
    text = (run_id or "").strip().replace(":", ".")
    text = _UNSAFE.sub(".", text)
    if not text:
        raise DriveError("run_id is required to name an immutable product or manifest")
    return text


def content_addressed_name(original_name: str, run_id: str, sha256: str) -> str:
    """Immutable product filename: original stem + run_id + sha256 + suffix."""
    from pathlib import Path

    if not sha256 or len(sha256) < 32:
        raise DriveError("content-addressed product name requires a SHA-256 digest")
    path = Path(original_name)
    return f"{path.stem}__run_{sanitize_run_id(run_id)}__sha256_{sha256}{path.suffix}"


def manifest_name(fencing_token: int, run_id: str, body_sha256: str) -> str:
    return (
        f"{MANIFEST_PREFIX}token_{int(fencing_token)}__"
        f"run_{sanitize_run_id(run_id)}__sha256_{body_sha256[:16]}.json"
    )


def is_manifest_name(name: str) -> bool:
    return (name or "").startswith(MANIFEST_PREFIX) and name.endswith(".json")


def elect_by_created_time_id(objs: list[Any]) -> Any | None:
    """Deterministic winner: min(createdTime, id). Fail closed if createdTime is missing."""
    if not objs:
        return None
    missing = [getattr(o, "file_id", None) or getattr(o, "name", "?") for o in objs if not (getattr(o, "created_time", None) or "")]
    if missing:
        raise DriveError(
            f"fail-closed: missing createdTime on {missing}; cannot elect a winner"
        )
    return min(objs, key=lambda o: (o.created_time, o.file_id))


def _token_of(payload: dict[str, Any]) -> int:
    return int(payload.get("fencing_token"))


def elect_manifest(
    candidates: list[tuple[Any, dict[str, Any]]],
    *,
    lock_run_id: str | None = None,
    lock_fencing_token: int | None = None,
) -> tuple[Any, dict[str, Any]]:
    """Elect the authoritative manifest.

    Highest fencing_token wins. Equal top tokens with different run_ids are
    rejected. Equal token + same run_id elects min(createdTime, id).
    If a lock identity is supplied, the elected manifest must match it.
    """
    if not candidates:
        raise DriveError("no PRODUCTS_MANIFEST found; readers refuse to infer products from loose files")
    scored = []
    for obj, payload in candidates:
        if payload.get("schema") != MANIFEST_SCHEMA:
            continue
        try:
            token = _token_of(payload)
        except (TypeError, ValueError):
            continue
        run_id = payload.get("run_id") or ""
        scored.append((token, run_id, obj, payload))
    if not scored:
        raise DriveError("no PRODUCTS_MANIFEST with a valid schema and fencing_token")
    top_token = max(s[0] for s in scored)
    top = [s for s in scored if s[0] == top_token]
    run_ids = {s[1] for s in top}
    if len(run_ids) > 1:
        raise FenceError(
            f"ambiguous manifests at fencing_token={top_token} with different run_ids "
            f"{sorted(run_ids)}; readers fail closed"
        )
    # same token, same run_id: earliest createdTime + id
    objects = [s[2] for s in top]
    winner_obj = elect_by_created_time_id(objects)
    winner = next(s for s in top if s[2].file_id == winner_obj.file_id)
    _, run_id, obj, payload = winner
    if lock_run_id is not None and run_id != lock_run_id:
        raise FenceError(
            f"elected manifest run_id {run_id!r} does not match elected lock run_id {lock_run_id!r}"
        )
    if lock_fencing_token is not None and top_token != int(lock_fencing_token):
        raise FenceError(
            f"elected manifest fencing_token {top_token} does not match elected lock token {lock_fencing_token}"
        )
    return obj, payload


def assert_publish_preconditions(
    prior: tuple[Any, dict[str, Any]] | None,
    *,
    fencing_token: int,
    run_id: str,
    expected_prior_token: int | None,
    expected_prior_id: str | None,
) -> None:
    """Conditional publication against the previously elected manifest."""
    if prior is None:
        if expected_prior_token not in (None, 0):
            raise FenceError(
                f"no prior manifest exists but publisher expected prior token {expected_prior_token}"
            )
        if expected_prior_id:
            raise FenceError("no prior manifest exists but publisher expected a prior file id")
        return
    prior_obj, prior_payload = prior
    prior_token = _token_of(prior_payload)
    prior_run = prior_payload.get("run_id") or ""
    if expected_prior_token is not None and int(expected_prior_token) != prior_token:
        raise FenceError(
            f"prior manifest token {prior_token} != expected {expected_prior_token}; refusing publish"
        )
    if expected_prior_id and expected_prior_id != prior_obj.file_id:
        raise FenceError(
            f"prior manifest id {prior_obj.file_id} != expected {expected_prior_id}; refusing publish"
        )
    if int(fencing_token) < prior_token:
        raise FenceError(
            f"stale owner cannot publish manifest: writer token {fencing_token} < prior {prior_token}"
        )
    if int(fencing_token) == prior_token and run_id != prior_run:
        raise FenceError(
            f"equal fencing_token {fencing_token} with a different run_id than the prior manifest; refusing publish"
        )
