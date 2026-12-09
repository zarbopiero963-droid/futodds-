"""E13 admission only. Authenticity is external to these hash-bound inputs."""
import hashlib
import hmac
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone

SCHEMA = "futodds/e13-point-in-time/v1"
KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
SHA = re.compile(r"[a-f0-9]{64}")


@dataclass(frozen=True)
class Preflight:
    mode: str
    fixtures: int
    observations: int
    dataset_sha256: str
    receipt_sha256: str
    decision: str


def _check(condition, reason):
    if not condition:
        raise ValueError(reason)


def _key(value):
    _check(isinstance(value, str) and KEY.fullmatch(value), "invalid identity")
    return value


def _utc(value):
    _check(isinstance(value, str) and "T" in value, "timestamp required")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        _check(dt.tzinfo is not None, "timezone required")
        return dt.astimezone(timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise ValueError("invalid timestamp") from exc


def _shape(obj, fields):
    _check(isinstance(obj, dict) and set(obj) == set(fields.split()), "schema mismatch")


def _bytes(payload, pin):
    _check(isinstance(payload, bytes) and 0 < len(payload) <= 8_000_000, "evidence size")
    _check(isinstance(pin, str) and SHA.fullmatch(pin), "independent SHA required")
    _check(hmac.compare_digest(hashlib.sha256(payload).hexdigest(), pin), "SHA mismatch")

    def unique(items):
        result = {}
        for k, v in items:
            _check(k not in result, "duplicate JSON key")
            result[k] = v
        return result

    def reject_constant(_):
        raise ValueError("invalid JSON constant")

    return json.loads(payload.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=reject_constant)


def preflight(dataset_bytes, receipt_bytes, *, dataset_sha256, receipt_sha256,
              source_namespace, canonical_namespace, required_features,
              mode="observed"):
    """Pins and namespaces must come from an independent trusted caller.

    This checks admission evidence structure, not the authenticity of the
    caller, provider, clock, crosswalk, holdout or ability to train.
    """
    _check(mode in ("observed", "estimated_replay", "synthetic"), "invalid mode")
    _key(source_namespace)
    _key(canonical_namespace)
    features = frozenset(_key(x) for x in required_features)
    _check(features and "final_result" not in features, "invalid required features")
    data = _bytes(dataset_bytes, dataset_sha256)
    evidence = _bytes(receipt_bytes, receipt_sha256)
    _shape(data, "schema mode source_namespace canonical_namespace fixtures")
    _shape(evidence, "schema mode source_namespace canonical_namespace dataset_sha256 observations")
    for x in (data, evidence):
        _check((x["schema"], x["mode"], x["source_namespace"], x["canonical_namespace"])
               == (SCHEMA, mode, source_namespace, canonical_namespace),
               "mode, schema or namespace mismatch")
    _check(evidence["dataset_sha256"] == dataset_sha256, "receipt dataset binding")
    _check(isinstance(data["fixtures"], list) and data["fixtures"], "fixtures required")
    _check(isinstance(evidence["observations"], list), "observations required")
    receipts = {}
    receipt_ids = set()
    for r in evidence["observations"]:
        _shape(r, "capture_id fixture field source_sha256 source_ordinal observed_at basis")
        cap = _key(r["capture_id"])
        _check(isinstance(r["source_sha256"], str) and SHA.fullmatch(r["source_sha256"])
               and type(r["source_ordinal"]) is int and r["source_ordinal"] >= 0,
               "source provenance required")
        k = (_key(r["fixture"]), _key(r["field"]))
        _check(k not in receipts and cap not in receipt_ids, "duplicate observation")
        receipt_ids.add(cap)
        _check(r["basis"] == {"observed": "authenticated_capture",
                              "estimated_replay": "explicit_proxy",
                              "synthetic": "fixture"}[mode], "invalid availability basis")
        receipts[k] = _utc(r["observed_at"])

    source_ids, canonical_ids = set(), set()
    for f in data["fixtures"]:
        _shape(f, "source_id fixture home away competition season kickoff cutoff")
        source, fixture = _key(f["source_id"]), _key(f["fixture"])
        _check(source not in source_ids and fixture not in canonical_ids,
               "ambiguous fixture crosswalk")
        source_ids.add(source)
        canonical_ids.add(fixture)
        _check(_key(f["home"]) != _key(f["away"]), "home and away collide")
        _key(f["competition"])
        _key(f["season"])
        kickoff, cutoff = _utc(f["kickoff"]), _utc(f["cutoff"])
        _check(cutoff < kickoff, "not a pre-match cutoff")
        for field in features | {"final_result"}:
            value = receipts.pop((fixture, field), None)
            _check(value is not None, "required observation missing")
            _check(value > kickoff if field == "final_result" else value < cutoff,
                   "observation outside permitted time")
    _check(not receipts, "unbound observations")
    decision = "OBSERVED_STRUCTURE_VERIFIED" if mode == "observed" else "RESEARCH_ONLY"
    return Preflight(mode, len(canonical_ids), len(evidence["observations"]),
                     dataset_sha256, receipt_sha256, decision)
