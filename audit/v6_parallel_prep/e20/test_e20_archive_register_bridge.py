import copy
import unittest

from e20_archive_register_bridge import BRIDGE, ORACLE, BridgeError, _encode, _hash, bridge
from e20_archive_audit import IDS
from e20_component_slot_bridge import DIRECT, PREDICT, SCHEMA, TEST

C, T, R, K, A, B, O = "a"*40, "b"*40, "c"*64, "d"*64, "e"*64, "f"*64, "1"*64


def source(manifest=A, mode="EXECUTED"):
    pins = {"candidate": C, "tree": T, "manifest_sha256": manifest, "kernel_sha256": K,
            "runner_sha256": R, "python": "3.11.0", "packages": dict.fromkeys(("numpy","scipy","pyarrow"),"1"),
            "qa_checkpoint_sha256": None}
    good = {"state": "VERIFIED_REAL_ARITHMETIC", "comparisons": 10, "failed": 0,
            "max_abs_error": 1e-10, "matches": 3, "cohorts": 1}
    formulas = {i: good.copy() for i in IDS}
    formulas["2"] = good | {"state": "DISCREPANCY", "failed": 1}
    formulas["8"] = {"state": "INPUT_MISSING", "reason": "NO_ELIGIBLE_SCORE_COHORT_OR_SUPPORT", "comparisons": 0}
    return {"day": "2025-09-29", "mode": mode, "run_key": _hash(_encode(pins)),
            "result": {"certified": 0, "pins": pins, "score_matches": 3, "snapshot_rows": 20,
                       "seconds_kernel": 0.1, "peak_mib_kernel": 1.0, "formulas": formulas,
                       "tolerance": {"atol": 1e-8, "rtol": 1e-8}}}


def fixture(rows, ore=None, **kw):
    ids = list(IDS) + [str(i) for i in range(10, 10 + 511 - len(IDS))]
    p = _encode({"schema": SCHEMA, "catalog_rows": 511, "rows": [
        {"id": i, **dict.fromkeys(DIRECT, "UNKNOWN"), "test_evidence": dict.fromkeys(TEST, "UNKNOWN"),
         "predictive_evidence": dict.fromkeys(PREDICT, "UNKNOWN")} for i in ids]})
    rs = b"\n".join(_encode(x) for x in rows)
    oracle = _encode(ore) if ore is not None else None
    opts = {"expected_commit": C, "expected_tree": T, "expected_projection_sha256": _hash(p),
            "expected_report_sha256": _hash(rs), "expected_runner_sha256": R, "expected_kernel_sha256": K,
            "expected_manifests": {A}, "selected_manifest": A,
            "oracle_raw": oracle, "expected_oracle_sha256": _hash(oracle) if oracle is not None else None}
    return bridge(p, rs, **(opts | kw))


def flags(out, ident):
    return next(row["flags"] for row in out["register"]["rows"] if row["id"] == ident)


def oracle(execution, *, manifest=A, evidence=O):
    return {"schema": ORACLE, "candidate_commit": C, "candidate_tree": T, "manifest_sha256": manifest,
            "entries": [{"id": "1", "execution_sha256": execution, "oracle_sha256": evidence,
                         "verdict": "PASS", "scope": "ARCHIVE_ARITHMETIC_ONLY"}]}


