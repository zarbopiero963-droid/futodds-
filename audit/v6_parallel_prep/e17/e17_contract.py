"""Draft E17 read-only record validator. Valid shape is not scientific validation."""
from __future__ import annotations

from datetime import datetime
import math
import re

MARKETS = {"1X2_FT": frozenset(("home", "draw", "away")),
           "BTTS": frozenset(("yes", "no"))}
SCHEMA = "futodds.e17.prematch-record.draft1"
FIELDS = frozenset(("schema", "match_id", "mode", "market", "kickoff_utc",
                    "cutoff_utc", "as_of_utc", "latest_feature_available_utc",
                    "dataset_sha256", "model_sha256", "engine_version",
                    "status", "reason", "probabilities", "training",
                    "validation", "money"))
REASONS = frozenset(("MISSING_SOURCE", "MISSING_MODEL", "MISSING_TIMESTAMPS",
                     "NOT_APPLICABLE"))
_UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z")
_SHA = re.compile(r"[0-9a-f]{64}")
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
_VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")


class RecordContractError(ValueError):
    """The record violates the preliminary E17 contract."""


def _instant(value: object, key: str) -> datetime:
    if type(value) is not str or not _UTC.fullmatch(value):
        raise RecordContractError(key)
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        raise RecordContractError(key) from None


def _digest(value: object, key: str, *, missing: bool) -> None:
    if missing and value is None:
        return
    if type(value) is not str or not _SHA.fullmatch(value) or value == "0" * 64:
        raise RecordContractError(key)


def validate_prematch_record(record: object) -> None:
    """Check a decoded JSON object without mutation, I/O, or provenance certification."""
    if type(record) is not dict or set(record) != FIELDS:
        raise RecordContractError("record fields")
    if record["schema"] != SCHEMA or record["mode"] != "PRE_MATCH":
        raise RecordContractError("PRE-MATCH envelope required")
    if any(record[key] != expected for key, expected in (
        ("training", "NOT_TRAINED"), ("validation", "NOT_VALIDATED"),
        ("money", "NO_REAL_MONEY"),
    )):
        raise RecordContractError("unqualified records only")
    if type(record["match_id"]) is not str or not _ID.fullmatch(record["match_id"]):
        raise RecordContractError("match_id")
    if type(record["engine_version"]) is not str or not _VERSION.fullmatch(record["engine_version"]):
        raise RecordContractError("engine_version")
    market = record["market"]
    if type(market) is not str or market not in MARKETS:
        raise RecordContractError("unqualified market")
    status = record["status"]
    if status not in ("TECHNICAL", "MISSING"):
        raise RecordContractError("status")
    missing = status == "MISSING"
    kickoff = _instant(record["kickoff_utc"], "kickoff_utc")
    cutoff = _instant(record["cutoff_utc"], "cutoff_utc")
    as_of = _instant(record["as_of_utc"], "as_of_utc")
    if not cutoff <= as_of < kickoff:
        raise RecordContractError("cutoff <= as_of < kickoff required")
    last = record["latest_feature_available_utc"]
    if not (missing and last is None):
        if _instant(last, "latest_feature_available_utc") >= cutoff:
            raise RecordContractError("feature must be available strictly before cutoff")
    for field in ("dataset_sha256", "model_sha256"):
        _digest(record[field], field, missing=missing)
    probs, reason = record["probabilities"], record["reason"]
    if missing:
        if probs is not None or type(reason) is not str or reason not in REASONS:
            raise RecordContractError("missing records require a reason and null probabilities")
        return
    if reason is not None or type(probs) is not dict or set(probs) != MARKETS[market]:
        raise RecordContractError("outcome set")
    # Range check before fsum also rejects oversized JSON integers, without coercion.
    if any(type(p) not in (int, float) or not 0 <= p <= 1 for p in probs.values()):
        raise RecordContractError("probabilities must be finite JSON numbers in [0,1]")
    if not math.isclose(math.fsum(probs.values()), 1, abs_tol=1e-12, rel_tol=0):
        raise RecordContractError("probabilities must sum to one")
