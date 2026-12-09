"""Read-only E20 evidence-slot bridge; not a status source or audit verdict."""
from hashlib import sha256
from hmac import compare_digest
import json
import re

SCHEMA = "futodds-v6-status-projection-v1"
PACKET = "futodds-e20-evidence-packet-v1"
GIT = re.compile(r"[0-9a-f]{40}")
HASH = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[A-Z]{0,4}[0-9]{1,3}")
TEST = ("software_unit", "software_hard", "software_integration", "real_data_exercised")
PREDICT = ("predictive_training", "predictive_calibration", "predictive_validation",
           "oos_certification_source_status")
DIRECT = ("implementation", "mathematical_evidence", "operational_source_status")
SLOTS = frozenset(DIRECT + TEST + PREDICT)
MAX_BYTES = 2 * 1024 * 1024
PROJECTION_SOURCE_KEYS = frozenset({"stages", "crosswalk", "formula_registry", "lab_oracles"})


class BridgeError(ValueError):
    """Malformed inputs cannot produce an evidence report."""


def _pin(value, regex):
    return type(value) is str and regex.fullmatch(value) and value != "0" * len(value)


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise BridgeError("duplicate JSON key")
        result[key] = value
    return result


def _document(raw, pin):
    if (type(raw) is not bytes or not 0 < len(raw) <= MAX_BYTES or not _pin(pin, HASH)
            or not compare_digest(sha256(raw).hexdigest(), pin)):
        raise BridgeError("input digest or size mismatch")
    try:
        document = json.loads(raw, object_pairs_hook=_unique)
    except (ValueError, UnicodeError, RecursionError):
        raise BridgeError("invalid input JSON") from None
    if type(document) is not dict:
        raise BridgeError("expected document object")
    return document


def _slots(row):
    if (type(row) is not dict or type(row.get("id")) is not str
            or not ID.fullmatch(row["id"])):
        raise BridgeError("invalid canonical component ID")
    values = {key: row.get(key) for key in DIRECT}
    for group, expected in (("test_evidence", TEST), ("predictive_evidence", PREDICT)):
        part = row.get(group)
        if type(part) is not dict or set(part) != set(expected):
            raise BridgeError("canonical slot schema drift")
        values.update(part)
    if any(type(status) is not str or not re.fullmatch(r"[A-Z][A-Z_]{1,90}", status)
           for status in values.values()):
        raise BridgeError("invalid canonical slot value")
    return values


def reconcile(projection_raw, packet_raw, *, expected_commit, expected_tree,
              expected_projection_sha256, expected_packet_sha256, expected_projection_sources=None):
    """Compare two independently pinned inputs; never authorize certification.

    The projection must come from the canonical all-ID generator. The evidence
    packet is only hash-pointer metadata, not evidence bytes or independent
    review. Matching caller-supplied pins and metadata does not authenticate
    a repository, checkout, or source. Generate and pin the canonical report
    separately from the independently verified exact generator and source
    blobs; validate the candidate commit/tree independently in Git. Optional
    source metadata pins detect disagreement but do not replace those checks.
    A report merely shaped as 511 rows has no authority by itself.
    """
    if not _pin(expected_commit, GIT) or not _pin(expected_tree, GIT):
        raise BridgeError("invalid exact candidate pin")
    p = _document(projection_raw, expected_projection_sha256)
    e = _document(packet_raw, expected_packet_sha256)
    source_binding = "CALLER_SOURCE_PINS_NOT_SUPPLIED"
    if expected_projection_sources is not None:
        if (type(expected_projection_sources) is not dict
                or set(expected_projection_sources) != PROJECTION_SOURCE_KEYS):
            raise BridgeError("invalid expected projection source pins")
        for source in expected_projection_sources.values():
            if (type(source) is not dict or set(source) != {"commit", "path", "git_blob_sha1"}
                    or not _pin(source["commit"], GIT) or not _pin(source["git_blob_sha1"], GIT)
                    or type(source["path"]) is not str or not source["path"]):
                raise BridgeError("invalid expected projection source metadata")
        if p.get("sources") != expected_projection_sources:
            raise BridgeError("projection source metadata drift")
        source_binding = "CALLER_SOURCE_PINS_MATCHED_METADATA_ONLY"
    rows = p.get("rows")
    if (p.get("schema") != SCHEMA or p.get("catalog_rows") != 511
            or ("selector" in p and (p["selector"] != "all" or p.get("selected_rows") != 511))
            or type(rows) is not list or len(rows) != 511):
        raise BridgeError("full canonical projection required")
    canonical = {}
    for row in rows:
        slots = _slots(row)
        ident = row["id"]
        if ident in canonical:
            raise BridgeError("duplicate canonical component")
        canonical[ident] = slots
    if (set(e) != {"schema", "candidate_commit", "candidate_tree", "projection_sha256", "entries"}
            or e["schema"] != PACKET or e["candidate_commit"] != expected_commit
            or e["candidate_tree"] != expected_tree
            or e["projection_sha256"] != expected_projection_sha256):
        raise BridgeError("candidate, tree or projection binding drift")
    entries = e["entries"]
    if type(entries) is not list or len(entries) > 511 * len(SLOTS):
        raise BridgeError("invalid evidence entries")
    receipts = {}
    for row in entries:
        if (type(row) is not dict or set(row) != {"id", "slot", "projected_status", "evidence_sha256"}
                or type(row["id"]) is not str or row["id"] not in canonical
                or type(row["slot"]) is not str or row["slot"] not in SLOTS
                or type(row["projected_status"]) is not str or not _pin(row["evidence_sha256"], HASH)):
            raise BridgeError("orphan component, invalid slot or evidence digest")
        key = (row["id"], row["slot"])
        if key in receipts:
            raise BridgeError("duplicate candidate evidence slot")
        receipts[key] = row["projected_status"]
    output, counts = [], {"MISSING": 0, "DRIFT": 0, "POINTER_ONLY": 0, "PROJECTION_NOT_APPLICABLE": 0}
    for ident, expected in sorted(canonical.items()):
        results = {}
        for slot, canonical_status in sorted(expected.items()):
            observed = receipts.get((ident, slot))
            if observed is not None:
                state = ("POINTER_ONLY" if observed == canonical_status
                         and canonical_status != "NOT_APPLICABLE" else "DRIFT")
            else:
                state = "PROJECTION_NOT_APPLICABLE" if canonical_status == "NOT_APPLICABLE" else "MISSING"
            results[slot] = state
            counts[state] += 1
        output.append({"id": ident, "evidence_slots": results})
    return {"scope": "E20_READ_ONLY_POINTER_RECONCILIATION", "candidate_commit": expected_commit,
            "candidate_tree": expected_tree, "projection_sha256": expected_projection_sha256,
            "packet_sha256": expected_packet_sha256,
            "input_binding": "CALLER_PINS_MATCHED_NOT_SOURCE_AUTHENTICATION",
            "projection_source_binding": source_binding,
            "candidate_review": "OPEN_NOT_INDEPENDENTLY_ATTESTED", "release_authorized": False,
            "counts": counts, "rows": output}
