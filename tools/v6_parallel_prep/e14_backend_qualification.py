"""Offline E14 report comparator. No backend calls or provisioning operations."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import re
import sys

BACKENDS = ("local-cpu", "colab", "vast", "runpod")
REMOTE = {"vast", "runpod"}
WORKLOAD = frozenset(("dataset_sha256", "split_sha256", "config_sha256", "code_sha256"))
ARTIFACTS = frozenset(("model_sha256", "predictions_sha256", "checkpoint_sha256",
                       "restored_checkpoint_sha256"))
FIELDS = WORKLOAD | ARTIFACTS | {
    "backend", "runtime_sha256", "fixture", "provisioning", "lifecycle"
}
SHA = re.compile(r"[a-f0-9]{64}")
COMPLETE = ("STARTED", "FIT_COMPLETED", "CHECKPOINT_WRITTEN", "RESTORED", "STOPPED")
PATHS = {
    COMPLETE: "COMPLETE_FIXTURE",
    ("STARTED", "TIMED_OUT"): "CLEANUP_REQUIRED_FIXTURE",
    ("STARTED", "TIMED_OUT", "STOPPED"): "TIMED_OUT_STOPPED_FIXTURE",
    ("NOT_RUN",): "NOT_RUN",
    ("DENIED_ZERO_BUDGET",): "BLOCKED_ZERO_BUDGET",
}
MAX_BYTES = 16_384


class QualificationError(ValueError):
    """Report input is invalid, incomparable or outside the zero-spend scope."""


def _check_digest(value):
    return type(value) is str and SHA.fullmatch(value) and value != "0" * 64


def _read_record(record):
    if type(record) is not dict or set(record) != FIELDS:
        raise QualificationError("wrong record fields")
    if record["fixture"] is not True or record["provisioning"] != "DISABLED":
        raise QualificationError("synthetic zero-spend records only")
    backend = record["backend"]
    if type(backend) is not str or backend not in BACKENDS:
        raise QualificationError("unknown backend")
    lifecycle = record["lifecycle"]
    if type(lifecycle) is not list or not 1 <= len(lifecycle) <= 5 or any(
        type(step) is not str for step in lifecycle
    ):
        raise QualificationError("invalid lifecycle")
    state = PATHS.get(tuple(lifecycle))
    if state is None:
        raise QualificationError("missing or out-of-order lifecycle steps")
    if backend in REMOTE and state not in ("BLOCKED_ZERO_BUDGET", "NOT_RUN"):
        raise QualificationError("managed backends cannot be executed in this scope")
    if backend not in REMOTE and state == "BLOCKED_ZERO_BUDGET":
        raise QualificationError("local/Colab fixtures do not use managed budget denial")
    for field in WORKLOAD:
        if not _check_digest(record[field]):
            raise QualificationError("invalid workload pin")
    if state in ("NOT_RUN", "BLOCKED_ZERO_BUDGET"):
        if record["runtime_sha256"] is not None:
            raise QualificationError("unexecuted fixtures cannot report a runtime")
    elif not _check_digest(record["runtime_sha256"]):
        raise QualificationError("invalid runtime pin")
    if state == "COMPLETE_FIXTURE":
        if not all(_check_digest(record[field]) for field in ARTIFACTS):
            raise QualificationError("complete fixture needs artifact pins")
    elif any(record[field] is not None for field in ARTIFACTS):
        raise QualificationError("incomplete fixture must not claim artifacts")
    return state


def qualification_report(records):
    """Compare exact synthetic workload, model, predictions and restore receipts."""
    if type(records) is not list or not 1 <= len(records) <= len(BACKENDS):
        raise QualificationError("record count")
    indexed = {}
    for record in records:
        state = _read_record(record)
        name = record["backend"]
        if name in indexed:
            raise QualificationError("duplicate backend")
        indexed[name] = (state, record)
    reference = indexed.get("local-cpu")
    reference_record = reference[1] if reference and reference[0] == "COMPLETE_FIXTURE" else None
    if reference_record and not _restored(reference_record):
        reference_record = None
    results = {}
    for backend in BACKENDS:
        if backend not in indexed:
            results[backend] = {"lifecycle": "NOT_REPORTED", "equivalence": "NOT_EVALUATED"}
            continue
        state, record = indexed[backend]
        equivalence = "NOT_EVALUATED"
        if state == "COMPLETE_FIXTURE":
            if not _restored(record):
                equivalence = "RESTORE_DIGEST_MISMATCH"
            elif backend == "local-cpu":
                equivalence = "REFERENCE_FIXTURE"
            elif reference_record is None:
                equivalence = "REFERENCE_UNAVAILABLE"
            elif any(record[key] != reference_record[key] for key in WORKLOAD):
                equivalence = "WORKLOAD_MISMATCH"
            elif any(record[key] != reference_record[key] for key in
                     ("model_sha256", "predictions_sha256")):
                equivalence = "OUTPUT_DIGEST_MISMATCH"
            else:
                equivalence = "EXACT_FIXTURE_MATCH"
        results[backend] = {"lifecycle": state, "equivalence": equivalence}
    return {"scope": "SYNTHETIC_OFFLINE_ONLY", "provider_verified": False,
            "provisioning": "DISABLED", "backends": results}


def _restored(record):
    return record["checkpoint_sha256"] == record["restored_checkpoint_sha256"]


def _demo():
    from functools import partial
    digest = lambda label: sha256(("SYNTHETIC:" + label).encode()).hexdigest()
    pins = {field: digest(field) for field in WORKLOAD}
    artifacts = {field: digest(field) for field in ARTIFACTS}
    artifacts["restored_checkpoint_sha256"] = artifacts["checkpoint_sha256"]
    complete = partial(dict, fixture=True, provisioning="DISABLED",
                       lifecycle=list(COMPLETE), **pins, **artifacts)
    return [
        complete(backend=name, runtime_sha256=digest(name))
        for name in ("local-cpu", "colab")
    ] + [
        dict(fixture=True, provisioning="DISABLED", backend=name, runtime_sha256=None,
             lifecycle=["DENIED_ZERO_BUDGET"], **pins, **dict.fromkeys(ARTIFACTS))
        for name in ("vast", "runpod")
    ]


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise QualificationError("duplicate JSON field")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true", help="compare built-in synthetic receipts")
    source.add_argument("--stdin", action="store_true", help="read a bounded synthetic JSON list")
    options = parser.parse_args(argv)
    try:
        if options.demo:
            records = _demo()
        else:
            body = sys.stdin.buffer.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise QualificationError("input byte limit")
            records = json.loads(body.decode("utf-8"), object_pairs_hook=_pairs)
        print(json.dumps(qualification_report(records), sort_keys=True))
    except (ValueError, RecursionError):
        print("Invalid offline qualification evidence.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
