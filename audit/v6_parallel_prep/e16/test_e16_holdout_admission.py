from contextlib import redirect_stdout, redirect_stderr
import io
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from e16_holdout_admission import AdmissionError, admit, demo, main, registration_digest


def checked(payload):
    return admit(payload, expected_registration_sha256=registration_digest(payload["registration"]))


class TestHoldoutAdmission(unittest.TestCase):
    def test_exact_matched_fixture_has_no_certification(self):
        report = checked(demo())
        self.assertEqual(report["matched_pairs"], 1)
        self.assertEqual(report["baseline_kind"], "SCIENTIFIC_FIXTURE")
        self.assertFalse(report["promotion_authorized"])
        self.assertFalse(report["oos_certified"])

    def test_freeze_changes_cannot_reuse_pin(self):
        payload = demo()
        pin = registration_digest(payload["registration"])
        payload["registration"]["frozen_utc"] = "2025-01-01T22:01:00Z"
        with self.assertRaisesRegex(AdmissionError, "pin mismatch"):
            admit(payload, expected_registration_sha256=pin)

    def test_matched_comparator_defines_common_external_keys(self):
        for key, value in (("match_ref", "SYNTHETIC-002"), ("league", "SYNTHETIC-OTHER"),
                           ("market", "btts_ft"), ("cutoff_utc", "2025-01-03T14:58:00Z")):
            payload = demo()
            payload["baseline"][0][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(AdmissionError, "unmatched"):
                checked(payload)

    def test_wrong_semantics_and_baseline_method(self):
        for field, value in (("baseline_kind", "BOOKMAKER_FIXTURE"),
                             ("source_sha256", "d" * 64), ("settlement_sha256", "e" * 64)):
            payload = demo()
            payload["baseline"][0][field] = value
            with self.subTest(field=field), self.assertRaises(AdmissionError):
                checked(payload)

    def test_shared_cutoff_and_pre_selection_are_distinct(self):
        payload = demo()
        payload["baseline"][0]["available_utc"] = "2025-01-03T14:59:01Z"
        with self.assertRaisesRegex(AdmissionError, "after shared cutoff"):
            checked(payload)
        payload = demo()
        payload["candidate"][0]["fit_data_max_utc"] = "2025-01-01T22:00:01Z"
        with self.assertRaisesRegex(AdmissionError, "frozen training"):
            checked(payload)

    def test_overlapping_selection_and_holdout_boundary(self):
        payload = demo()
        payload["registration"]["frozen_utc"] = payload["registration"]["holdout_start_utc"]
        with self.assertRaisesRegex(AdmissionError, "frozen selection"):
            checked(payload)
        payload = demo()
        payload["registration"]["holdout_end_utc"] = payload["registration"]["cohort"][0]["cutoff_utc"]
        with self.assertRaisesRegex(AdmissionError, "outside holdout"):
            checked(payload)

    def test_requires_full_cohort_and_yields_no_subset_score(self):
        payload = demo()
        payload["baseline"] = []
        with self.assertRaisesRegex(AdmissionError, "incomplete"):
            checked(payload)
        payload = demo()
        new = payload["registration"]["cohort"][0] | {"cutoff_utc": "2025-01-03T14:58:00Z"}
        payload["registration"]["cohort"].append(new)
        with self.assertRaisesRegex(AdmissionError, "one cutoff"):
            checked(payload)

    def test_real_identifiers_not_admitted(self):
        payload = demo()
        payload["registration"]["cohort"][0]["match_ref"] = "NOT-A-FIXTURE"
        with self.assertRaisesRegex(AdmissionError, "synthetic identifier"):
            checked(payload)

    def test_cli_and_invalid_input_redaction(self):
        payload = demo()
        pin = registration_digest(payload["registration"])
        with (patch("sys.stdin", SimpleNamespace(buffer=io.BytesIO(json.dumps(payload).encode()))),
              redirect_stdout(io.StringIO()) as out):
            self.assertEqual(main(["--stdin-registration-sha256", pin]), 0)
        self.assertEqual(json.loads(out.getvalue()), checked(payload))
        raw = b'{"a":"synthetic-secret","a":"synthetic-secret"}'
        with (patch("sys.stdin", SimpleNamespace(buffer=io.BytesIO(raw))),
              redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err):
            self.assertEqual(main(["--stdin-registration-sha256", pin]), 2)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(err.getvalue(), "Invalid offline holdout evidence.\n")


if __name__ == "__main__":
    unittest.main()
