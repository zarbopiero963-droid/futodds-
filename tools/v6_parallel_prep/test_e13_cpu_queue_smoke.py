import json
import selectors
import signal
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

    def test_sigkill_after_second_fit_before_commit(self):
        # A child-only barrier: no worker/CLI production fault-injection flag.
        harness = """
import signal
import sys
import e13_cpu_queue_smoke as worker
real_train = worker.e13_history_model.train
calls = []
def controlled_train(rows, **kwargs):
    report = real_train(rows, **kwargs)
    calls.append(rows[0].league)
    if len(calls) == 2:
        print("SECOND_FIT_COMPLETE", flush=True)
        signal.pause()
    return report
worker.e13_history_model.train = controlled_train
worker.run_synthetic_cpu(sys.argv[1], max_jobs=2)
"""
        cwd = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as clean:
            with subprocess.Popen([sys.executable, "-B", "-c", harness, root],
                                  cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True) as child:
                try:
                    with selectors.DefaultSelector() as selector:
                        selector.register(child.stdout, selectors.EVENT_READ)
                        self.assertTrue(selector.select(timeout=10), "child barrier not reached")
                    self.assertEqual(child.stdout.readline().strip(), "SECOND_FIT_COMPLETE")
                finally:
                    if child.poll() is None:
                        child.kill()
                    child.communicate(timeout=10)
                self.assertEqual(child.returncode, -signal.SIGKILL)

            def saved(directory):
                with sqlite3.connect(Path(directory)/"queue.sqlite3") as c:
                    return c.execute("SELECT seq,name,result,sha FROM done ORDER BY seq").fetchall()

            first = saved(root)
            self.assertEqual([(i, name) for i, name, *_ in first], [(0, "synthetic-13")])
            resume_guard = """
import sys
import e13_cpu_queue_smoke as worker
real_train = worker.e13_history_model.train
calls = []
def checked_train(rows, **kwargs):
    if rows[0].league != "synthetic:29" or calls:
        raise AssertionError("a committed or repeated cohort was fitted")
    calls.append(rows[0].league)
    return real_train(rows, **kwargs)
worker.e13_history_model.train = checked_train
sys.argv[1:] = ["--directory", sys.argv[1], "--max-jobs", "1"]
worker.main()
assert calls == ["synthetic:29"]
"""
            resumed = subprocess.run([sys.executable, "-B", "-c", resume_guard, root],
                                     cwd=cwd, capture_output=True, text=True, timeout=10)
            fresh = self.execute(clean, "--max-jobs", "2")
            self.assertEqual(resumed.returncode, 0, resumed.stderr)
            self.assertEqual(fresh.returncode, 0, fresh.stderr)
            self.assertEqual([x[0] for x in json.loads(resumed.stdout)["newly_committed"]],
                             ["synthetic-29"])
            self.assertEqual(saved(root)[:1], first)
            self.assertEqual(saved(root), saved(clean))
            again = self.execute(root)
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertFalse(json.loads(again.stdout)["newly_committed"])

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
