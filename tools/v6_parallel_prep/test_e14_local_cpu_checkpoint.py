import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import e14_local_cpu_checkpoint as checkpoint


class CheckpointProcessTests(unittest.TestCase):
    def execute(self, directory, role, *args):
        return subprocess.run([sys.executable, "-B", checkpoint.__file__, role,
                               "--directory", directory, *args],
                              capture_output=True, timeout=16, check=False)

    def test_no_overwrite_and_independent_restore(self):
        with tempfile.TemporaryDirectory() as root:
            fit = self.execute(root, "fit", "--measure")
            self.assertEqual(fit.returncode, 0, fit.stderr)
            expected = json.loads(fit.stdout)
            self.assertEqual(expected["fit_processes"], 1)
            self.assertEqual([x["phase"] for x in json.loads(fit.stderr)["phases"]], ["fit"])
            before = (Path(root)/checkpoint.NAME).read_bytes()
            self.assertEqual(self.execute(root, "fit").returncode, 2)
            result = self.execute(root, "restore", "--expected-sha", expected["checkpoint_sha256"],
                                  "--measure")
            self.assertEqual(result.returncode, 0, result.stderr)
            seen = json.loads(result.stdout)
            for k, v in expected.items():
                if k not in ("role", "fit_processes"):
                    self.assertEqual(seen[k], v)
            self.assertEqual(seen["fit_processes"], 0)
            self.assertEqual([x["phase"] for x in json.loads(result.stderr)["phases"]], ["restore"])
            self.assertEqual((Path(root)/checkpoint.NAME).read_bytes(), before)

    def test_concurrent_fit_refused_without_checkpoint(self):
        with tempfile.TemporaryDirectory() as root:
            directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
            try:
                fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
                result = self.execute(root, "fit", "--measure")
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertEqual(list(Path(root).iterdir()), [])
            finally:
                os.close(directory)

    def fail_fit(self, directory, stage):
        script = """
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import e14_local_cpu_checkpoint as cp
publish = cp._publish_name
def interrupted(fd, destination, raw):
    if sys.argv[3] == "before_intent":
        os._exit(91)
    publish(fd, destination, raw)
    if ((sys.argv[3] == "after_intent" and destination == cp.INTENT)
            or (sys.argv[3] == "after_checkpoint" and destination == cp.NAME)):
        os._exit(91)
cp._publish_name = interrupted
cp.run(sys.argv[2], role="fit", root=Path(cp.__file__).resolve().parents[2])
"""
        return subprocess.run([sys.executable, "-B", "-c", script,
                               str(Path(checkpoint.__file__).parent), directory, stage],
                              capture_output=True, timeout=16, check=False)

    def test_interruption_before_durable_intent_allows_fit(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(self.fail_fit(root, "before_intent").returncode, 91)
            self.assertEqual(list(Path(root).iterdir()), [])
            self.assertEqual(self.execute(root, "recover").returncode, 2)
            result = self.execute(root, "fit")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["fit_processes"], 1)

    def test_recover_after_durable_intent_or_checkpoint_without_refitting(self):
        for stage in ("after_intent", "after_checkpoint"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as root:
                original = self.fail_fit(root, stage)
                self.assertEqual(original.returncode, 91, original.stderr)
                self.assertEqual(original.stdout, b"")
                intent = Path(root) / checkpoint.INTENT
                expected = json.loads(intent.read_bytes())["checkpoint_sha256"]
                path = Path(root) / checkpoint.NAME
                self.assertEqual(path.exists(), stage == "after_checkpoint")
                original_inode = path.stat().st_ino if path.exists() else None
                self.assertEqual(self.execute(root, "fit").returncode, 2)
                recovered = self.execute(root, "recover")
                self.assertEqual(recovered.returncode, 0, recovered.stderr)
                seen = json.loads(recovered.stdout)
                self.assertEqual(seen["fit_processes"], 0)
                self.assertEqual(seen["checkpoint_sha256"], expected)
                if original_inode is not None:
                    self.assertEqual(path.stat().st_ino, original_inode)
                restored = self.execute(root, "restore", "--expected-sha", expected)
                self.assertEqual(restored.returncode, 0, restored.stderr)
                self.assertEqual(json.loads(restored.stdout)["predictions_sha256"],
                                 seen["predictions_sha256"])

    def test_untrusted_or_conflicting_intent_fails_closed(self):
        for corrupt in ("intent-body", "checkpoint"):
            with self.subTest(corrupt=corrupt), tempfile.TemporaryDirectory() as root:
                killed = self.fail_fit(root, "after_intent")
                self.assertEqual(killed.returncode, 91, killed.stderr)
                path = Path(root) / checkpoint.NAME
                intent = Path(root) / checkpoint.INTENT
                if corrupt == "intent-body":
                    entry = json.loads(intent.read_bytes())
                    entry["checkpoint"]["model"]["inv_t"] = 1.0
                    intent.write_bytes(checkpoint.cpu._json(entry))
                else:
                    path.write_bytes(b"{}")
                    path.chmod(0o600)
                before = intent.read_bytes()
                self.assertEqual(self.execute(root, "recover").returncode, 2)
                self.assertEqual(self.execute(root, "fit").returncode, 2)
                self.assertEqual(intent.read_bytes(), before)
                if corrupt == "intent-body":
                    self.assertFalse(path.exists())
                else:
                    self.assertEqual(path.read_bytes(), b"{}")

    def test_recover_can_require_independently_pinned_digest(self):
        with tempfile.TemporaryDirectory() as root:
            killed = self.fail_fit(root, "after_intent")
            self.assertEqual(killed.returncode, 91, killed.stderr)
            intent = Path(root) / checkpoint.INTENT
            before = intent.read_bytes()
            expected = json.loads(before)["checkpoint_sha256"]
            final = Path(root) / checkpoint.NAME
            for pin in ("x", "0" * 64):
                denied = self.execute(root, "recover", "--expected-sha", pin)
                self.assertEqual(denied.returncode, 2)
                self.assertEqual(denied.stdout, b"")
                self.assertEqual(intent.read_bytes(), before)
                self.assertFalse(final.exists())
            recovered = self.execute(root, "recover", "--expected-sha", expected)
            self.assertEqual(recovered.returncode, 0, recovered.stderr)
            result = json.loads(recovered.stdout)
            self.assertEqual(result["fit_processes"], 0)
            self.assertEqual(result["checkpoint_sha256"], expected)
            self.assertEqual(checkpoint.cpu._sha(final.read_bytes()), expected)
            self.assertEqual(intent.read_bytes(), before)

    def test_restore_refuses_unpinned_or_tampered_checkpoint(self):
        with tempfile.TemporaryDirectory() as root:
            fit = self.execute(root, "fit")
            self.assertEqual(fit.returncode, 0, fit.stderr)
            expected = json.loads(fit.stdout)["checkpoint_sha256"]
            self.assertEqual(self.execute(root, "restore").returncode, 2)
            path = Path(root)/checkpoint.NAME
            path.write_bytes(path.read_bytes()+b" ")
            self.assertEqual(self.execute(root, "restore", "--expected-sha", expected).returncode, 2)
            self.assertEqual(self.execute(root, "fit").returncode, 2)
