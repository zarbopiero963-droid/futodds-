from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from e13_cpu_queue import Job, run_queue
from e13_point_in_time import SCHEMA


def job(name, mode="observed"):
    common = dict(schema=SCHEMA, mode=mode, source_namespace="test.feed:v1",
                  canonical_namespace="test.canonical:v1")
    fixture = dict(source_id="src:" + name, fixture="event:" + name, home="t:1",
                   away="t:2", competition="l:1", season="s:1",
                   kickoff="2025-01-02T18:00:00Z", cutoff="2025-01-02T17:59:00Z")
    raw = json.dumps(dict(common, fixtures=[fixture])).encode()
    dp = sha256(raw).hexdigest()
    changes = []
    basis = "authenticated_capture" if mode == "observed" else "explicit_proxy"
    for field, stamp in (("form", "2025-01-02T17:50:00Z"),
                         ("final_result", "2025-01-02T20:00:00Z")):
        changes.append(dict(capture_id="obs:" + field, fixture=fixture["fixture"], field=field,
                            source_sha256="b"*64, source_ordinal=len(changes),
                            observed_at=stamp, basis=basis))
    evidence = json.dumps(dict(common, observations=changes, dataset_sha256=dp)).encode()
    return Job(name, raw, evidence, dp, sha256(evidence).hexdigest(),
               common["source_namespace"], common["canonical_namespace"], ("form",), mode)


class TestCPUQueue(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.calls = []
        self.jobs = (job("job-b"), job("job-a"))

    def runq(self, jobs=None, **kw):
        def cpu(j):
            self.calls.append(j.name)
            return j.name.encode()
        defaults = dict(runner_sha256="c"*64, run_cpu=cpu)
        return run_queue(self.temp.name, self.jobs if jobs is None else jobs, **(defaults | kw))

    def test_order_and_only_unfinished_replayed(self):
        self.assertEqual(self.runq()["done"], 1)
        self.assertEqual(self.runq(self.jobs[::-1])["done"], 2)
        self.assertEqual(self.runq()["newly_committed"], ())
        self.assertEqual(self.calls, ["job-a", "job-b"])

    def test_interrupted_job_retried_but_prior_never_runs(self):
        self.runq()
        with self.assertRaises(RuntimeError):
            self.runq(run_cpu=lambda j: (_ for _ in ()).throw(RuntimeError("interrupted")))
        self.assertEqual(self.runq()["done"], 2)
        self.assertEqual(self.calls, ["job-a", "job-b"])

    def test_reject_entire_bundle_before_execution_and_state(self):
        bad = replace(self.jobs[0], receipt_sha256="a"*64)
        with self.assertRaisesRegex(ValueError, "SHA mismatch"):
            self.runq((self.jobs[1], bad))
        self.assertEqual(self.calls, [])
        self.assertEqual(list(Path(self.temp.name).iterdir()), [])

    def test_namespace_rejected(self):
        with self.assertRaisesRegex(ValueError, "namespace"):
            self.runq((replace(self.jobs[0], canonical_namespace="untrusted"),))

    def test_research_is_separate_and_opt_in(self):
        j = job("proxy", "estimated_replay")
        with self.assertRaisesRegex(ValueError, "research job blocked"):
            self.runq((j,))
        self.assertEqual(self.runq((j,), allow_research=True)["done"], 1)

    def test_reject_worklist_or_code_substitution(self):
        self.runq()
        with self.assertRaisesRegex(ValueError, "worklist binding"):
            self.runq(runner_sha256="d"*64)
        with self.assertRaisesRegex(ValueError, "worklist binding"):
            self.runq(self.jobs[:1])

    def test_fail_closed_corrupted_completed_result(self):
        self.runq()
        with sqlite3.connect(Path(self.temp.name) / "queue.sqlite3") as c:
            c.execute("UPDATE done SET result = ?", (b"tamper",))
        with self.assertRaisesRegex(ValueError, "invalid completed checkpoint"):
            self.runq()

    def test_concurrent_queue_is_refused(self):
        def attempt(j):
            with self.assertRaisesRegex(ValueError, "already running"):
                self.runq()
            return b"isolated"
        self.assertEqual(self.runq(run_cpu=attempt)["done"], 1)