class ArchiveRegisterBridgeTests(unittest.TestCase):
    def test_scoped_run_pointers_and_pending_verification_without_oracle(self):
        out = fixture([source()])
        self.assertEqual(out["schema"], BRIDGE)
        self.assertEqual(len(out["register"]["rows"]), 511)
        self.assertEqual(out["ids_pending_independent_receipt"], ["1", "QR04"])
        self.assertEqual(flags(out,"1")["ESEGUITO_REAL"]["state"], "EVIDENCE_POINTER")
        self.assertEqual(flags(out,"1")["VERIFIED_REAL"]["state"], "UNKNOWN")
        self.assertEqual(flags(out,"2")["VERIFIED_REAL"]["state"], "FAILED")
        self.assertEqual(flags(out,"8")["INPUT_MISSING"]["state"], "EVIDENCE_POINTER")
        self.assertEqual(flags(out,"8")["ESEGUITO_REAL"]["state"], "UNKNOWN")
        self.assertEqual(flags(out,"10")["INPUT_MISSING"]["state"], "UNKNOWN")
        for label in ("CERTIFIED", "INTEGRATED"):
            self.assertEqual(out["register"]["receipt_state_counts"][label]["UNKNOWN"], 511)

    def test_verified_pointer_requires_separate_matching_artifact(self):
        run = flags(fixture([source()]),"1")["ESEGUITO_REAL"]["evidence_sha256"]
        out = fixture([source()], oracle(run))
        item = flags(out,"1")["VERIFIED_REAL"]
        self.assertEqual(item["execution_sha256"], run)
        self.assertNotEqual(item["evidence_sha256"], run)
        self.assertEqual(out["ids_pending_independent_receipt"], ["QR04"])
        for bad in (oracle(run, manifest=B), oracle(run, evidence=run), oracle(B)):
            with self.subTest(bad=bad), self.assertRaises(BridgeError):
                fixture([source()], bad)
        with self.assertRaises(BridgeError):
            fixture([source()], oracle(run), expected_oracle_sha256=B)

    def test_report_and_recipe_and_manifest_pins_fail_closed(self):
        row = source()
        bad = copy.deepcopy(row)
        bad["result"]["pins"]["candidate"] = "2"*40
        bad["run_key"] = _hash(_encode(bad["result"]["pins"]))
        for rows, opts in (([row], {"expected_report_sha256": B}),
                            ([row], {"expected_kernel_sha256": B}),
                            ([row, row], {}), ([bad], {}),
                            ([row], {"expected_manifests": {A,B}})):
            with self.subTest(opts=opts), self.assertRaises(BridgeError):
                fixture(rows, **opts)

    def test_source_mixing_and_reuse(self):
        out_a = fixture([source(A), source(B)], expected_manifests={A,B})
        out_b = fixture([source(A), source(B)], expected_manifests={A,B}, selected_manifest=B)
        run_a = flags(out_a,"1")["ESEGUITO_REAL"]["evidence_sha256"]
        run_b = flags(out_b,"1")["ESEGUITO_REAL"]["evidence_sha256"]
        self.assertNotEqual(run_a, run_b)
        self.assertEqual(run_a, flags(fixture([source(A,"REUSED")]),"1")["ESEGUITO_REAL"]["evidence_sha256"])
        bad = oracle(run_a, manifest=B)
        with self.assertRaises(BridgeError):
            fixture([source(A), source(B)], bad, expected_manifests={A,B}, selected_manifest=B)

    def test_rejected_source_does_not_assert_missing_input(self):
        out = fixture([{"manifest_sha256": A, "mode": "NOT_VERIFIED", "failure_class": "ValueError"}])
        self.assertEqual(out["source_state"], "SOURCE_NOT_VERIFIED")
        self.assertEqual(flags(out,"8")["INPUT_MISSING"]["state"], "UNKNOWN")
        self.assertEqual(out["ids_pending_independent_receipt"], [])


def unified(manifest=A, *, prematch=False, month="2025-09"):
    row = source(manifest)
    result = row["result"]
    result["source_kind"] = ("PREMATCH_CSV_DERIVED_PL10" if prematch else "LIVE_NORMALIZED_PARQUET")
    result["records_in_slice"] = 10 if prematch else result["snapshot_rows"]
    result["pins"].update(source_kind=result["source_kind"], source_month=month if prematch else None)
    if prematch:
        row["day"] = month
        result["prepared_rows"] = result.pop("snapshot_rows")
    else:
        result["formulas"]["9"] = {"state":"VERIFIED_REAL_ARITHMETIC", "evidence_mode":"EXECUTED",
                                   "run_key": O, "comparisons": 3}
    row["run_key"] = _hash(_encode(result["pins"]))
    return row


class UnifiedArchiveBridgeTests(unittest.TestCase):
    def test_prematch_has_different_identity_and_oracle_month_binding(self):
        row = unified(prematch=True)
        args = dict(expected_source_kind="PREMATCH_CSV_DERIVED_PL10", expected_source_month="2025-09")
        r = fixture([row], **args)
        pin = flags(r,"1")["ESEGUITO_REAL"]["evidence_sha256"]
        self.assertNotEqual(pin, flags(fixture([unified()]),"1")["ESEGUITO_REAL"]["evidence_sha256"])
        self.assertEqual(r["source_month"], "2025-09")
        receipt = oracle(pin)
        receipt.update(source_kind=args["expected_source_kind"], source_month=args["expected_source_month"])
        self.assertEqual(flags(fixture([row], receipt, **args),"1")["VERIFIED_REAL"]["state"],"EVIDENCE_POINTER")
        receipt["source_month"]="2025-10"
        with self.assertRaisesRegex(BridgeError, "oracle envelope"):
            fixture([row], receipt, **args)

    def test_mixed_job_wrong_month_and_outside_slice_are_rejected(self):
        args = dict(expected_source_kind="PREMATCH_CSV_DERIVED_PL10", expected_source_month="2025-09")
        a, b = unified(prematch=True), unified(B)
        for rows, opts in (
                ([a,b], args | {"expected_manifests":{A,B}}),
                ([a], args | {"expected_source_month":"2025-10"}),
                ([a], {})):
            with self.subTest(opts=opts), self.assertRaises(BridgeError):
                fixture(rows, **opts)
        fail = copy.deepcopy(a)
        fail["result"]["records_in_slice"]=2
        with self.assertRaisesRegex(BridgeError, "aggregate counts"):
            fixture([fail], **args)

    def test_id9_base_report_never_confers_scoped_receipt(self):
        r = fixture([unified()])
        # "9" is absent from the synthetic projection; no evidence asserted or fabricated.
        self.assertEqual(r["ids_pending_recipe_validation"], ["9"])
        self.assertEqual(r["register"]["receipt_state_counts"]["ESEGUITO_REAL"]["EVIDENCE_POINTER"],3)
        bad = unified()
        bad["result"]["formulas"]["9"]["run_key"]="not-a-digest"
        with self.assertRaisesRegex(BridgeError, "ID9"):
            fixture([bad])
