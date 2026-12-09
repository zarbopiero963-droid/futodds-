"""Private per-source archive report projection; arithmetic pointers, not certificates."""
from datetime import date
from hashlib import sha256
import json
import math

from e20_archive_audit import IDS
from e20_component_register import PACKET, project
from e20_component_slot_bridge import BridgeError, GIT, HASH, MAX_BYTES, _document, _pin, _unique

ORACLE = "futodds-v6-independent-archive-oracle-v1"
BRIDGE = "futodds-v6-archive-register-bridge-v1"
_RESULT = {"snapshot_rows", "score_matches", "formulas", "seconds_kernel", "peak_mib_kernel",
           "tolerance", "certified", "pins"}
_PINS = {"candidate", "tree", "manifest_sha256", "kernel_sha256", "runner_sha256",
         "python", "packages", "qa_checkpoint_sha256"}
LIVE = "LIVE_NORMALIZED_PARQUET"
PREMATCH = "PREMATCH_CSV_DERIVED_PL10"
_SOURCE_KEYS = {"source_kind", "source_month"}



def _encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _hash(raw):
    return sha256(raw).hexdigest()


def _require(condition, message):
    if not condition:
        raise BridgeError(message)


def _count(value, low=0):
    return type(value) is int and value >= low


def _finite(value):
    return type(value) in (float, int) and 0 <= value <= 1e15 and math.isfinite(value)


def _legal_day(value):
    try:
        return type(value) is str and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def _verify_formula(formula):
    _require(type(formula) is dict, "malformed formula outcome")
    state = formula.get("state")
    if state == "INPUT_MISSING":
        _require(set(formula) == {"state", "reason", "comparisons"}
                 and formula["reason"] == "NO_ELIGIBLE_SCORE_COHORT_OR_SUPPORT"
                 and _count(formula["comparisons"]) and formula["comparisons"] == 0,
                 "invalid per-source input absence")
        return
    _require(set(formula) == {"state", "comparisons", "failed", "max_abs_error", "matches", "cohorts"}
             and state in ("VERIFIED_REAL_ARITHMETIC", "DISCREPANCY")
             and _count(formula["comparisons"], 1) and _count(formula["failed"])
             and formula["failed"] <= formula["comparisons"]
             and (formula["failed"] == 0) == (state == "VERIFIED_REAL_ARITHMETIC")
             and _finite(formula["max_abs_error"])
             and _count(formula["matches"], 1) and _count(formula["cohorts"], 1)
             and formula["cohorts"] <= formula["matches"],
             "invalid per-source comparison counters")


