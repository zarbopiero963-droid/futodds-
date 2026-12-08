import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from e13_cpu_queue_smoke import run_synthetic_cpu


class CpuQueueSmoke(unittest.TestCase):
    def execute(self, root, *args):
        path = Path(__file__).with_name("e13_cpu_queue_smoke.py")
        return subprocess.run([sys.executable, "-B", str(path), "--directory", root, *args],
                              capture_output=True, text=True, timeout=10)

    def test_independent_process_resume_matches_clean_run(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as clean:
            reports = []
            for folder, limit in ((root, "1"), (root, "1"), (root, "1"), (clean, "2")):
                p = self.execute(folder, "--max-jobs", limit)
                self.assertEqual(p.returncode, 0, p.stderr)
                reports.append(json.loads(p.stdout))
            self.assertEqual([x["done"] for x in reports], [1, 2, 2, 2])
            self.assertFalse(reports[2]["newly_committed"])
            self.assertEqual(reports[0]["newly_committed"]+reports[1]["newly_committed"],
                             reports[3]["newly_committed"])
            self.assertEqual(len({x["worklist_sha256"] for x in reports}), 1)
            with sqlite3.connect(Path(root)/"queue.sqlite3") as c:
                rows = [json.loads(row[0]) for row in c.execute("SELECT result FROM done ORDER BY seq")]
            self.assertTrue(all(x["fit_rows"] > 0 and x["synthetic_evaluation_rows"] > 0
                                and not x["certification"] for x in rows))
            self.assertNotEqual(rows[0]["model_sha256"], rows[1]["model_sha256"])

    def test_cli_will_not_accept_real_data_path(self):
        with tempfile.TemporaryDirectory() as root:
            result = self.execute(root, "--dataset", "/nonexistent")
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list(Path(root).iterdir()), [])

    def test_preflight_only_does_not_fit(self):
        with tempfile.TemporaryDirectory() as root:
            out = run_synthetic_cpu(root, max_jobs=0)
            self.assertEqual(out["done"], 0)
            self.assertEqual(out["total"], 2)
