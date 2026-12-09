"""Read-only, candidate-scoped 511-component progress register (no verdicts)."""
from e20_component_slot_bridge import (BridgeError, GIT, HASH, SCHEMA,
                                       _document, _pin, _slots)

PACKET = "futodds-v6-component-attestations-v1"
SCHEMA_REGISTER = "futodds-v6-component-progress-register-v1"
FLAGS = ("IMPLEMENTATO", "ESEGUITO_REAL", "VERIFIED_REAL", "FAST_PASS",
         "HARD_PASS", "INPUT_MISSING", "CERTIFIED", "INTEGRATED")
_STATES = ("EVIDENCE_POINTER", "NOT_RUN", "FAILED", "NOT_APPLICABLE", "UNKNOWN")
_PACKET_KEYS = {"schema", "candidate_commit", "candidate_tree", "projection_sha256", "entries"}
_ENTRY_KEYS = {"id", "flag", "state", "evidence_sha256"}


def project(projection_raw, packet_raw, *, expected_commit, expected_tree,
            expected_projection_sha256, expected_packet_sha256):
    """Project explicit per-ID receipts using independently established input pins.

    This is metadata reconciliation, not authentication or a certificate
    issuer. EVIDENCE_POINTER means a digest was recorded, not that the
    referenced material was opened or validated. A canonical projection is
    required; shape and SHA checks alone do not authenticate its origin.
    Aggregates are counts of receipt states, never counts of passed gates.
    """
    if not _pin(expected_commit, GIT) or not _pin(expected_tree, GIT):
        raise BridgeError("invalid candidate pin")
    p = _document(projection_raw, expected_projection_sha256)
    e = _document(packet_raw, expected_packet_sha256)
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
        canonical[ident] = slots["implementation"]

    if (set(e) != _PACKET_KEYS or e["schema"] != PACKET
            or e["candidate_commit"] != expected_commit
            or e["candidate_tree"] != expected_tree
            or e["projection_sha256"] != expected_projection_sha256):
        raise BridgeError("attestation candidate, tree or projection mismatch")

    entries = e["entries"]
    if type(entries) is not list or len(entries) > 511 * len(FLAGS):
        raise BridgeError("invalid attestation entries")
    observed = {}
    for item in entries:
        if type(item) is not dict:
            raise BridgeError("attestation must be an object")
        extra = ({"execution_sha256"} if item.get("flag") == "VERIFIED_REAL"
                 and item.get("state") == "EVIDENCE_POINTER" else set())
        if set(item) != _ENTRY_KEYS | extra:
            raise BridgeError("invalid attestation fields")
        ident, flag, state = (item[key] for key in ("id", "flag", "state"))
        digest = item["evidence_sha256"]
        if (type(ident) is not str or ident not in canonical
                or type(flag) is not str or flag not in FLAGS
                or type(state) is not str or state not in _STATES[0:4]
                or (digest is not None if state == "NOT_RUN" else not _pin(digest, HASH))
                or (extra and (not _pin(item["execution_sha256"], HASH)
                               or digest == item["execution_sha256"]))):
            raise BridgeError("invalid component, flag, state or evidence digest")
        key = (ident, flag)
        if key in observed:
            raise BridgeError("duplicate component flag")
        observed[key] = {key: item[key] for key in ("state", "evidence_sha256", *sorted(extra))}

    output = []
    counts = {flag: dict.fromkeys(_STATES, 0) for flag in FLAGS}
    for ident in sorted(canonical):
        states = {flag: observed.get((ident, flag),
                  {"state": "UNKNOWN", "evidence_sha256": None}) for flag in FLAGS}
        run = states["ESEGUITO_REAL"]
        verify = states["VERIFIED_REAL"]
        if (verify["state"] == "EVIDENCE_POINTER"
                and (run["state"] != "EVIDENCE_POINTER"
                     or verify["execution_sha256"] != run["evidence_sha256"])):
            raise BridgeError("independent verification must bind the same component execution")
        for flag, receipt in states.items():
            counts[flag][receipt["state"]] += 1
        output.append({"id": ident, "catalog_implementation_status": canonical[ident],
                       "flags": states})
    return {"schema": SCHEMA_REGISTER, "candidate_commit": expected_commit,
            "candidate_tree": expected_tree, "projection_sha256": expected_projection_sha256,
            "packet_sha256": expected_packet_sha256, "catalog_rows": 511,
            "receipt_state_counts": counts, "rows": output,
            "independent_evidence_validated": False, "release_authorized": False}
