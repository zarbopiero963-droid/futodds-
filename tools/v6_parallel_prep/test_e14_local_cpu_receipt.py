"""Synthetic fixtures exercising the actual local CPU child processes only."""
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import unittest

import e14_local_cpu_receipt as cpu

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(platform.system() == "Linux", "Linux resource gate")
class LocalCPUReceiptTests(unittest.TestCase):
    def test_authentic_process_receipt_is_not_provider_evidence(self):
        r = cpu.qualify_local_cpu(ROOT)
        actual = r["receipt"]
        self.assertEqual(r["execution"], "LOCAL_CPU_SUBPROCESSES")
        self.assertEqual(r["input_scope"], "SYNTHETIC_OFFLINE_ONLY")
        self.assertEqual((r["fit_processes"], r["restore_processes"], r["predictions"]), (1, 1, 2))
        self.assertTrue(r["bad_digest_refused"])
        self.assertEqual(actual["checkpoint_sha256"], actual["restored_checkpoint_sha256"])
        self.assertEqual(r["report"]["backends"]["local-cpu"]["equivalence"], "REFERENCE_FIXTURE")
        for backend in ("colab", "vast", "runpod"):
            self.assertEqual(r["report"]["backends"][backend]["lifecycle"], "NOT_REPORTED")
        self.assertFalse(r["report"]["provider_verified"])

    def test_recomputed_digest_does_not_override_config_or_code_pin(self):
        code = Path(cpu.__file__).read_bytes()
        pin = hashlib.sha256(code).hexdigest()
        first = cpu._launch(ROOT, code.decode(), "fit", pin)
        for field in ("config_sha256", "code_sha256", "split_sha256"):
            with self.subTest(field=field):
                cp = {**first["checkpoint"],
                      "workload": {**first["checkpoint"]["workload"], field: "9" * 64}}
                request = cpu._json({"checkpoint": cp,
                                     "expected_sha256": hashlib.sha256(cpu._json(cp)).hexdigest()})
                with self.assertRaisesRegex(ValueError, "subprocess refused"):
                    cpu._launch(ROOT, code.decode(), "restore", pin, request)

    def test_canonical_json_and_size_gates(self):
        for raw in (b"", b" ", b'{"a":1,"a":2}', b'{"a":NaN}', b" " * (cpu.MAX_BYTES + 1)):
            with self.subTest(raw=raw[:12]), self.assertRaises(ValueError):
                cpu._decode(raw)

    def test_opt_in_metrics_are_separate_and_scientific_stdout_is_identical(self):
        cmd = [sys.executable, "-B", str(Path(cpu.__file__)), "--root", str(ROOT)]
        plain = subprocess.run(cmd, capture_output=True, check=True, timeout=15)
        measured = subprocess.run([*cmd, "--measure"], capture_output=True, check=True, timeout=15)
        self.assertEqual(plain.stderr, b"")
        self.assertEqual(measured.stdout, plain.stdout)
        side = json.loads(measured.stderr)
        self.assertEqual(side["schema"], "e14.local-cpu.measurement.v1")
        self.assertEqual(side["scope"], "SYNTHETIC_OFFLINE_ONLY")
        self.assertEqual(side["runner_sha256"], json.loads(plain.stdout)["runner_sha256"])
        self.assertEqual(side["rss_scope"], "LINUX_RUSAGE_CHILDREN_LARGEST_CHILD_NOT_PER_PHASE")
        self.assertGreater(side["largest_reaped_child_rss_kib"], 0)
        self.assertEqual([(r["phase"], r["outcome"]) for r in side["phases"]],
                         [("fit", "COMPLETED"), ("restore", "COMPLETED"),
                          ("bad_digest_restore", "DIGEST_REJECTED")])
        for r in side["phases"]:
            self.assertGreater(r["wall_ns"], 0)
            self.assertGreaterEqual(r["child_cpu_ns"], 0)

    def test_actual_runner_influences_workload_pin(self):
        self.assertNotEqual(cpu._workload("a"*64)["code_sha256"],
                            cpu._workload("b"*64)["code_sha256"])


if __name__ == "__main__":
    unittest.main()
