"""FUTODDS E17 bounded synthetic replay API and local JSON-RPC/MCP stdio adapter."""
from __future__ import annotations

import argparse
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import re
import stat
import sys
from types import MappingProxyType

from e17_contract import MARKETS, REASONS, SCHEMA, RecordContractError, _instant, validate_prematch_record

SNAPSHOT_SCHEMA = "futodds.e17.synthetic-replay-snapshot.draft1"
REPLAY_SCHEMA = "futodds.e17.replay-lookup.draft1"
TOOL = "futodds_prematch_replay_lookup"
PROTOCOL = "2025-11-25"
MAX_SNAPSHOT_BYTES = 500_000
MAX_RECORDS = 600
MAX_RECORD_BYTES = 1536
MAX_FRAME_BYTES = 4096
MAX_RESPONSE_BYTES = 4096
MAX_FRAMES = 500
SYNTHETIC_ID = r"^SYNTHETIC-[A-Z0-9_-]{1,48}$"
SHA = re.compile(r"[0-9a-f]{64}")
VERSION = re.compile(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}")
QUERY_FIELDS = {"match_id", "market", "cutoff_utc"}


class ReplayError(ValueError):
    """Invalid or out-of-scope replay input."""


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ReplayError("duplicate JSON field")
        result[key] = value
    return result


def _unsupported_number(token):
    raise ReplayError("nonfinite JSON value")


def _decode(raw):
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                          parse_constant=_unsupported_number)
    except (ValueError, RecursionError):
        raise ReplayError("invalid JSON") from None


def _encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def _exact(value, fields):
    return type(value) is dict and set(value) == fields


def _key(query):
    if not _exact(query, QUERY_FIELDS):
        raise ReplayError("invalid replay query")
    match_id, market, cutoff = query["match_id"], query["market"], query["cutoff_utc"]
    if (type(match_id) is not str or re.fullmatch(SYNTHETIC_ID, match_id) is None
            or type(market) is not str or market not in MARKETS):
        raise ReplayError("invalid fixture identity or market")
    try:
        return match_id, market, _instant(cutoff, "cutoff_utc")
    except RecordContractError:
        raise ReplayError("invalid replay cutoff") from None


class ReplaySnapshot:
    """Open one externally pinned fixture snapshot; queries perform no further I/O."""

    def __init__(self, snapshot_bytes, expected_sha256):
        if type(snapshot_bytes) is not bytes or not 1 <= len(snapshot_bytes) <= MAX_SNAPSHOT_BYTES:
            raise ReplayError("snapshot size")
        if type(expected_sha256) is not str or SHA.fullmatch(expected_sha256) is None:
            raise ReplayError("snapshot pin required")
        found = sha256(snapshot_bytes).hexdigest()
        if not hmac.compare_digest(found, expected_sha256):
            raise ReplayError("snapshot digest mismatch")
        doc = _decode(snapshot_bytes)
        if (not _exact(doc, {"schema", "records"}) or doc["schema"] != SNAPSHOT_SCHEMA
                or type(doc["records"]) is not list or not 1 <= len(doc["records"]) <= MAX_RECORDS):
            raise ReplayError("invalid snapshot envelope")
        records = {}
        for record in doc["records"]:
            try:
                version = record.get("engine_version") if type(record) is dict else None
                if type(version) is not str or VERSION.fullmatch(version) is None:
                    raise ReplayError("unbounded record version")
                validate_prematch_record(record)
                key = _key({name: record[name] for name in QUERY_FIELDS})
                encoded = _encode(record)
            except ValueError:
                raise ReplayError("invalid fixture record") from None
            if len(encoded) > MAX_RECORD_BYTES:
                raise ReplayError("encoded record size")
            if key in records:
                raise ReplayError("duplicate match/market/cutoff")
            records[key] = encoded
        self._records = MappingProxyType(records)
        self.snapshot_sha256 = found

    def lookup(self, query):
        """Read one exact key. No nearest-cutoff fallback, ingest or export method."""
        blob = self._records.get(_key(query))
        record = _decode(blob) if blob is not None else None
        return {"schema": REPLAY_SCHEMA, "scope": "SYNTHETIC_PRE_MATCH_REPLAY",
                "snapshot_sha256": self.snapshot_sha256,
                "availability": record["status"] if record is not None else "NOT_FOUND",
                "provider_pit_verified": False, "record": record}


