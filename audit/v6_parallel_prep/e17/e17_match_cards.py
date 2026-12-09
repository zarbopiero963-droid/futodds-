"""Local synthetic-only PRE-MATCH receipts. Hashes bind identity, not source truth."""
from contextlib import closing, contextmanager
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3
import sys

from e17_contract import _digest, _instant, validate_prematch_record

_NAMESPACE = re.compile(r"SYNTHETIC_[A-Z0-9_]{1,48}")
_SHA = re.compile(r"[a-f0-9]{64}")
_FORECAST = {"namespace", "code_sha256", "input_receipt_sha256", "record"}
_OUTCOME = {"namespace", "match_id", "market", "kickoff_utc", "observed_utc",
            "source_receipt_sha256", "status", "home_goals", "away_goals"}
_SCHEMA = """
CREATE TABLE IF NOT EXISTS forecasts (
    card_key TEXT PRIMARY KEY, sha TEXT NOT NULL, payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS outcomes (
    card_key TEXT PRIMARY KEY REFERENCES forecasts(card_key),
    sha TEXT NOT NULL, payload TEXT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS forecast_no_update BEFORE UPDATE ON forecasts
BEGIN SELECT RAISE(ABORT, 'immutable forecast'); END;
CREATE TRIGGER IF NOT EXISTS forecast_no_delete BEFORE DELETE ON forecasts
BEGIN SELECT RAISE(ABORT, 'immutable forecast'); END;
CREATE TRIGGER IF NOT EXISTS outcome_no_update BEFORE UPDATE ON outcomes
BEGIN SELECT RAISE(ABORT, 'immutable outcome'); END;
CREATE TRIGGER IF NOT EXISTS outcome_no_delete BEFORE DELETE ON outcomes
BEGIN SELECT RAISE(ABORT, 'immutable outcome'); END;
"""


class CardError(ValueError):
    """Card pin, identity, scope, or chronology is invalid."""


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _sha(value):
    return hashlib.sha256(_canonical(value).encode()).hexdigest()


def _utc(value, name):
    return _instant(value, name).isoformat(timespec="microseconds").replace("+00:00", "Z")


def _namespace(value):
    if type(value) is not str or not _NAMESPACE.fullmatch(value):
        raise CardError("synthetic source namespace required")


def _forecast(envelope):
    if type(envelope) is not dict or set(envelope) != _FORECAST:
        raise CardError("closed forecast envelope required")
    _namespace(envelope["namespace"])
    for k in ("code_sha256", "input_receipt_sha256"):
        _digest(envelope[k], k, missing=False)
    r = envelope["record"]
    validate_prematch_record(r)
    r = r.copy()
    for k in ("kickoff_utc", "cutoff_utc", "as_of_utc", "latest_feature_available_utc"):
        if r[k] is not None:
            r[k] = _utc(r[k], k)
    return envelope | {"record": r}


def _key(envelope):
    r = envelope["record"]
    return _sha({"schema": "e17.synthetic.match-card.v1",
                 **{k: envelope[k] for k in _FORECAST - {"record"}},
                 **{k: r[k] for k in ("match_id", "market", "mode", "kickoff_utc",
                                       "cutoff_utc", "as_of_utc", "dataset_sha256",
                                       "model_sha256", "engine_version")}})


