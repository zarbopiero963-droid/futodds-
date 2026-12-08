"""E16 synthetic two-phase benchmark: pin predictions before one label release."""
from datetime import datetime, timedelta
from fractions import Fraction
import hmac
import json
import math
import re
from threading import Lock

from e16_holdout_admission import AdmissionError, KEYS, MAX_ROWS, _closed, _pairs, _digest, _key, _utc, admit, registration_digest

FIT_FIELDS = {"source_sha256", "artifact_sha256", "fit_data_max_utc", "fit_complete_utc"}
CUSTODY_FIELDS = {"scope", "status", "source_sha256", "labels_sha256", "registered_utc", "release_not_before_utc"}
RECEIPT_FIELDS = {"comparison", "fit", "probabilities", "custody", "predictions_sealed_utc"}
RELEASE_FIELDS = {"labels", "released_utc", "source_sha256"}
LABEL_FIELDS = KEYS | {"outcome", "label_available_utc"}
ROLES = ("candidate", "baseline")
OUTCOMES = {"1x2_ft": ("HOME", "DRAW", "AWAY"), "btts_ft": ("YES", "NO")}
RATIONAL = re.compile(r"[1-9][0-9]{0,8}/[1-9][0-9]{0,8}")
MAX_FREEZE_BYTES = 192_000
MAX_RELEASE_BYTES = 60_000


def _bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def _decode(raw, ceiling):
    if type(raw) is not bytes or not 1 <= len(raw) <= ceiling:
        raise AdmissionError("bounded canonical JSON bytes required")
    try:
        value = json.loads(raw, object_pairs_hook=_pairs)
        if _bytes(value) != raw:
            raise AdmissionError("noncanonical JSON bytes")
        return value
    except (ValueError, RecursionError, UnicodeError) as exc:
        raise AdmissionError("invalid bounded evidence JSON") from exc


def _pin(value, expected, message):
    if not _digest(expected) or not hmac.compare_digest(registration_digest(value), expected):
        raise AdmissionError(message)


def _protected(clock):
    # Conservative embargo: do not infer which archived year was previously
    # opened. Until separate custody evidence exists, protect these calendar
    # days in every year in this bounded preparation.
    return clock.month == 11 and 1 <= clock.day <= 24


def _probs(row, market):
    values = row["probabilities"]
    if (type(values) is not list or len(values) != len(OUTCOMES[market])
            or any(type(v) is not str or not RATIONAL.fullmatch(v) for v in values)):
        raise AdmissionError("explicit bounded rational probabilities required")
    probabilities = tuple(map(Fraction, values))
    if any(v >= 1 for v in probabilities) or sum(probabilities) != 1:
        raise AdmissionError("probabilities must be strictly positive and sum exactly to one")
    return probabilities


def forecast_commitment(row, *, role, declaration, fit):
    """Hash exact row probabilities, forecast clock and bound artifact/source metadata."""
    return registration_digest({"row": row, "role": role, "declaration": declaration, "fit": fit})


def forecast_identity(row):
    """Identity key for independently supplied per-role forecast commitments."""
    return registration_digest({name: row[name] for name in KEYS})