def _archive_rows(raw, expected_sha, *, candidate, tree, runner, kernel, manifests,
                  source_kind=LIVE, source_month=None):
    _require((source_kind == LIVE and source_month is None) or
             (source_kind == PREMATCH and type(source_month) is str and len(source_month) == 7
              and _legal_day(source_month + "-01")), "invalid pinned source kind/month")
    _require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES
             and _pin(expected_sha, HASH) and _hash(raw) == expected_sha, "archive report digest or size")
    _require(type(manifests) in (set, frozenset) and 0 < len(manifests) <= 16
             and all(_pin(value, HASH) for value in manifests)
             and _pin(candidate, GIT) and _pin(tree, GIT)
             and _pin(runner, HASH) and _pin(kernel, HASH), "invalid exact source or executable pins")
    rows = {}
    for line in raw.splitlines():
        try:
            row = json.loads(line, object_pairs_hook=_unique)
        except (ValueError, UnicodeError, RecursionError):
            raise BridgeError("invalid archive report JSONL") from None
        _require(type(row) is dict, "archive report records must be objects")
        mode = row.get("mode")
        if mode == "NOT_VERIFIED":
            _require(set(row) == {"manifest_sha256", "mode", "failure_class"}
                     and type(row["failure_class"]) is str, "invalid source rejection")
            manifest = row["manifest_sha256"]
        else:
            _require(mode in ("REUSED", "EXECUTED") and set(row) == {"day", "mode", "run_key", "result"}
                     and (_legal_day(row["day"]) if source_kind == LIVE else row["day"] == source_month),
                     "invalid archive runner envelope")
            result = row["result"]
            _require(type(result) is dict, "malformed verifier result")
            unified = "source_kind" in result or "records_in_slice" in result or "prepared_rows" in result
            count_key = "prepared_rows" if source_kind == PREMATCH else "snapshot_rows"
            required = (_RESULT - {"snapshot_rows"}) | {count_key}
            if unified:
                required |= {"source_kind", "records_in_slice"}
            _require(set(result) == required and type(result["certified"]) is int
                     and result["certified"] == 0 and (unified or source_kind == LIVE),
                     "unexpected report schema or certification")
            if unified:
                _require(result["source_kind"] == source_kind
                         and (source_kind == LIVE or row["day"] == source_month),
                         "archive source kind/month drift")
            pins = result["pins"]
            _require(type(pins) is dict and set(pins) == (_PINS | (_SOURCE_KEYS if unified else set()))
                     and (not unified or (pins["source_kind"] == source_kind
                                         and pins["source_month"] == source_month))
                     and pins["candidate"] == candidate
                     and pins["tree"] == tree and pins["runner_sha256"] == runner
                     and pins["kernel_sha256"] == kernel and _pin(pins["manifest_sha256"], HASH)
                     and (pins["qa_checkpoint_sha256"] is None or _pin(pins["qa_checkpoint_sha256"], HASH))
                     and type(pins["python"]) is str and bool(pins["python"])
                     and type(pins["packages"]) is dict and set(pins["packages"]) == {"numpy", "scipy", "pyarrow"}
                     and all(type(v) is str and bool(v) for v in pins["packages"].values())
                     and _hash(_encode(pins)) == row["run_key"], "archive recipe or run key drift")
            manifest = pins["manifest_sha256"]
            tol = result["tolerance"]
            input_rows = result[count_key]
            in_slice = result["records_in_slice"] if unified else input_rows
            _require(_count(input_rows) and _count(in_slice) and _count(result["score_matches"])
                     and result["score_matches"] <= in_slice <= input_rows
                     and (source_kind != LIVE or in_slice == input_rows)
                     and _finite(result["seconds_kernel"]) and _finite(result["peak_mib_kernel"])
                     and type(tol) is dict and set(tol) == {"atol", "rtol"}
                     and all(_finite(value) for value in tol.values())
                     and type(result["formulas"]) is dict
                     and set(result["formulas"]) == set(IDS) | ({"9"} if unified and source_kind == LIVE else set()),
                     "invalid aggregate counts, tolerance or formula set")
            for ident in IDS:
                formula = result["formulas"][ident]
                _verify_formula(formula)
                _require(formula.get("matches", 0) <= result["score_matches"], "formula exceeds source coverage")
            if "9" in result["formulas"]:
                # The attachment recipe has additional pins not present in the
                # base recipe. Never convert its counters to registry evidence.
                sidecar = result["formulas"]["9"]
                _require(type(sidecar) is dict
                         and sidecar.get("state") in ("INPUT_MISSING", "NOT_VERIFIED",
                                                      "VERIFIED_REAL_ARITHMETIC", "DISCREPANCY"),
                         "invalid attached ID9 metadata")
                if "run_key" in sidecar:
                    _require(_pin(sidecar["run_key"], HASH)
                             and sidecar.get("evidence_mode") in ("EXECUTED", "REUSED"),
                             "invalid attached ID9 metadata")
        _require(_pin(manifest, HASH) and manifest in manifests and manifest not in rows,
                 "unexpected or repeated source manifest")
        rows[manifest] = row
    _require(set(rows) == manifests, "archive report does not cover pinned manifest set")
    return rows


def _oracle_receipts(raw, expected_sha, *, candidate, tree, manifest, eligible, source=None):
    if raw is None and expected_sha is None:
        return {}
    doc = _document(raw, expected_sha)
    scope = source or {}
    _require(set(doc) == {"schema", "candidate_commit", "candidate_tree", "manifest_sha256", "entries"} | set(scope)
             and all(doc[key] == value for key, value in scope.items())
             and doc["schema"] == ORACLE and doc["candidate_commit"] == candidate
             and doc["candidate_tree"] == tree and doc["manifest_sha256"] == manifest
             and type(doc["entries"]) is list and len(doc["entries"]) <= len(IDS),
             "independent oracle envelope drift")
    out = {}
    for item in doc["entries"]:
        _require(type(item) is dict and set(item) == {"id", "execution_sha256", "oracle_sha256",
                                                      "verdict", "scope"}, "invalid oracle entry")
        ident, run, proof = (item[key] for key in ("id", "execution_sha256", "oracle_sha256"))
        _require(type(ident) is str and ident in eligible and ident not in out
                 and run == eligible[ident] and _pin(proof, HASH) and proof != run
                 and item["verdict"] == "PASS" and item["scope"] == "ARCHIVE_ARITHMETIC_ONLY",
                 "independent oracle evidence not bound to a passing component execution")
        # Pointer to the bound oracle entry, not simply the digest of an alleged oracle.
        out[ident] = _hash(_encode({"schema": ORACLE, "candidate_commit": candidate,
                                   "candidate_tree": tree, "manifest_sha256": manifest, "entry": item} | scope))
    return out


