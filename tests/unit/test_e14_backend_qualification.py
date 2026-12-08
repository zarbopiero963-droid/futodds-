from copy import deepcopy
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from e14_backend_qualification import (
    ARTIFACTS, MAX_BYTES, QualificationError, _demo, main, qualification_report
)


class TestBackendQualification(unittest.TestCase):
    def test_compare_all_backends_without_claiming_provider_certification(self):
        report = qualification_report(_demo())
        self.assertEqual(report["scope"], "SYNTHETIC_OFFLINE_ONLY")
        self.assertIs(report["provider_verified"], False)
        self.assertEqual(report["provisioning"], "DISABLED")
        backends = report["backends"]
        self.assertEqual(backends["local-cpu"]["equivalence"], "REFERENCE_FIXTURE")
        self.assertEqual(backends["colab"]["equivalence"], "EXACT_FIXTURE_MATCH")
        for backend in ("vast", "runpod"):
            self.assertEqual(backends[backend], {
                "lifecycle": "BLOCKED_ZERO_BUDGET", "equivalence": "NOT_EVALUATED"})

    def test_deterministic_no_mutation(self):
        records = _demo()
        frozen = deepcopy(records)
        self.assertEqual(qualification_report(records), qualification_report(records[::-1]))
        self.assertEqual(records, frozen)

    def test_workload_identity_and_predictions_are_separate(self):
        for field in ("dataset_sha256", "split_sha256", "config_sha256", "code_sha256",
                      "model_sha256", "predictions_sha256"):
            records = _demo()
            records[1][field] = "f" * 64
            expected = ("OUTPUT_DIGEST_MISMATCH" if field in ARTIFACTS else "WORKLOAD_MISMATCH")
            with self.subTest(field=field):
                self.assertEqual(qualification_report(records)["backends"]["colab"]["equivalence"],
                                 expected)

    def test_restore_mismatch_defeats_parity(self):
        records = _demo()
        records[1]["restored_checkpoint_sha256"] = "f" * 64
        self.assertEqual(qualification_report(records)["backends"]["colab"]["equivalence"],
                         "RESTORE_DIGEST_MISMATCH")
        records = _demo()
        records[0]["restored_checkpoint_sha256"] = "f" * 64
        self.assertEqual(qualification_report(records)["backends"]["colab"]["equivalence"],
                         "REFERENCE_UNAVAILABLE")

    def test_timeout_not_stopped_does_not_imply_cleanup(self):
        for lifecycle, expected in ((["STARTED", "TIMED_OUT"], "CLEANUP_REQUIRED_FIXTURE"),
                                    (["STARTED", "TIMED_OUT", "STOPPED"], "TIMED_OUT_STOPPED_FIXTURE")):
            records = _demo()
            records[1].update(lifecycle=lifecycle, **dict.fromkeys(ARTIFACTS))
            self.assertEqual(qualification_report(records)["backends"]["colab"],
                             {"lifecycle": expected, "equivalence": "NOT_EVALUATED"})

    def test_remote_execution_and_missing_lifecycle_are_rejected(self):
        records = _demo()
        records[2] = records[0] | {"backend": "vast"}
        with self.assertRaises(QualificationError):
            qualification_report(records)
        records = _demo()
        for sequence in (["STOPPED"], ["STARTED", "STOPPED"],
                         ["STARTED", "TIMED_OUT", "STARTED", "STOPPED"]):
            records[1]["lifecycle"] = sequence
            with self.subTest(sequence=sequence), self.assertRaises(QualificationError):
                qualification_report(records)

    def test_incomplete_cannot_claim_artifacts_or_duplicate_backend(self):
        records = _demo()
        records[3]["model_sha256"] = "a" * 64
        with self.assertRaises(QualificationError):
            qualification_report(records)
        with self.assertRaises(QualificationError):
            qualification_report([_demo()[0]] * 2)
        report = qualification_report([_demo()[1]])
        self.assertEqual(report["backends"]["local-cpu"]["lifecycle"], "NOT_REPORTED")

    def test_cli_input_and_failure_redaction(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--demo"]), 0)
        self.assertEqual(json.loads(out.getvalue()), qualification_report(_demo()))
        for body in (b" " * (MAX_BYTES + 1), b'{"a":1,"a":2}',
                     b'[{"synthetic-secret-key":"synthetic-secret-value"}]'):
            with (patch("sys.stdin", SimpleNamespace(buffer=io.BytesIO(body))),
                  redirect_stderr(io.StringIO()) as err, redirect_stdout(io.StringIO()) as out):
                self.assertEqual(main(["--stdin"]), 2)
                self.assertEqual(out.getvalue(), "")
                self.assertEqual(err.getvalue(), "Invalid offline qualification evidence.\n")


if __name__ == "__main__":
    unittest.main()