def freeze(receipt_bytes, *, expected_freeze_sha256, expected_registration_sha256,
           expected_custody_sha256, expected_forecast_commitments):
    """Prepare a one-attempt scorer. No labels are accepted during freeze."""
    receipt = _decode(receipt_bytes, MAX_FREEZE_BYTES)
    _closed(receipt, RECEIPT_FIELDS)
    _pin(receipt, expected_freeze_sha256, "freeze pin mismatch")
    comparison, fits, probabilities, custody = (receipt[k] for k in
                                                ("comparison", "fit", "probabilities", "custody"))
    _closed(custody, CUSTODY_FIELDS)
    _pin(custody, expected_custody_sha256, "custody pin mismatch")
    if custody["scope"] != "SYNTHETIC_OFFLINE_ONLY" or custody["status"] != "SEALED_NEVER_OPENED":
        raise AdmissionError("holdout is opened, unavailable, or outside synthetic custody")
    if not _digest(custody["source_sha256"]) or not _digest(custody["labels_sha256"]):
        raise AdmissionError("invalid label lineage pins")
    checked = admit(comparison, expected_registration_sha256=expected_registration_sha256)
    reg = comparison["registration"]
    if reg["baseline_kind"] != "SCIENTIFIC_FIXTURE":
        raise AdmissionError("only scientific offline baseline supported")
    frozen = _utc(reg["frozen_utc"])
    selection = _utc(reg["selection_complete_utc"])
    registration, release_boundary = (_utc(custody[k]) for k in ("registered_utc", "release_not_before_utc"))
    start, end = _utc(reg["holdout_start_utc"]), _utc(reg["holdout_end_utc"])
    predictions_sealed = _utc(receipt["predictions_sealed_utc"])
    if not registration <= frozen < start < end <= release_boundary or not frozen <= predictions_sealed < release_boundary:
        raise AdmissionError("invalid registration, frozen window, or release order")
    # Reject overlap, even if a disguised subcohort skips every embargoed day.
    if end - start > timedelta(days=366):
        raise AdmissionError("holdout window exceeds 366 UTC days")
    for year in range(start.year, end.year + 1):
        embargo_start = datetime(year, 11, 1, tzinfo=start.tzinfo)
        embargo_end = datetime(year, 11, 25, tzinfo=start.tzinfo)
        if start < embargo_end and embargo_start < end:
            raise AdmissionError("previously used Nov 01–24 holdout embargo")

    _closed(fits, set(ROLES))
    _closed(probabilities, set(ROLES))
    _closed(expected_forecast_commitments, set(ROLES))
    expected = {_key(row) for row in reg["cohort"]}
    strata = {(k[1], k[2]) for k in expected}
    if len(strata) != 1 or any(_protected(key[-2]) or _protected(key[-1]) for key in expected):
        raise AdmissionError("exact single market/league cohort, outside reused dates, required")
    for role in ROLES:
        fit = fits[role]
        _closed(fit, FIT_FIELDS)
        if (not _digest(fit["source_sha256"]) or not _digest(fit["artifact_sha256"])
                or fit["source_sha256"] == custody["source_sha256"]):
            raise AdmissionError("model source must differ from sealed label source")
        data_time, complete = (_utc(fit[k]) for k in ("fit_data_max_utc", "fit_complete_utc"))
        if not data_time <= complete <= selection <= frozen:
            raise AdmissionError("fit uses data unavailable before frozen selection")
        identity = reg["candidate_artifact_sha256"] if role == "candidate" else reg["baseline_method_sha256"]
        if fit["artifact_sha256"] != identity:
            raise AdmissionError("fitted artifact does not match registered role")
        declarations = {_key(row): row for row in comparison[role]}
        rows = probabilities[role]
        if type(rows) is not list or len(rows) != len(expected):
            raise AdmissionError("incomplete prediction coverage")
        trusted_commitments = expected_forecast_commitments[role]
        expected_ids = {forecast_identity(row) for row in comparison[role]}
        _closed(trusted_commitments, expected_ids)
        if not all(_digest(pin) for pin in trusted_commitments.values()):
            raise AdmissionError("invalid expected forecast pins")
        seen = set()
        for row in rows:
            _closed(row, KEYS | {"probabilities", "committed_utc"})
            key = _key(row)
            if key not in expected or key in seen:
                raise AdmissionError("unpaired prediction")
            seen.add(key)
            _probs(row, key[1])
            decl = declarations[key]
            committed = _utc(row["committed_utc"])
            if not complete <= _utc(decl["available_utc"]) <= committed <= key[-1]:
                raise AdmissionError("row commitment after shared cutoff or before forecast availability")
            if committed > predictions_sealed:
                raise AdmissionError("row commitment after aggregate packet seal")
            known = trusted_commitments[forecast_identity(row)]
            committed_sha = forecast_commitment(row, role=role, declaration=decl, fit=fit)
            if not hmac.compare_digest(known, committed_sha):
                raise AdmissionError("independent forecast commitment mismatch")
            if role == "candidate" and _utc(decl["fit_data_max_utc"]) != data_time:
                raise AdmissionError("candidate row disagrees with frozen fit availability")
    manifest_sha = registration_digest(expected_forecast_commitments)
    return _sealed(receipt_bytes, checked, expected_freeze_sha256, manifest_sha)


def _sealed(frozen_bytes, checked, freeze_sha, manifest_sha):
    used = False
    lock = Lock()

    def score_once(release_bytes):
        nonlocal used
        with lock:
            if used:
                raise AdmissionError("sealed release scorer already used")
            # Consume before validation. A malformed release does not permit a
            # second label opening via this scorer instance.
            used = True
        release = _decode(release_bytes, MAX_RELEASE_BYTES)
        _closed(release, RELEASE_FIELDS)
        frozen = json.loads(frozen_bytes)
        custody = frozen["custody"]
        released = _utc(release["released_utc"])
        if released < _utc(custody["release_not_before_utc"]):
            raise AdmissionError("premature label release")
        if release["source_sha256"] != custody["source_sha256"]:
            raise AdmissionError("released label source mismatch")
        labels = release["labels"]
        _pin(labels, custody["labels_sha256"], "sealed label digest mismatch")
        if type(labels) is not list or not 1 <= len(labels) <= MAX_ROWS:
            raise AdmissionError("invalid label cohort")
        by_role = {role: {_key(row): row for row in frozen["probabilities"][role]} for role in ROLES}
        expected = set(by_role["candidate"])
        scored, observed = {}, set()
        for label in labels:
            _closed(label, LABEL_FIELDS)
            key = _key(label)
            available = _utc(label["label_available_utc"])
            if key in scored or key not in expected or not key[-2] < available <= released:
                raise AdmissionError("mismatched or unavailable observed outcome")
            options = OUTCOMES[key[1]]
            if label["outcome"] not in options:
                raise AdmissionError("invalid observed outcome")
            idx = options.index(label["outcome"])
            observed.add(label["outcome"])
            paired = {}
            for role in ROLES:
                p = _probs(by_role[role][key], key[1])
                paired[role] = (sum((x-(i == idx))**2 for i, x in enumerate(p)),
                                math.log(p[idx].denominator)-math.log(p[idx].numerator))
            scored[key] = paired
        if scored.keys() != expected or len(observed) < 2:
            raise AdmissionError("complete paired support with at least two observed outcomes required")
        losses = {}
        for role in ROLES:
            losses[role] = {
                "brier": float(sum(s[role][0] for s in scored.values()) / len(scored)),
                "log_loss": math.fsum(s[role][1] for s in scored.values()) / len(scored),
            }
        return {"scope": "SYNTHETIC_PAIRED_NO_PROMOTION", "matched_pairs": checked["matched_pairs"],
                "freeze_sha256": freeze_sha, "forecast_commitment_manifest_sha256": manifest_sha,
                "label_sha256": custody["labels_sha256"],
                "metrics": losses, "model_fit_proof": "SYNTHETIC_TIMESTAMPS_ONLY",
                "release_proof": "ONE_ATTEMPT_PER_SCORER_INSTANCE",
                "oos_certified": False, "promotion_authorized": False}
    return score_once
