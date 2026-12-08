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