def _lookup_output_schema():
    """Publish the JSON shape, not proof of data/model authenticity or PIT."""
    utc = {"type": "string", "format": "date-time", "pattern": "Z$"}
    digest = {"type": "string", "pattern": "^[0-9a-f]{64}$", "not": {"const": "0" * 64}}
    nullable_digest = {"anyOf": [digest, {"type": "null"}]}
    probability = {"type": "number", "minimum": 0, "maximum": 1}

    def closed(properties):
        return {"type": "object", "properties": properties,
                "required": sorted(properties), "additionalProperties": False}

    record = closed({
        "schema": {"const": SCHEMA}, "mode": {"const": "PRE_MATCH"},
        "match_id": {"type": "string", "pattern": SYNTHETIC_ID},
        "market": {"enum": sorted(MARKETS)},
        "kickoff_utc": utc, "cutoff_utc": utc, "as_of_utc": utc,
        "latest_feature_available_utc": {"anyOf": [utc, {"type": "null"}]},
        "dataset_sha256": nullable_digest, "model_sha256": nullable_digest,
        "engine_version": {"type": "string", "pattern": r"^\d{1,6}\.\d{1,6}\.\d{1,6}$"},
        "status": {"enum": ["TECHNICAL", "MISSING"]},
        "reason": {"enum": [None, *sorted(REASONS)]},
        "probabilities": {"oneOf": [
            {"type": "null"},
            *(closed({k: probability for k in sorted(MARKETS[m])}) for m in sorted(MARKETS)),
        ]},
        "training": {"const": "NOT_TRAINED"}, "validation": {"const": "NOT_VALIDATED"},
        "money": {"const": "NO_REAL_MONEY"},
    })
    schema = closed({
        "schema": {"const": REPLAY_SCHEMA}, "scope": {"const": "SYNTHETIC_PRE_MATCH_REPLAY"},
        "snapshot_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        "availability": {"enum": ["TECHNICAL", "MISSING", "NOT_FOUND"]},
        "provider_pit_verified": {"const": False},
        "record": {"anyOf": [record, {"type": "null"}]},
    })
    schema["oneOf"] = [
        {"properties": {"availability": {"const": state}, "record": shape}}
        for state, shape in (
            ("NOT_FOUND", {"type": "null"}),
            ("MISSING", {"type": "object", "properties": {
                "status": {"const": "MISSING"}, "reason": {"type": "string"},
                "probabilities": {"type": "null"},
            }}),
            ("TECHNICAL", {"type": "object", "properties": {
                "status": {"const": "TECHNICAL"}, "reason": {"type": "null"},
                "dataset_sha256": {"type": "string"}, "model_sha256": {"type": "string"},
                "latest_feature_available_utc": {"type": "string"},
                "probabilities": {"type": "object"},
            }, "allOf": [
                {"if": {"properties": {"market": {"const": m}}},
                 "then": {"properties": {"probabilities": {"required": sorted(keys)}}}}
                for m, keys in sorted(MARKETS.items())
            ]}),
        )
    ]
    return schema


def _tool_description():
    return {"name": TOOL, "description": "Retrieve one pinned synthetic PRE-MATCH replay.",
            "inputSchema": {"type": "object", "additionalProperties": False,
                            "required": sorted(QUERY_FIELDS), "properties": {
                                "match_id": {"type": "string", "pattern": SYNTHETIC_ID},
                                "market": {"type": "string", "enum": sorted(MARKETS)},
                                "cutoff_utc": {"type": "string", "format": "date-time"},
                            }},
            "outputSchema": _lookup_output_schema(),
            "annotations": {"readOnlyHint": True, "destructiveHint": False,
                            "idempotentHint": True, "openWorldHint": False}}


def _response(rid, *, result=None, error=None):
    if error is not None:
        code, message = error
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}}
    return {"jsonrpc": "2.0", "id": rid, "result": result}


