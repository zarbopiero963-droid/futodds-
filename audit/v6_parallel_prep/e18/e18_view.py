"""Offline draft E18 dashboard view model; accepts synthetic E17 records only."""
from __future__ import annotations

from e17_contract import RecordContractError, _instant, validate_prematch_record

SCHEMA = "futodds.e18.replay-card.draft2"
MARKET_LABELS = {
    "1X2_FT": ("1X2", ("home", "draw", "away")),
    "BTTS": ("BTTS", ("yes", "no")),
}
CONTRACT_FIELDS = frozenset(("source", "observed_at_utc", "record"))


class DashboardContractError(ValueError):
    """Malformed view input. Messages intentionally omit input values."""


def _utc_text(value):
    return value.isoformat().replace("+00:00", "Z")


def build_replay_card(payload: object) -> dict:
    """Whitelist output fields, reject extras and never label a replay as live."""
    if type(payload) is not dict or set(payload) != CONTRACT_FIELDS:
        raise DashboardContractError("unexpected envelope fields")
    if type(payload["source"]) is not str or payload["source"] != "SYNTHETIC_FIXTURE":
        raise DashboardContractError("only synthetic fixtures are permitted")
    record = payload["record"]
    try:
        validate_prematch_record(record)
        observed = _instant(payload["observed_at_utc"], "observed_at_utc")
        as_of = _instant(record["as_of_utc"], "as_of_utc")
        kickoff = _instant(record["kickoff_utc"], "kickoff_utc")
        cutoff = _instant(record["cutoff_utc"], "cutoff_utc")
        feature_value = record["latest_feature_available_utc"]
        latest_feature = None if feature_value is None else _instant(
            feature_value, "latest_feature_available_utc"
        )
    except RecordContractError:
        raise DashboardContractError("invalid PRE-MATCH record or observation time") from None
    if not record["match_id"].startswith("SYNTHETIC-"):
        raise DashboardContractError("fixture identifier required")
    if observed < as_of:
        raise DashboardContractError("observation precedes record")
    label, outcome_order = MARKET_LABELS[record["market"]]
    missing = record["status"] == "MISSING"
    return {
        "schema": SCHEMA,
        "display_mode": "PRE_MATCH_REPLAY",
        "source": "SYNTHETIC_FIXTURE",
        "observed_at_utc": _utc_text(observed),
        "forecast_as_of_utc": _utc_text(as_of),
        "kickoff_utc": _utc_text(kickoff),
        "forecast_cutoff_utc": _utc_text(cutoff),
        "latest_feature_available_utc": None if latest_feature is None else _utc_text(latest_feature),
        "market": label,
        "availability": "MISSING" if missing else "TECHNICAL",
        "training": "NOT_TRAINED",
        "validation": "NOT_VALIDATED",
        "dataset_sha256": record["dataset_sha256"],
        "model_sha256": record["model_sha256"],
        "missing_reason": record["reason"] if missing else None,
        "outcomes": None if missing else [
            {"key": key, "probability": record["probabilities"][key]}
            for key in outcome_order
        ],
    }
