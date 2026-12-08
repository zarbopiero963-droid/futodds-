"""Isolated QA lifecycle fixture tests. No production config or network."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import qa_service_supervisor as qa


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.root = Path(self.work.name).resolve()
        os.chmod(self.root, 0o700)

    def pin(self, name, value):
        raw = qa.canonical(value)
        target = self.root / name
        target.write_bytes(raw)
        target.chmod(0o600)
        return str(target), hashlib.sha256(raw).hexdigest()

    def config(self, *, ready=False):
        plan, pin = self.pin("plan.json", {"scope": "ISOLATED_QA_ONLY", "worker_commit": qa.WORKER_COMMIT,
                                         "safe_to_start": ready, "master_written": False,
                                         "exclusive_writer_proven": ready})
        handover, h = self.pin("handover.json", {"schema": "fabricated-handover"})
        p, _ = self.pin("config.json", {"schema": qa.SERVICE_SCHEMA, "scope":"ISOLATED_QA_ONLY",
                                      "worker_commit": qa.WORKER_COMMIT, "plan_path":plan, "plan_sha256":pin,
                                      "handover_path":handover, "handover_sha256":h})
        return Path(p)

    def test_plan_only_is_blocked_before_any_worker_spawn(self):
        with patch.object(qa.subprocess, "Popen") as launch:
            with self.assertRaisesRegex(qa.Blocked, "QA_NO_VERIFIED_RESUME_AUTHORITY"):
                qa.gate(self.config(), owner=os.getuid())
            launch.assert_not_called()

    def test_fabricated_handover_stays_blocked_even_if_plan_claims_ready(self):
        with patch.object(qa.subprocess, "Popen") as launch:
            with self.assertRaisesRegex(qa.Blocked, "QA_HANDOVER_ADAPTER_NOT_IMPLEMENTED"):
                qa.gate(self.config(ready=True), owner=os.getuid())
            launch.assert_not_called()

    def test_modified_pinned_input_and_symlinks_are_rejected(self):
        conf = self.config(ready=True)
        (self.root / "plan.json").write_text("{}")
        with self.assertRaisesRegex(qa.Blocked, "QA_INPUT_PIN_MISMATCH"):
            qa.gate(conf, owner=os.getuid())
        link = self.root / "link"
        link.symlink_to(conf)
        with self.assertRaisesRegex(qa.Blocked, "QA_INPUT_PATH"):
            qa.gate(link, owner=os.getuid())

    def test_fixture_success_transient_and_permanent_are_distinct(self):
        with patch.object(qa, "_memory_available", return_value=65536):
            for expected, code, state in ((0, 0, "FIXTURE_COMPLETE"), (75, 75, "FIXTURE_TRANSIENT"),
                                           (78, 1, "FIXTURE_FAILED")):
                with self.subTest(state=state):
                    self.assertEqual(qa.run_fixture(self.root, .01, code), expected)
                    status = qa.show_status(self.root, 30)
                    self.assertEqual(status["state"], state)
                    self.assertEqual(status["memory_available_bytes"], 65536)
                    self.assertFalse(status["safe_to_start"])

    def test_driver_lock_contention_never_executes_second_process(self):
        with qa.Lease(self.root), patch.object(qa.subprocess, "Popen") as launch:
            with self.assertRaisesRegex(qa.Blocked, "QA_LOCAL_DRIVER_ALREADY_RUNNING"):
                qa.run_fixture(self.root, 0., 0)
            launch.assert_not_called()

    def test_initial_disk_reserve_refusal_never_executes_process(self):
        with patch.object(qa.shutil, "disk_usage", return_value=type("Disk", (), {"free": 1})()):
            with patch.object(qa.subprocess, "Popen") as launch:
                self.assertEqual(qa.run_fixture(self.root, 0., 0), 78)
                self.assertEqual(qa.show_status(self.root, 30)["state"], "BLOCKED")
                launch.assert_not_called()

    def test_status_is_redacted_stale_and_not_a_readiness_signal(self):
        day = (datetime.now(timezone.utc) - timedelta(minutes=2)).isoformat()
        self.pin("health.json", {"schema": qa.HEALTH_SCHEMA, "status": "RUNNING_FIXTURE",
                                "observed_utc": day, "free_bytes": 1000,
                                "private_path": "/synthetic-secret", "reason": "not-allowed"})
        status = qa.show_status(self.root, 30)
        self.assertTrue(status["stale"])
        self.assertFalse(status["safe_to_start"])
        self.assertNotIn("secret", json.dumps(status))
        self.assertNotIn("not-allowed", json.dumps(status))

    def test_live_fixture_sigterm_stops_child_and_releases_local_lease(self):
        script = Path(qa.__file__).resolve()
        with subprocess.Popen([sys.executable, "-I", "-B", str(script), "fixture",
                               "--state", str(self.root), "--seconds", "8"],
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, start_new_session=True,
                              env={"PATH":"/usr/bin:/bin", "LC_ALL":"C"}) as proc:
            try:
                for _ in range(60):
                    try:
                        if qa.show_status(self.root, 30)["state"] == "RUNNING_FIXTURE":
                            break
                    except FileNotFoundError:
                        pass
                    time.sleep(.025)
                else:
                    self.fail("fixture did not become observable")
                proc.send_signal(signal.SIGTERM)
                out, err = proc.communicate(timeout=5)
                self.assertEqual((proc.returncode, out, err), (0, b"", b""))
                self.assertEqual(qa.show_status(self.root, 30)["state"], "FIXTURE_STOPPED")
                with qa.Lease(self.root):
                    pass
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
