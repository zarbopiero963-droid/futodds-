"""Draft E12 point-in-time profile joins, offline and synthetic-only."""
from __future__ import annotations

from datetime import datetime
import hashlib
import hmac
import json
import math
import re

SCHEMA = "futodds.e12.availability.draft2"
MAX_BYTES = 500_000
MAX_ROWS = 2_000
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z")
SHA = re.compile(r"[0-9a-f]{64}")
ENTITY = re.compile(r"SYNTHETIC-[A-Z0-9_-]{1,48}")
FEATURE = re.compile(r"[a-z][a-z0-9_]{0,47}")
ROW_FIELDS = {"entity", "feature", "event_utc", "available_utc", "quality", "availability_basis", "value"}
BASIS = {"VERIFIED": "OBSERVED_PUBLICATION",
         "INFERRED": "SOURCE_DAY_INFERRED",
         "UNKNOWN": "UNAVAILABLE"}


class JoinContractError(ValueError):
    """Invalid or ambiguous draft input."""


def _instant(value: object) -> datetime:
    if type(value) is not str or UTC.fullmatch(value) is None:
        raise JoinContractError("UTC instant required")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        raise JoinContractError("UTC instant required") from None


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise JoinContractError("duplicate JSON field")
        result[key] = value
    return result


def _literal(value):
    raise JoinContractError("nonfinite JSON value")


def _valid_numeric(value):
    return ((type(value) is int and abs(value) <= 2**53)
            or (type(value) is float and math.isfinite(value)))


def join_as_of(manifest: bytes, verified_manifest_sha256: str, *, entity: str,
               feature: str, cutoff_utc: str, kickoff_utc: str) -> dict:
    """Load bounded manifest bytes exactly matching an externally pinned digest.

    VERIFIED/OBSERVED_PUBLICATION are fixture metadata, not proof of provider
    event time, publication or custody. Inferred source-day capture is never
    eligible. Both event and observed publication must strictly precede cutoff.
    Latest eligible event wins; its latest eligible publication revises it.
    """
    if type(manifest) is not bytes or not 1 <= len(manifest) <= MAX_BYTES:
        raise JoinContractError("manifest byte limit")
    if type(verified_manifest_sha256) is not str or not SHA.fullmatch(verified_manifest_sha256):
        raise JoinContractError("expected SHA-256 pin")
    if not hmac.compare_digest(hashlib.sha256(manifest).hexdigest(), verified_manifest_sha256):
        raise JoinContractError("manifest digest mismatch")
    if type(entity) is not str or ENTITY.fullmatch(entity) is None:
        raise JoinContractError("synthetic entity required")
    if type(feature) is not str or FEATURE.fullmatch(feature) is None:
        raise JoinContractError("feature name")
    cutoff, kickoff = _instant(cutoff_utc), _instant(kickoff_utc)
    if cutoff >= kickoff:
        raise JoinContractError("cutoff must precede kickoff")
    try:
        raw = json.loads(manifest.decode("utf-8"), object_pairs_hook=_pairs,
                         parse_constant=_literal)
    except JoinContractError:
        raise
    except (ValueError, RecursionError):
        raise JoinContractError("invalid manifest JSON") from None
    if type(raw) is not dict or set(raw) != {"schema", "rows"} or raw["schema"] != SCHEMA:
        raise JoinContractError("manifest envelope")
    rows = raw["rows"]
    if type(rows) is not list or len(rows) > MAX_ROWS:
        raise JoinContractError("manifest row limit")
    seen = set()
    winner = None
    rank = None
    for row in rows:
        if type(row) is not dict or set(row) != ROW_FIELDS:
            raise JoinContractError("row fields")
        row_entity, row_feature = row["entity"], row["feature"]
        if (type(row_entity) is not str or ENTITY.fullmatch(row_entity) is None
            or type(row_feature) is not str or FEATURE.fullmatch(row_feature) is None):
            raise JoinContractError("row key")
        if not _valid_numeric(row["value"]):
            raise JoinContractError("finite numeric feature required")
        event = _instant(row["event_utc"])
        quality, published_raw = row["quality"], row["available_utc"]
        if type(quality) is not str or quality not in BASIS:
            raise JoinContractError("availability quality")
        if row["availability_basis"] != BASIS[quality]:
            raise JoinContractError("availability basis does not match quality")
        if quality == "UNKNOWN":
            if published_raw is not None:
                raise JoinContractError("unknown availability must be null")
            continue
        published = _instant(published_raw)
        if published < event:
            raise JoinContractError("publication predates event")
        if quality != "VERIFIED" or event >= cutoff or published >= cutoff:
            continue
        if (row_entity, row_feature) != (entity, feature):
            continue
        event_publication = (event, published)
        if event_publication in seen:
            raise JoinContractError("ambiguous eligible revision")
        seen.add(event_publication)
        if rank is None or event_publication > rank:
            rank = event_publication
            winner = row
    return {
        "manifest_sha256": verified_manifest_sha256,
        "asof_status": "ELIGIBLE_FIXTURE" if winner is not None else "MISSING_VERIFIED_ASOF",
        "selection": None if winner is None else {
            "event_utc": winner["event_utc"],
            "available_utc": winner["available_utc"],
            "availability_basis": winner["availability_basis"],
            "value": winner["value"],
        },
    }