@contextmanager
def _connect(path, *, create=False):
    uri = Path(path).absolute().as_uri() + ("?mode=rwc" if create else "?mode=rw")
    with closing(sqlite3.connect(uri, uri=True, timeout=5)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA synchronous=FULL")
        if db.execute("PRAGMA journal_mode").fetchone()[0] not in (
                "delete", "truncate", "persist", "wal"):
            raise CardError("durable local journal required")
        if create:
            db.executescript(_SCHEMA)
        with db:
            yield db


def _stored(db, table, key):
    # table is a fixed internal identifier; card keys are never interpolated.
    if table == "forecasts":
        row = db.execute("SELECT sha,payload FROM forecasts WHERE card_key=?", (key,)).fetchone()
    else:
        row = db.execute("SELECT sha,payload FROM outcomes WHERE card_key=?", (key,)).fetchone()
    if row is None:
        return None
    pin, data = row
    if hashlib.sha256(data.encode()).hexdigest() != pin:
        raise CardError("stored receipt digest mismatch")
    return pin, json.loads(data)


def seal(path, envelope):
    """Seal a forecast without accepting labels, outcomes, or derived performance."""
    data = _forecast(envelope)
    key, pin = _key(data), _sha(data)
    with _connect(path, create=True) as db:
        db.execute("BEGIN IMMEDIATE")
        old = _stored(db, "forecasts", key)
        if old is not None and old[0] != pin:
            raise CardError("forecast for this exact recipe already sealed differently")
        if old is None:
            db.execute("INSERT INTO forecasts VALUES (?, ?, ?)", (key, pin, _canonical(data)))
    return {"card_key": key, "forecast_sha256": pin,
            "state": "REUSED" if old else "SEALED_SYNTHETIC_REPLAY"}


def _forecast_for_key(db, key):
    if type(key) is not str or not _SHA.fullmatch(key):
        raise CardError("invalid card key")
    stored = _stored(db, "forecasts", key)
    if stored is None:
        raise CardError("forecast must be sealed before outcome")
    pin, forecast = stored
    if _key(_forecast(forecast)) != key:
        raise CardError("stored card identity mismatch")
    return pin, forecast


def _outcome(value, forecast):
    if type(value) is not dict or set(value) != _OUTCOME:
        raise CardError("closed outcome envelope required")
    r = forecast["record"]
    kickoff = _utc(value["kickoff_utc"], "kickoff_utc")
    received = _utc(value["observed_utc"], "observed_utc")
    if (kickoff != r["kickoff_utc"] or received <= kickoff
            or value["namespace"] != forecast["namespace"]
            or value["match_id"] != r["match_id"] or value["market"] != r["market"]):
        raise CardError("outcome identity or chronology mismatch")
    pin = value["source_receipt_sha256"]
    _digest(pin, "source_receipt_sha256", missing=False)
    if pin == forecast["input_receipt_sha256"]:
        raise CardError("outcome requires a separate source receipt")
    status = value["status"]
    goals = (value["home_goals"], value["away_goals"])
    if status == "VOID":
        if goals != (None, None):
            raise CardError("void outcome must not carry a score")
    elif status != "FINAL_REGULATION_FIXTURE" or any(
            type(g) is not int or not 0 <= g <= 100 for g in goals):
        raise CardError("expected bounded regulation result or void")
    return value | {"kickoff_utc": kickoff, "observed_utc": received}


def append_outcome(path, key, *, expected_forecast_sha256, outcome):
    """Bind one separately supplied observation to the already sealed forecast."""
    _digest(expected_forecast_sha256, "forecast_sha256", missing=False)
    with _connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        pin, forecast = _forecast_for_key(db, key)
        if pin != expected_forecast_sha256:
            raise CardError("expected forecast digest mismatch")
        value = _outcome(outcome, forecast)
        data = {"forecast_sha256": pin, "outcome": value}
        outcome_pin = _sha(data)
        old = _stored(db, "outcomes", key)
        if old is not None and old[0] != outcome_pin:
            raise CardError("outcome already bound differently")
        if old is None:
            db.execute("INSERT INTO outcomes VALUES (?, ?, ?)",
                       (key, outcome_pin, _canonical(data)))
    return {"outcome_sha256": outcome_pin, "state": "REUSED" if old else "APPENDED_SYNTHETIC"}


def _metrics(r, outcome):
    if outcome is None:
        return {"status": "NOT_EVALUABLE", "reason": "AWAITING_OUTCOME"}
    if outcome["status"] == "VOID":
        return {"status": "VOID", "reason": "VOID_OUTCOME"}
    if r["status"] != "TECHNICAL":
        return {"status": "NOT_EVALUABLE", "reason": "MISSING_FORECAST"}
    h, a = outcome["home_goals"], outcome["away_goals"]
    actual = ("home" if h > a else "away" if h < a else "draw") if r["market"] == "1X2_FT" else (
        "yes" if h and a else "no")
    p = r["probabilities"]
    picks = sorted(k for k, v in p.items() if v == max(p.values()))
    q = p[actual]
    return {"status": "SCORED_SYNTHETIC_REPLAY", "actual": actual,
            "correct_top_pick": (picks[0] == actual) if len(picks) == 1 else None,
            "brier": math.fsum((v - (k == actual)) ** 2 for k, v in p.items()),
            "log_loss": -math.log(q) if q else None,
            "log_loss_status": "FINITE" if q else "INFINITE_ZERO_MASS"}


def read_card(path, key):
    with _connect(path) as db:
        db.execute("BEGIN")
        pin, forecast = _forecast_for_key(db, key)
        stored = _stored(db, "outcomes", key)
        outcome = None
        if stored:
            payload = stored[1]
            if payload["forecast_sha256"] != pin:
                raise CardError("stored outcome forecast pin mismatch")
            outcome = _outcome(payload["outcome"], forecast)
    return {"card_key": key, "phase": "PRE_MATCH", "scope": "SYNTHETIC_REPLAY_ONLY",
            "forecast_sha256": pin, "forecast": forecast, "outcome": outcome,
            "outcome_sha256": stored[0] if stored else None,
            "metrics": _metrics(forecast["record"], outcome),
            "provider_pit_verified": False, "predictive_validated": False}


def _unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise CardError("duplicate JSON field")
        out[key] = value
    return out


def _stdin():
    raw = sys.stdin.buffer.read(65537)
    if len(raw) > 65536:
        raise CardError("bounded JSON input required")
    return json.loads(raw, object_pairs_hook=_unique_pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True)
    ops = parser.add_subparsers(dest="op", required=True)
    ops.add_parser("seal")
    ap = ops.add_parser("append")
    ap.add_argument("key")
    ap.add_argument("forecast_sha")
    rd = ops.add_parser("read")
    rd.add_argument("key")
    a = parser.parse_args()
    try:
        if a.op == "seal":
            result = seal(a.db, _stdin())
        elif a.op == "append":
            result = append_outcome(a.db, a.key, expected_forecast_sha256=a.forecast_sha,
                                    outcome=_stdin())
        else:
            result = read_card(a.db, a.key)
    except (ValueError, KeyError, TypeError, RecursionError, sqlite3.Error):
        parser.exit(2, "card unavailable or unqualified\n")
    print(_canonical(result))


if __name__ == "__main__":
    main()