def bridge(projection_raw, report_raw, *, expected_commit, expected_tree, expected_projection_sha256,
           expected_report_sha256, expected_runner_sha256, expected_kernel_sha256,
           expected_manifests, selected_manifest, oracle_raw=None, expected_oracle_sha256=None,
           expected_source_kind=LIVE, expected_source_month=None):
    """Emit one manifest-specific eight-flag register; never pool archives.

    Oracle packet authority and source authenticity are external; the CLI's
    own arithmetic comparison is not an independent VERIFIED_REAL receipt.
    """
    sources = _archive_rows(report_raw, expected_report_sha256, candidate=expected_commit,
                            tree=expected_tree, runner=expected_runner_sha256,
                            kernel=expected_kernel_sha256, manifests=expected_manifests,
                            source_kind=expected_source_kind, source_month=expected_source_month)
    _require(_pin(selected_manifest, HASH) and selected_manifest in sources, "selected manifest not in report")
    selected = sources[selected_manifest]
    entries, pending, eligible, pending_recipe = [], [], {}, []
    scope = {}
    if selected["mode"] != "NOT_VERIFIED":
        report = selected["result"]
        extras = {}
        if "source_kind" in report:
            scope = {key: report["pins"][key] for key in _SOURCE_KEYS}
            count_key = "prepared_rows" if expected_source_kind == PREMATCH else "snapshot_rows"
            extras = {"records_in_slice": report["records_in_slice"], count_key: report[count_key]}
        else:
            extras["snapshot_rows"] = report["snapshot_rows"]
        for ident, formula in sorted(report["formulas"].items()):
            if ident == "9":
                pending_recipe.append(ident)
                continue
            # Runtime measurement and cache replay Mode are deliberately not identity.
            pointer = _hash(_encode({"schema": BRIDGE, "scope": "ARCHIVE_ARITHMETIC_ONLY",
                                     "id": ident, "run_key": selected["run_key"], "pins": report["pins"],
                                     "formulas": formula, "tolerance": report["tolerance"],
                                     "score_matches": report["score_matches"]} | extras))
            state = formula["state"]
            entries.append({"id": ident, "flag": ("INPUT_MISSING" if state == "INPUT_MISSING"
                                                    else "ESEGUITO_REAL"),
                            "state": "EVIDENCE_POINTER", "evidence_sha256": pointer})
            if state == "VERIFIED_REAL_ARITHMETIC":
                eligible[ident] = pointer
            elif state == "DISCREPANCY":
                entries.append({"id": ident, "flag": "VERIFIED_REAL",
                                "state": "FAILED", "evidence_sha256": pointer})
    for ident, pointer in _oracle_receipts(oracle_raw, expected_oracle_sha256, candidate=expected_commit,
                                            tree=expected_tree, manifest=selected_manifest,
                                            eligible=eligible, source=scope).items():
        entries.append({"id": ident, "flag": "VERIFIED_REAL", "state": "EVIDENCE_POINTER",
                        "evidence_sha256": pointer, "execution_sha256": eligible.pop(ident)})
    pending.extend(sorted(eligible))
    packet = _encode({"schema": PACKET, "candidate_commit": expected_commit, "candidate_tree": expected_tree,
                      "projection_sha256": expected_projection_sha256, "entries": entries})
    out = project(projection_raw, packet, expected_commit=expected_commit, expected_tree=expected_tree,
                  expected_projection_sha256=expected_projection_sha256, expected_packet_sha256=_hash(packet))
    return {"schema": BRIDGE, "manifest_sha256": selected_manifest, "archive_report_sha256": expected_report_sha256,
            "source_state": "SOURCE_NOT_VERIFIED" if selected["mode"] == "NOT_VERIFIED" else "ARCHIVE_ARITHMETIC_ONLY",
            "ids_pending_independent_receipt": pending, "ids_pending_recipe_validation": pending_recipe,
            "source_kind": expected_source_kind, "source_month": expected_source_month,
            "oracle_packet_sha256": expected_oracle_sha256, "register": out}
