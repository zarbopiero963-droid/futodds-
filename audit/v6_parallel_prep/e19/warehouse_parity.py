"""E19 offline synthetic API-to-existing-warehouse parity gate; no ETL or I/O."""
from datetime import datetime
import hashlib
import hmac
import json
import math
import re


class ParityError(ValueError):
    """Invalid or unmatched synthetic parity evidence."""


VERSION = "E19_SYNTHETIC_WAREHOUSE_PARITY_V2"
EXPECTED = {"schema", "scope", "dataset_date", "dataset_sealed_utc", "max_delay_seconds", "expected_levels", "required_payload_paths"}
ENVELOPE = {"schema", "scope", "channel", "dataset_date", "rows"}
IDENTITY = {"namespace", "match_ref", "captured_utc", "ordinal", "market", "selection", "line", "side", "level"}
ROW = IDENTITY | {"arrived_utc", "payload"}
MAX_ROWS = 256
MAX_BYTES = 512_000
FIXTURE = re.compile(r"SYNTHETIC-[A-Z0-9_-]{1,48}")
TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
LINE = re.compile(r"(?:0|[1-9][0-9]?)\.[05]")
REQUIRED_TYPES = {
    "object": (dict,), "array": (list,), "integer": (int,), "number": (int, float),
    "number_or_null": (int, float, type(None)), "text": (str,), "boolean": (bool,), "null": (type(None),),
}
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _closed(obj, expected):
    if type(obj) is not dict or set(obj) != expected:
        raise ParityError("unexpected evidence fields")


def _pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ParityError("duplicate JSON member")
        out[key] = value
    return out


def _validate_tree(obj, depth=0):
    if depth > 12:
        raise ParityError("payload exceeds maximum depth")
    if type(obj) is dict:
        if len(obj) > 64 or any(type(k) is not str or not 1 <= len(k) <= 128 for k in obj):
            raise ParityError("invalid bounded string keys")
        for value in obj.values():
            _validate_tree(value, depth + 1)
    elif type(obj) is list:
        if len(obj) > 512:
            raise ParityError("over-budget array")
        for value in obj:
            _validate_tree(value, depth + 1)
    elif type(obj) is str:
        if len(obj) > 4096:
            raise ParityError("over-budget string")
    elif type(obj) is int:
        if abs(obj) > 2**53 - 1:
            raise ParityError("integer outside interoperable exact range")
    elif type(obj) is float:
        if not math.isfinite(obj):
            raise ParityError("nonfinite float")
    elif type(obj) is not bool and obj is not None:
        raise ParityError("unsupported payload type")


