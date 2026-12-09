from contextlib import redirect_stdout, redirect_stderr
import io
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from e20_audit_crosswalk import CrosswalkError, demo, main, plan_digest, reconcile


class TestAuditCrosswalk(unittest.TestCase):
    def test_demo_can_never_claim_release_or_verified_review(self):
        plan, audit, pins = demo()
        result = reconcile(plan, audit, **pins)
        self.assertEqual(result["open_gates"], ["INDEPENDENT_REVIEW"])
        self.assertEqual(result["publication_gate"], "E21_REQUIRED")
        self.assertFalse(result["independent_review_verified"])
        self.assertFalse(result["artifact_bytes_verified"])
        self.assertFalse(result["release_authorized"])

    def test_crosswalk_independent_of_entry_order(self):
        plan, audit, pins = demo()
        actual = reconcile(plan, audit, **pins)
        audit["entries"].reverse()
        self.assertEqual(reconcile(plan, audit, **pins), actual)

    def test_stale_commit_even_with_same_tree_is_rejected(self):
        plan, audit, pins = demo()
        audit["entries"][0]["candidate_commit"] = "d" * 40
        with self.assertRaisesRegex(CrosswalkError, "stale"):
            reconcile(plan, audit, **pins)

    def test_wrong_tree_even_with_same_commit_is_rejected(self):
        plan, audit, pins = demo()
        audit["entries"][0]["candidate_tree"] = "d" * 40
        with self.assertRaisesRegex(CrosswalkError, "stale"):
            reconcile(plan, audit, **pins)
        plan, audit, pins = demo()
        audit["candidate_tree"] = "d" * 40
        with self.assertRaisesRegex(CrosswalkError, "candidate identity"):
            reconcile(plan, audit, **pins)

    def test_criteria_cannot_be_substituted(self):
        plan, audit, pins = demo()
        plan["gate_criteria"]["FAST"] = "d" * 64
        with self.assertRaisesRegex(CrosswalkError, "plan pin"):
            reconcile(plan, audit, **pins)
        pins["expected_plan_sha256"] = plan_digest(plan)
        with self.assertRaisesRegex(CrosswalkError, "wrong criterion"):
            reconcile(plan, audit, **pins)

    def test_wrong_artifact_is_rejected(self):
        plan, audit, pins = demo()
        audit["artifact_sha256"] = "d" * 64
        with self.assertRaisesRegex(CrosswalkError, "artifact"):
            reconcile(plan, audit, **pins)

    def test_missing_and_finding_are_distinct_open_gates(self):
        plan, audit, pins = demo()
        audit["entries"] = [r for r in audit["entries"] if r["gate"] != "HARD"]
        fast = next(r for r in audit["entries"] if r["gate"] == "FAST")
        fast["synthetic_outcome"] = "FIXTURE_FINDING"
        result = reconcile(plan, audit, **pins)
        self.assertEqual(result["open_gates"], ["FAST", "HARD", "INDEPENDENT_REVIEW"])
        self.assertEqual(result["gate_statuses"]["HARD"], "NOT_REPORTED")

    def test_duplicate_gate_or_receipt_is_not_credited(self):
        plan, audit, pins = demo()
        audit["entries"][0] = audit["entries"][1]
        with self.assertRaisesRegex(CrosswalkError, "duplicate gate"):
            reconcile(plan, audit, **pins)
        plan, audit, pins = demo()
        audit["entries"][0]["evidence_sha256"] = audit["entries"][1]["evidence_sha256"]
        with self.assertRaisesRegex(CrosswalkError, "reused evidence"):
            reconcile(plan, audit, **pins)

    def test_real_attestations_are_out_of_scope(self):
        plan, audit, pins = demo()
        audit["entries"][0]["synthetic_outcome"] = "PASS"
        with self.assertRaisesRegex(CrosswalkError, "synthetic outcomes"):
            reconcile(plan, audit, **pins)

    def test_cli_stdin_takes_external_expected_pins(self):
        plan, audit, pins = demo()
        body = json.dumps({"plan": plan, "audit": audit}).encode()
        args = ["--stdin", *[argument for k, v in pins.items()
                            for argument in ("--" + k.replace("_", "-"), v)]]
        with (patch("sys.stdin", SimpleNamespace(buffer=io.BytesIO(body))),
              redirect_stdout(io.StringIO()) as out):
            self.assertEqual(main(args), 0)
        self.assertEqual(json.loads(out.getvalue()), reconcile(plan, audit, **pins))
        duplicated = b'{"a":"synthetic-private","a":"synthetic-secret"}'
        with (patch("sys.stdin", SimpleNamespace(buffer=io.BytesIO(duplicated))),
              redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err):
            self.assertEqual(main(args), 2)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue(), "Invalid offline audit crosswalk.\n")


if __name__ == "__main__":
    unittest.main()
