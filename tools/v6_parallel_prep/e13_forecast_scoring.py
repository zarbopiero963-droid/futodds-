"""Separate, offline E13 scoring of a caller-pinned regulation Over 2.5 artifact.

Structural clocks and byte pins alone prove neither source authenticity nor
independent custody or that the outcome was unknown to the caller.
"""
from fractions import Fraction
from hashlib import sha256
from hmac import compare_digest
import json
import math
import re

from e13_forecast_receipt import reopen
from e13_history_model import _identity, frozen_fingerprints
from e13_sealed_forecast import ForecastTarget
from e13_training_receipt import digest, evidence_utc

MAX_OUTCOME_BYTES = 2 * 1024 * 1024
SCHEMA = "e13-regulation-outcomes-v1"
LABELS_SCHEMA = "e13-regulation-labels-v1"
MARKET = "REGULATION_OVER_2_5"
RECORD_KEYS = {"match", "cutoff", "kickoff", "observed_at", "status", "home_goals", "away_goals"}


def _pin(pin):
    if type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}", pin) is None:
        raise ValueError("externally supplied SHA-256 required")
    return pin


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate outcome field")
        result[key] = value
    return result


def _clock(value):
    if type(value) is not str or not 1 <= len(value) <= 40:
        raise ValueError("invalid outcome clock")
    return evidence_utc(value)


def score(directory, *, expected_receipt_sha256, expected_donor_sha256,
          expected_target_sha256, expected_model_sha256, expected_outcomes_sha256,
          expected_labels_sha256,
          targets, read_outcomes):
    """Call read_outcomes(limit) only after verifying and admitting the receipt.

    The caller must pass a lazy, bounded reader and all trusted pins separately.
    The model digest must come from the approved fitted model, independently of
    the forecast receipt. This binds model identity, not training authenticity.
    Target identities and kickoff must match the pinned score-free target list.
    Custodians can pin a canonical labels object before the forecast exists:
    {schema: LABELS_SCHEMA, market: MARKET, target_sha256, rows}. Sort the
    validated rows by match, preserving their field values exactly, and use
    e13_training_receipt.digest. The later wrapper separately binds the
    forecast receipt; neither hash alone proves independent custody.
    Full cohort scoring is refused when any targets were excluded; the receipt
    does not carry excluded identities and cannot justify partial-cohort scores.
    """
    outcome_pin = _pin(expected_outcomes_sha256)
    labels_pin = _pin(expected_labels_sha256)
    model_pin = _pin(expected_model_sha256)
    if not callable(read_outcomes):
        raise ValueError("lazy outcome reader required")
    receipt = reopen(directory, expected_receipt_sha256=expected_receipt_sha256,
                     expected_donor_sha256=expected_donor_sha256,
                     expected_target_sha256=expected_target_sha256)
    if not compare_digest(receipt["model_sha256"], model_pin):
        raise ValueError("externally approved model digest mismatch")
    if not receipt["forecasts"] or receipt["excluded_insufficient_history"]:
        raise ValueError("complete nonempty forecast cohort required")
    forecasts = {key: (cutoff, Fraction(p)) for key, cutoff, p in receipt["forecasts"]}
    if type(targets) not in (tuple, list) or len(targets) != len(forecasts):
        raise ValueError("pinned target cohort required")
    parsed_targets, kickoffs = [], {}
    for target in targets:
        if (type(target) is not ForecastTarget or
            not all(map(_identity, (target.key, target.league, target.home, target.away))) or
            target.home == target.away or target.key not in forecasts or target.key in kickoffs):
            raise ValueError("unexpected or repeated target identity")
        cutoff, kickoff = map(_clock, (target.cutoff, target.kickoff))
        if not cutoff < kickoff or cutoff.isoformat() != forecasts[target.key][0]:
            raise ValueError("target cutoff or clocks differ")
        parsed_targets.append((cutoff, kickoff, target))
        kickoffs[target.key] = kickoff
    target_pin = frozen_fingerprints([], parsed_targets)["target_sha256"]
    if not compare_digest(target_pin, expected_target_sha256):
        raise ValueError("pinned target identities or kickoff differ")
    raw = read_outcomes(MAX_OUTCOME_BYTES + 1)
    if (type(raw) is not bytes or not 0 < len(raw) <= MAX_OUTCOME_BYTES
            or not compare_digest(sha256(raw).hexdigest(), outcome_pin)):
        raise ValueError("invalid or mismatched outcome bytes")
    try:
        artifact = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs)
    except (UnicodeError, RecursionError) as exc:
        raise ValueError("invalid outcome encoding or nesting") from exc
    if (type(artifact) is not dict or set(artifact) != {
        "schema", "market", "target_sha256", "forecast_receipt_sha256", "rows"
    } or artifact["schema"] != SCHEMA or artifact["market"] != MARKET
            or artifact["target_sha256"] != expected_target_sha256
            or artifact["forecast_receipt_sha256"] != expected_receipt_sha256):
        raise ValueError("invalid cohort, market or receipt link")
    rows = artifact["rows"]
    if type(rows) is not list or len(rows) != len(forecasts):
        raise ValueError("outcome cohort size differs")

    labels = {}
    for row in rows:
        if type(row) is not dict or set(row) != RECORD_KEYS:
            raise ValueError("invalid outcome record shape")
        key = row["match"]
        if type(key) is not str or key not in forecasts or key in labels:
            raise ValueError("unexpected or repeated outcome identity")
        cutoff, kickoff, observed = map(_clock, (row["cutoff"], row["kickoff"], row["observed_at"]))
        if (cutoff.isoformat() != forecasts[key][0] or kickoff != kickoffs[key]
                or not cutoff < kickoff < observed):
            raise ValueError("outcome cutoff or clocks differ")
        goals = row["home_goals"], row["away_goals"]
        if (row["status"] != "FINAL_REGULATION"
                or any(type(g) is not int or not 0 <= g <= 100 for g in goals)):
            raise ValueError("invalid regulation outcome")
        labels[key] = int(sum(goals) >= 3)

    payload = {"schema": LABELS_SCHEMA, "market": MARKET, "target_sha256": expected_target_sha256,
               "rows": sorted(rows, key=lambda row: row["match"])}
    if not compare_digest(digest(payload), labels_pin):
        raise ValueError("precommitted label payload digest mismatch")

    brier_terms, log_terms = [], []
    for key, (_, p) in forecasts.items():
        realized = p if labels[key] else 1 - p
        # The receipt rejects p=0/1 rather than clipping. Evaluate the
        # complement in Fraction to avoid losing small probabilities or losses.
        brier_terms.append(float((1 - realized) ** 2))
        log_terms.append(math.log1p(float((1 - realized) / realized)))
    count = len(labels)
    return {
        "scope": "CALLER_PINNED_OFFLINE_SCORING",
        "promotion": False,
        "market": MARKET,
        "count": count,
        "brier": math.fsum(brier_terms) / count,
        "log_loss": math.fsum(log_terms) / count,
        "model_sha256": model_pin,
        "receipt_sha256": expected_receipt_sha256,
        "outcomes_sha256": outcome_pin,
        "labels_sha256": labels_pin,
    }