class ReplaySession:
    """A deliberately small stdio MCP subset, not a generic MCP gateway."""

    def __init__(self, snapshot, *, tool_description=_tool_description,
                 server_name="futodds-e17-synthetic-replay"):
        self._snapshot = snapshot
        self._tool = tool_description()
        self._server_name = server_name
        self._state = "NEW"

    def dispatch(self, obj):
        if (type(obj) is not dict or set(obj) - {"jsonrpc", "id", "method", "params"}
                or obj.get("jsonrpc") != "2.0" or type(obj.get("method")) is not str):
            return _response(None, error=(-32600, "Invalid Request"))
        method = obj["method"]
        params = obj.get("params", {})
        if "id" not in obj:
            if method == "notifications/initialized" and self._state == "INITIALIZING" and params == {}:
                self._state = "READY"
            return None
        rid = obj["id"]
        if not ((type(rid) is int and abs(rid) <= 2**53 - 1)
                or (type(rid) is str and 1 <= len(rid) <= 128)):
            return _response(None, error=(-32600, "Invalid Request"))
        if method == "ping" and params == {}:
            return _response(rid, result={})
        if method == "initialize":
            if self._state != "NEW":
                return _response(rid, error=(-32600, "Already initialized"))
            if (not _exact(params, {"protocolVersion", "capabilities", "clientInfo"})
                    or type(params["protocolVersion"]) is not str
                    or type(params["capabilities"]) is not dict
                    or type(params["clientInfo"]) is not dict):
                return _response(rid, error=(-32602, "Invalid initialize parameters"))
            self._state = "INITIALIZING"
            return _response(rid, result={"protocolVersion": PROTOCOL,
                                          "capabilities": {"tools": {"listChanged": False}},
                                          "serverInfo": {"name": self._server_name, "version": "0.1.0"}})
        if method not in ("tools/list", "tools/call"):
            return _response(rid, error=(-32601, "Method not found"))
        if self._state != "READY":
            return _response(rid, error=(-32002, "Not initialized"))
        if method == "tools/list":
            if params != {}:
                return _response(rid, error=(-32602, "Invalid list parameters"))
            return _response(rid, result={"tools": [self._tool]})
        if not _exact(params, {"name", "arguments"}) or params["name"] != self._tool["name"]:
            return _response(rid, error=(-32602, "Unknown tool or invalid call parameters"))
        try:
            result = self._snapshot.lookup(params["arguments"])
        except ReplayError:
            return _response(rid, error=(-32602, "Invalid replay lookup"))
        return _response(rid, result={"content": [{"type": "text", "text": _encode(result).decode("utf-8")}],
                                      "structuredContent": result, "isError": False})


def serve(reader, writer, snapshot, **session_options):
    """Serve bounded newline frames from an already opened stdio stream."""
    session = ReplaySession(snapshot, **session_options)
    for _ in range(MAX_FRAMES):
        line = reader.readline(MAX_FRAME_BYTES + 1)
        if not line:
            return
        if len(line) > MAX_FRAME_BYTES or not line.endswith(b"\n"):
            writer.write(_encode(_response(None, error=(-32600, "Invalid frame"))) + b"\n")
            writer.flush()
            return
        try:
            request = _decode(line)
        except ReplayError:
            response = _response(None, error=(-32700, "Parse error"))
        else:
            response = session.dispatch(request)
        if response is not None:
            frame = _encode(response) + b"\n"
            if len(frame) > MAX_RESPONSE_BYTES:
                frame = _encode(_response(response["id"], error=(-32003, "Response too large"))) + b"\n"
            writer.write(frame)
            writer.flush()


def read_snapshot_file(path):
    """Linux operator-selected path, not hostile path mediation.

    Check the opened descriptor (not a previous pathname lookup). Nonblocking
    open prevents an accidental FIFO waiting forever before its type check.
    A concurrent append cannot defeat the bounded read.
    """
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or not 1 <= info.st_size <= MAX_SNAPSHOT_BYTES:
            raise ReplayError("snapshot must be a nonempty bounded regular file")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            return stream.read(MAX_SNAPSHOT_BYTES + 1)
    finally:
        os.close(fd)


def demo_snapshot():
    record = {"schema": SCHEMA, "match_id": "SYNTHETIC-DEMO", "mode": "PRE_MATCH",
              "market": "1X2_FT", "kickoff_utc": "2025-01-03T15:00:00Z",
              "cutoff_utc": "2025-01-03T14:59:00Z", "as_of_utc": "2025-01-03T14:59:30Z",
              "latest_feature_available_utc": "2025-01-03T14:58:00Z",
              "dataset_sha256": "a" * 64, "model_sha256": "b" * 64, "engine_version": "0.1.0",
              "status": "TECHNICAL", "reason": None,
              "probabilities": {"home": 0.5, "draw": 0.3, "away": 0.2},
              "training": "NOT_TRAINED", "validation": "NOT_VALIDATED", "money": "NO_REAL_MONEY"}
    raw = _encode({"schema": SNAPSHOT_SCHEMA, "records": [record]})
    return raw, sha256(raw).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--snapshot", type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--lookup", nargs=3, metavar=("MATCH_ID", "MARKET", "CUTOFF_UTC"))
    args = parser.parse_args(argv)
    try:
        if args.demo:
            raw, pin = demo_snapshot()
        else:
            pin = args.sha256
            if type(pin) is not str or SHA.fullmatch(pin) is None:
                raise ReplayError("snapshot pin required")
            raw = read_snapshot_file(args.snapshot)
        snapshot = ReplaySnapshot(raw, pin)
        if args.lookup is not None:
            print(_encode(snapshot.lookup(dict(zip(("match_id", "market", "cutoff_utc"), args.lookup)))).decode())
        else:
            serve(sys.stdin.buffer, sys.stdout.buffer, snapshot)
    except (ReplayError, OSError):
        print("Invalid offline replay input or stream.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
