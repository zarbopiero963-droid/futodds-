import hashlib
import json
import unittest

from e20_component_register import BridgeError, FLAGS, PACKET, project
from e20_component_slot_bridge import DIRECT, PREDICT, SCHEMA, TEST

COMMIT = "a" * 40
TREE = "b" * 40
RUN = "c" * 64
VERIFICATION = "d" * 64


def encoded(value):
    content = json.dumps(value, sort_keys=True).encode()
    return content, hashlib.sha256(content).hexdigest()


def row(ident, flag, state="EVIDENCE_POINTER", evidence=RUN, **kwargs):
    return {"id": ident, "flag": flag, "state": state, "evidence_sha256": evidence, **kwargs}


def fixture(entries, candidate=COMMIT, mutate_projection=None):
    records = [
        {"id": str(i + 1), **dict.fromkeys(DIRECT, "IMPLEMENTED"),
         "test_evidence": dict.fromkeys(TEST, "PASS_SOFTWARE"),
         "predictive_evidence": dict.fromkeys(PREDICT, "NOT_RUN")}
        for i in range(511)
    ]
    doc = {"schema": SCHEMA, "catalog_rows": 511, "selected_rows": 511,
           "selector": "all", "rows": records}
    if mutate_projection:
        mutate_projection(doc)
    source, source_pin = encoded(doc)
    packet, packet_pin = encoded({"schema": PACKET, "candidate_commit": candidate,
                                  "candidate_tree": TREE, "projection_sha256": source_pin,
                                  "entries": entries})
    return project(source, packet, expected_commit=COMMIT, expected_tree=TREE,
                   expected_projection_sha256=source_pin, expected_packet_sha256=packet_pin)


class RegisterTests(unittest.TestCase):
    def test_explicit_and_unknown_states_are_independent(self):
        report = fixture([row("1", "ESEGUITO_REAL"), row("1", "VERIFIED_REAL", evidence=VERIFICATION,
                                                       execution_sha256=RUN),
                          row("1", "FAST_PASS"), row("1", "HARD_PASS", "NOT_RUN", None),
                          row("1", "INPUT_MISSING", evidence="e" * 64)])
        self.assertEqual(len(report["rows"]), 511)
        first = report["rows"][0]["flags"]
        self.assertEqual(set(first), set(FLAGS))
        self.assertEqual(first["HARD_PASS"]["state"], "NOT_RUN")
        for label in ("ESEGUITO_REAL", "VERIFIED_REAL", "FAST_PASS", "INPUT_MISSING"):
            self.assertEqual(first[label]["state"], "EVIDENCE_POINTER")
        for label in ("IMPLEMENTATO", "CERTIFIED", "INTEGRATED"):
            self.assertEqual(first[label]["state"], "UNKNOWN")
        self.assertEqual(report["receipt_state_counts"]["FAST_PASS"]["UNKNOWN"], 510)
        self.assertEqual(report["rows"][1]["flags"]["ESEGUITO_REAL"]["state"], "UNKNOWN")
        self.assertFalse(report["independent_evidence_validated"])
        self.assertFalse(report["release_authorized"])

    def test_global_pass_and_catalog_implementation_do_not_promote(self):
        result = fixture([])
        self.assertEqual(result["rows"][0]["catalog_implementation_status"], "IMPLEMENTED")
        for flag in FLAGS:
            self.assertEqual(result["receipt_state_counts"][flag]["UNKNOWN"], 511)

    def test_certificate_and_integration_are_distinct_explicit_pointers(self):
        result = fixture([row("1", "CERTIFIED"), row("2", "INTEGRATED")])
        self.assertEqual(result["receipt_state_counts"]["CERTIFIED"]["EVIDENCE_POINTER"], 1)
        self.assertEqual(result["receipt_state_counts"]["INTEGRATED"]["EVIDENCE_POINTER"], 1)
        self.assertEqual(result["rows"][0]["flags"]["INTEGRATED"]["state"], "UNKNOWN")
        self.assertFalse(result["release_authorized"])

    def test_verified_real_requires_distinct_receipt_for_same_component_execution(self):
        verify = row("1", "VERIFIED_REAL", evidence=VERIFICATION, execution_sha256=RUN)
        for entries in ([verify], [verify, row("2", "ESEGUITO_REAL")],
                        [verify, row("1", "ESEGUITO_REAL", evidence="e" * 64)],
                        [row("1", "VERIFIED_REAL", execution_sha256=RUN), row("1", "ESEGUITO_REAL")]):
            with self.subTest(entries=entries), self.assertRaises(BridgeError):
                fixture(entries)

    def test_reject_stale_duplicate_or_unknown_evidence(self):
        with self.assertRaisesRegex(BridgeError, "candidate"):
            fixture([row("1", "FAST_PASS")], candidate="f" * 40)
        for entries in ([row("512", "FAST_PASS")], [row("1", "TOTAL_GREEN")],
                        [row("1", "FAST_PASS"), row("1", "FAST_PASS")],
                        [row("1", "HARD_PASS", "NOT_APPLICABLE", None)]):
            with self.subTest(entries=entries), self.assertRaises(BridgeError):
                fixture(entries)
        with self.assertRaisesRegex(BridgeError, "duplicate canonical"):
            fixture([], mutate_projection=lambda doc: doc["rows"][-1].update(id="1"))


if __name__ == "__main__":
    unittest.main()
