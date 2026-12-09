"""Private per-match synthetic arithmetic evidence links, not provider attestations."""
import argparse
from hashlib import sha256
import json
import re
import sqlite3
import sys

from e17_contract import _digest
from e17_match_cards import CardError, _canonical, _connect, _forecast_for_key, _sha, _unique_pairs, _utc

SCHEMA = "E17_SYNTHETIC_PER_MATCH_ARITHMETIC_V1"
_MAX = 512
_FORMULA_ID = re.compile(r"[A-Z]{0,4}[0-9]{1,3}")
_VERSION = re.compile(r"[0-9]{1,9}(?:\.[0-9]{1,9}){1,2}")
_FIELDS = {
    "schema", "namespace", "match_id", "market", "cutoff_utc", "model_sha256",
    "code_sha256", "input_receipt_sha256", "source_row_sha256", "formula_id",
    "formula_version", "formula_sha256", "run_sha256", "oracle_sha256",
    "forecast_sha256",
}
_SQL = (
    "CREATE TABLE IF NOT EXISTS match_evidence (card_key TEXT REFERENCES forecasts(card_key), "
    "recipe TEXT NOT NULL, sha TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(card_key,recipe))",
    "CREATE TRIGGER IF NOT EXISTS match_evidence_no_update BEFORE UPDATE ON match_evidence "
    "BEGIN SELECT RAISE(ABORT, 'immutable evidence pointer'); END",
    "CREATE TRIGGER IF NOT EXISTS match_evidence_no_delete BEFORE DELETE ON match_evidence "
    "BEGIN SELECT RAISE(ABORT, 'immutable evidence pointer'); END",
)


def _recipe(receipt):
    return _sha({k: receipt[k] for k in ("formula_id", "formula_version", "source_row_sha256")})


def _validate(receipt, pin, forecast):
    if (type(receipt) is not dict or set(receipt) != _FIELDS or receipt["schema"] != SCHEMA):
        raise CardError("exact synthetic per-match receipt required; aggregate evidence not admitted")
    record = forecast["record"]
    if record["status"] != "TECHNICAL":
        raise CardError("technical replay forecast required for an evidence link")
    for key in ("source_row_sha256", "formula_sha256", "run_sha256", "oracle_sha256"):
        _digest(receipt[key], key, missing=False)
    if len({receipt[k] for k in ("source_row_sha256", "formula_sha256", "run_sha256",
                                 "oracle_sha256")}) != 4:
        raise CardError("distinct source, formula, run and oracle digests required")
    if (not isinstance(receipt["formula_id"], str) or not _FORMULA_ID.fullmatch(receipt["formula_id"])
            or not isinstance(receipt["formula_version"], str)
            or not _VERSION.fullmatch(receipt["formula_version"])):
        raise CardError("invalid formula identity or version")
    bindings = {"namespace": forecast["namespace"], "match_id": record["match_id"],
                "market": record["market"], "model_sha256": record["model_sha256"],
                "code_sha256": forecast["code_sha256"], "forecast_sha256": pin,
                "input_receipt_sha256": forecast["input_receipt_sha256"]}
    if (any(receipt[k] != expected for k, expected in bindings.items())
            or _utc(receipt["cutoff_utc"], "cutoff_utc") != record["cutoff_utc"]):
        raise CardError("evidence does not bind this sealed card")
    return receipt | {"cutoff_utc": record["cutoff_utc"]}


def _decode(raw, digest):
    _digest(digest, "expected_evidence_sha256", missing=False)
    if type(raw) is not bytes or not 1 <= len(raw) <= 8192 or sha256(raw).hexdigest() != digest:
        raise CardError("independently supplied byte pin required for bounded receipt")
    return json.loads(raw, object_pairs_hook=_unique_pairs)


def append(path, key, *, expected_forecast_sha256, receipt_bytes, expected_evidence_sha256):
    """Append an exact caller-pinned synthetic pointer without reading forecast outcomes."""
    _digest(expected_forecast_sha256, "expected_forecast_sha256", missing=False)
    submitted = _decode(receipt_bytes, expected_evidence_sha256)
    with _connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        pin, forecast = _forecast_for_key(db, key)
        if pin != expected_forecast_sha256:
            raise CardError("expected forecast digest mismatch")
        receipt = _validate(submitted, pin, forecast)
        payload = {"receipt": receipt, "input_bytes_sha256": expected_evidence_sha256}
        recipe, h = _recipe(receipt), _sha(payload)
        for sql in _SQL:
            db.execute(sql)
        old = db.execute("SELECT sha,payload FROM match_evidence WHERE card_key=? AND recipe=?",
                         (key, recipe)).fetchone()
        if old is not None and old != (h, _canonical(payload)):
            raise CardError("existing formula recipe has a conflicting receipt")
        if old is None:
            rows = db.execute("SELECT count(*) FROM match_evidence WHERE card_key=?", (key,)).fetchone()
            if rows[0] >= _MAX:
                raise CardError("per-card evidence limit")
            db.execute("INSERT INTO match_evidence VALUES (?,?,?,?)",
                       (key, recipe, h, _canonical(payload)))
    return {"card_key": key, "evidence_sha256": h, "state": "REUSED" if old else "APPENDED_SYNTHETIC"}


def list_evidence(path, key):
    """Read pointers for one exact card only, with no labels or raw observations."""
    with _connect(path) as db:
        db.execute("BEGIN")
        pin, forecast = _forecast_for_key(db, key)
        table = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='match_evidence'").fetchone()
        rows = db.execute(
            "SELECT recipe,sha,payload FROM match_evidence WHERE card_key=? ORDER BY recipe LIMIT ?",
            (key, _MAX + 1)).fetchall() if table else []
        if len(rows) > _MAX:
            raise CardError("per-card evidence limit")
        out = []
        for recipe, h, text in rows:
            if sha256(text.encode()).hexdigest() != h:
                raise CardError("stored evidence digest mismatch")
            data = json.loads(text, object_pairs_hook=_unique_pairs)
            if set(data) != {"receipt", "input_bytes_sha256"}:
                raise CardError("stored receipt envelope mismatch")
            received = _validate(data["receipt"], pin, forecast)
            # Stored normalized shape and row binding must both survive readback.
            _digest(data["input_bytes_sha256"], "input_bytes_sha256", missing=False)
            if recipe != _recipe(received):
                raise CardError("stored evidence recipe mismatch")
            out.append({"evidence_sha256": h, **data})
    return {"card_key": key, "forecast_sha256": pin, "scope": "SYNTHETIC_POINTERS_ONLY",
            "provider_pit_verified": False, "predictive_validated": False, "evidence": out}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True)
    ops = parser.add_subparsers(dest="op", required=True)
    rd = ops.add_parser("read")
    rd.add_argument("key")
    wr = ops.add_parser("append")
    wr.add_argument("key")
    wr.add_argument("forecast_sha256")
    wr.add_argument("receipt_sha256")
    args = parser.parse_args()
    try:
        if args.op == "append":
            result = append(args.db, args.key, expected_forecast_sha256=args.forecast_sha256,
                            receipt_bytes=sys.stdin.buffer.read(8193),
                            expected_evidence_sha256=args.receipt_sha256)
        else:
            result = list_evidence(args.db, args.key)
    except (ValueError, KeyError, TypeError, RecursionError, sqlite3.Error):
        parser.exit(2, "per-match evidence unavailable or unqualified\n")
    print(_canonical(result))


if __name__ == "__main__":
    main()