def canonical(obj):
    """Stable Python JSON byte contract; object keys sorted, arrays never sorted."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def _decode(raw):
    if type(raw) is not bytes or not 1 <= len(raw) <= MAX_BYTES:
        raise ParityError("bounded canonical JSON bytes required")
    try:
        obj = json.loads(raw, object_pairs_hook=_pairs)
        if canonical(obj) != raw:
            raise ParityError("noncanonical JSON bytes")
    except (ValueError, RecursionError, UnicodeError) as exc:
        raise ParityError("invalid or noncanonical JSON evidence") from exc
    return obj


def _time(value):
    if type(value) is not str or not TIME.fullmatch(value):
        raise ParityError("UTC timestamp with whole seconds required")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ParityError("invalid UTC timestamp") from exc


def _key(row, date):
    match = row["match_ref"]
    stamp = row["captured_utc"]
    if (row["namespace"] != "SYNTHETIC_FUTODDS_FIXTURE"
            or type(match) is not str or FIXTURE.fullmatch(match) is None
            or type(row["ordinal"]) is not int or not 1 <= row["ordinal"] <= 10000
            or type(row["market"]) is not str or row["market"] not in ("MATCH_ODDS", "OVER_UNDER")
            or type(row["side"]) is not str or row["side"] not in ("BACK", "LAY")
            or type(row["level"]) is not int or not 1 <= row["level"] <= 100):
        raise ParityError("unsupported synthetic match/market/price-level identity")
    selection, line = row["selection"], row["line"]
    if row["market"] == "MATCH_ODDS":
        if type(selection) is not str or selection not in ("HOME", "DRAW", "AWAY") or line is not None:
            raise ParityError("invalid unlined match-odds selection or line")
    elif (type(selection) is not str or selection not in ("OVER", "UNDER") or type(line) is not str
          or not LINE.fullmatch(line)):
        raise ParityError("invalid over/under selection or canonical goal line")
    if _time(stamp).date().isoformat() != date:
        raise ParityError("observation outside pinned UTC dataset date")
    return row["namespace"], match, stamp, row["ordinal"], row["market"], selection, line, row["side"], row["level"]


def _required_paths(rules):
    if type(rules) is not list or not 1 <= len(rules) <= 64:
        raise ParityError("independent typed payload paths required")
    lookup = {}
    for rule in rules:
        _closed(rule, {"path", "type"})
        path, kind = (rule[k] for k in ("path", "type"))
        if (type(path) is not list or not 1 <= len(path) <= 12
                or any(type(member) is not str or not 1 <= len(member) <= 128 for member in path)
                or type(kind) is not str or kind not in REQUIRED_TYPES):
            raise ParityError("invalid required payload path or type")
        key = tuple(path)
        if key in lookup:
            raise ParityError("duplicate required payload path")
        lookup[key] = kind
    if lookup.get(("price",)) != "number_or_null":
        raise ParityError("typed price path required")
    for path in lookup:
        if any(lookup.get(path[:i], "object") != "object" for i in range(1, len(path))):
            raise ParityError("conflicting required payload container types")
    return lookup


def _check_required_paths(payload, required):
    for path, kind in required.items():
        value = payload
        for member in path:
            if type(value) is not dict:
                raise ParityError("required payload container is not an object")
            if member not in value:
                raise ParityError("missing required payload member (explicit null differs)")
            value = value[member]
        if type(value) not in REQUIRED_TYPES[kind]:
            raise ParityError("required payload member has incorrect type")


def _expected(raw, pin):
    if (type(raw) is not bytes or not 1 <= len(raw) <= MAX_BYTES
            or type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}", pin) is None
            or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), pin)):
        raise ParityError("independent manifest SHA-256 mismatch")
    manifest = _decode(raw)
    _closed(manifest, EXPECTED)
    date, sealed, lag = (manifest[k] for k in ("dataset_date", "dataset_sealed_utc", "max_delay_seconds"))
    if (manifest["schema"] != VERSION or manifest["scope"] != "SYNTHETIC_OFFLINE_ONLY"
            or type(date) is not str or DATE.fullmatch(date) is None
            or type(lag) is not int or not 0 <= lag <= 86400):
        raise ParityError("invalid synthetic dataset admission")
    closing = _time(sealed)
    rows = manifest["expected_levels"]
    if type(rows) is not list or not 1 <= len(rows) <= MAX_ROWS:
        raise ParityError("independent scheduled price levels required")
    expected = set()
    for row in rows:
        _closed(row, IDENTITY)
        key = _key(row, date)
        if key in expected or _time(key[2]) > closing:
            raise ParityError("duplicate or post-seal manifest observation")
        expected.add(key)
    return date, closing, lag, expected, _required_paths(manifest["required_payload_paths"])


def _diff(left, right):
    """Count differing leaf/container categories, never emit data or identities."""
    if type(left) is not type(right):
        return 0, 1, 0
    if type(left) is dict:
        missing = len(left.keys() ^ right.keys())
        types = values = 0
        for key in left.keys() & right.keys():
            m, t, v = _diff(left[key], right[key])
            missing += m
            types += t
            values += v
        return missing, types, values
    if type(left) is list:
        missing, types, values = abs(len(left) - len(right)), 0, 0
        for a,b in zip(left,right):
            m, t, v = _diff(a,b)
            missing += m
            types += t
            values += v
        return missing, types, values
    return 0, 0, int(canonical(left) != canonical(right))


def _channel(raw, channel, date, close, lag, expected, required):
    packet = _decode(raw)
    _closed(packet, ENVELOPE)
    if (packet["schema"] != VERSION or packet["scope"] != "SYNTHETIC_OFFLINE_ONLY"
            or packet["channel"] != channel or packet["dataset_date"] != date):
        raise ParityError("channel or dataset scope mismatch")
    rows = packet["rows"]
    if type(rows) is not list or len(rows) > MAX_ROWS:
        raise ParityError("bounded rows required")
    observed = {}
    for row in rows:
        _closed(row, ROW)
        key = _key(row, date)
        if key in observed:
            raise ParityError("duplicate price level")
        seen, arrival = _time(key[2]), _time(row["arrived_utc"])
        delta = (arrival - seen).total_seconds()
        if not 0 <= delta <= lag or arrival > close:
            raise ParityError("late, early, or post-seal channel arrival")
        payload = row["payload"]
        if type(payload) is not dict:
            raise ParityError("projected payload object required")
        _validate_tree(payload)
        _check_required_paths(payload, required)
        observed[key] = payload
    if observed.keys() != expected:
        raise ParityError("missing/gapped or unexpected scheduled price level")
    return observed


def compare(api, existing, *, expected_manifest, expected_sha256):
    """Pure comparator; return aggregate synthetic equality or fail closed."""
    date, closing, lag, scheduled, required = _expected(expected_manifest, expected_sha256)
    left = _channel(api, "API_PROJECTED", date, closing, lag, scheduled, required)
    right = _channel(existing, "EXISTING_WAREHOUSE_PROJECTED", date, closing, lag, scheduled, required)
    expected_order = sorted(scheduled)
    count_missing = count_types = count_values = 0
    for key in expected_order:
        m, t, v = _diff(left[key], right[key])
        count_missing += m
        count_types += t
        count_values += v
    lh = hashlib.sha256(canonical([[key,left[key]] for key in expected_order])).hexdigest()
    rh = hashlib.sha256(canonical([[key,right[key]] for key in expected_order])).hexdigest()
    status = "SYNTHETIC_PARITY" if (count_missing, count_types, count_values)==(0,0,0) and lh==rh else "MISMATCH"
    return {"schema":VERSION, "scope":"SYNTHETIC_OFFLINE_ONLY", "status":status, "dataset_date":date,
            "expected_levels":len(scheduled), "required_payload_paths":len(required), "api_levels":len(left), "warehouse_levels":len(right),
            "missing_members":count_missing, "type_mismatches":count_types, "value_mismatches":count_values,
            "manifest_sha256":expected_sha256, "api_content_sha256":lh, "warehouse_content_sha256":rh,
            "proof_kind":"SEMANTIC_PROJECTION_ONLY", "authenticated_provider":False,
            "pit_verified":False, "operational":False, "production_write":False}
