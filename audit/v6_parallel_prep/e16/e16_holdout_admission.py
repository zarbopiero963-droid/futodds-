"""E16 synthetic admission boundary, before scoring or promotion."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import hmac
import json
import re
import sys

KEYS = {"match_ref", "market", "league", "kickoff_utc", "cutoff_utc"}
MARKETS = {"1x2_ft", "btts_ft"}
SHA = re.compile(r"[0-9a-f]{64}")
UTC = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
FIXTURE = re.compile(r"SYNTHETIC-[A-Z0-9_-]{1,48}")
REG_KEYS = {"scope", "frozen_utc", "selection_complete_utc", "holdout_start_utc",
            "holdout_end_utc", "settlement_sha256", "baseline_method_sha256",
            "candidate_artifact_sha256", "baseline_kind", "cohort"}
QUOTE_KEYS = KEYS | {"available_utc", "settlement_sha256", "source_sha256", "baseline_kind"}
CANDIDATE_KEYS = KEYS | {"available_utc", "fit_data_max_utc", "settlement_sha256", "artifact_sha256"}
MAX_BYTES = 100_000
MAX_ROWS = 100


class AdmissionError(ValueError):
    """Invalid or mismatched comparison inputs."""


def _digest(value):
    return type(value) is str and SHA.fullmatch(value) and value != "0" * 64


def _utc(value):
    if type(value) is not str or UTC.fullmatch(value) is None:
        raise AdmissionError("UTC timestamp")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        raise AdmissionError("UTC timestamp") from None


def _key(row):
    for name in ("match_ref", "league"):
        if type(row[name]) is not str or not FIXTURE.fullmatch(row[name]):
            raise AdmissionError("synthetic identifier required")
    if type(row["market"]) is not str or row["market"] not in MARKETS:
        raise AdmissionError("unsupported settlement market")
    kickoff, cutoff = _utc(row["kickoff_utc"]), _utc(row["cutoff_utc"])
    if cutoff >= kickoff:
        raise AdmissionError("cutoff must precede kickoff")
    return (row["match_ref"], row["market"], row["league"], kickoff, cutoff)


def _closed(record, fields):
    if type(record) is not dict or set(record) != fields:
        raise AdmissionError("unexpected evidence fields")


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise AdmissionError("duplicate JSON field")
        result[key] = value
    return result


def registration_digest(registration):
    return hashlib.sha256(json.dumps(registration, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def admit(payload, *, expected_registration_sha256):
    """Check declared pre-registration and matched synthetic evidence; not OOS proof."""
    _closed(payload, {"registration", "candidate", "baseline"})
    reg = payload["registration"]
    _closed(reg, REG_KEYS)
    if not _digest(expected_registration_sha256) or not hmac.compare_digest(
        expected_registration_sha256, registration_digest(reg)
    ):
        raise AdmissionError("registration pin mismatch")
    if reg["scope"] != "SYNTHETIC_ONLY" or reg["baseline_kind"] not in (
        "SCIENTIFIC_FIXTURE", "BOOKMAKER_FIXTURE", "EXCHANGE_FIXTURE"
    ):
        raise AdmissionError("unsupported comparison source")
    for field in ("settlement_sha256", "baseline_method_sha256", "candidate_artifact_sha256"):
        if not _digest(reg[field]):
            raise AdmissionError("invalid digest")
    frozen = _utc(reg["frozen_utc"])
    start, end = _utc(reg["holdout_start_utc"]), _utc(reg["holdout_end_utc"])
    if not _utc(reg["selection_complete_utc"]) <= frozen < start < end:
        raise AdmissionError("holdout must follow frozen selection")
    cohort = reg["cohort"]
    if type(cohort) is not list or not 1 <= len(cohort) <= MAX_ROWS:
        raise AdmissionError("invalid cohort size")
    expected = set()
    for announced in cohort:
        _closed(announced, KEYS)
        key = _key(announced)
        if key in expected or not start <= key[-1] < end:
            raise AdmissionError("duplicate pair or cutoff outside holdout")
        expected.add(key)
    if len({(key[0], key[1]) for key in expected}) != len(expected):
        raise AdmissionError("only one cutoff per match/market")
    for role, schema in (("candidate", CANDIDATE_KEYS), ("baseline", QUOTE_KEYS)):
        rows = payload[role]
        if type(rows) is not list or len(rows) != len(expected):
            raise AdmissionError("incomplete or extended comparator")
        seen = set()
        for row in rows:
            _closed(row, schema)
            key = _key(row)
            if key not in expected or key in seen:
                raise AdmissionError("unmatched or duplicate comparator row")
            seen.add(key)
            if row["settlement_sha256"] != reg["settlement_sha256"]:
                raise AdmissionError("settlement mismatch")
            if _utc(row["available_utc"]) > key[-1]:
                raise AdmissionError("evidence after shared cutoff")
            if role == "candidate":
                if (_utc(row["fit_data_max_utc"]) > frozen
                        or _utc(row["available_utc"]) < _utc(row["fit_data_max_utc"])):
                    raise AdmissionError("invalid frozen training cutoff")
                if row["artifact_sha256"] != reg["candidate_artifact_sha256"]:
                    raise AdmissionError("candidate mismatch")
            elif (row["source_sha256"] != reg["baseline_method_sha256"]
                  or row["baseline_kind"] != reg["baseline_kind"]):
                raise AdmissionError("baseline source or methodology mismatch")
    return {"scope": "SYNTHETIC_ADMISSION_ONLY", "registration_sha256": expected_registration_sha256,
            "matched_pairs": len(expected), "baseline_kind": reg["baseline_kind"],
            "oos_certified": False, "promotion_authorized": False}


def demo():
    pair = {"match_ref": "SYNTHETIC-001", "market": "1x2_ft", "league": "SYNTHETIC-LEAGUE",
            "kickoff_utc": "2025-01-03T15:00:00Z", "cutoff_utc": "2025-01-03T14:59:00Z"}
    reg = {"scope": "SYNTHETIC_ONLY", "frozen_utc": "2025-01-01T22:00:00Z",
           "selection_complete_utc": "2025-01-01T21:59:00Z", "holdout_start_utc": "2025-01-02T00:00:00Z",
           "holdout_end_utc": "2025-01-05T00:00:00Z", "settlement_sha256": "a" * 64,
           "baseline_method_sha256": "b" * 64, "candidate_artifact_sha256": "c" * 64,
           "baseline_kind": "SCIENTIFIC_FIXTURE", "cohort": [pair]}
    common = pair | {"available_utc": pair["cutoff_utc"], "settlement_sha256": reg["settlement_sha256"]}
    return {"registration": reg, "candidate": [common | {
        "fit_data_max_utc": reg["selection_complete_utc"], "artifact_sha256": reg["candidate_artifact_sha256"]
    }], "baseline": [common | {"source_sha256": reg["baseline_method_sha256"],
                              "baseline_kind": reg["baseline_kind"]}]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--stdin-registration-sha256")
    args = parser.parse_args(argv)
    try:
        if args.demo:
            payload = demo()
            pin = registration_digest(payload["registration"])
        else:
            body = sys.stdin.buffer.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise AdmissionError("input byte limit")
            payload = json.loads(body.decode("utf-8"), object_pairs_hook=_pairs)
            pin = args.stdin_registration_sha256
        print(json.dumps(admit(payload, expected_registration_sha256=pin), sort_keys=True))
    except (ValueError, RecursionError):
        print("Invalid offline holdout evidence.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
