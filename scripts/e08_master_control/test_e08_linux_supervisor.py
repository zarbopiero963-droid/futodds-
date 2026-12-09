from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

HERE=Path(__file__).resolve().parent


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


class Supervisor(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory=Path(temporary.name)
        self.root=self.directory/"root"
        self.root.mkdir()
        self.state=self.directory/"state"
        self.state.mkdir(mode=0o700)
        self.testfile=self.root/"tests"/"test_min.py"
        self.testfile.parent.mkdir()
        src=self.root/"src"/"futodds"
        src.mkdir(parents=True)
        (src/"__init__.py").write_bytes(b"")
        (self.root/"pyproject.toml").write_text("[tool.pytest.ini_options]\nmarkers = ['real_data: no', 'full: no']\n")
        (self.root/"requirements.lock").write_text("# synthetic test only\n")
        self.candidate="1"*40

    def argv(self,test_source):
        self.testfile.write_text(test_source)
        plan=self.directory/"plan.json"
        plan.write_text(json.dumps({"candidate":self.candidate,"input_sha256":{
            str(p.relative_to(self.root)):sha(p) for p in self.root.rglob("*") if p.is_file()},
            "jobs":[{"name":"synthetic","selectors":["tests/test_min.py::test_case"]}]}))
        return [sys.executable,"-B",str(HERE/"e08_linux_supervisor.py"),"--root",str(self.root),
                "--state",str(self.state),"--plan",str(plan),"--plan-sha256",sha(plan),
                "--runner-sha256",sha(HERE/"e08_offline_gate_runner.py"),
                "--batch-sha256",sha(HERE/"run_math_batch.py"),
                "--certificate-sha256",sha(HERE/"evaluate_component_certificate.py"),
                "--heartbeat","1","--backoff","1"]

    def invoke(self,cmd,rc=0):
        proc=subprocess.run(cmd,capture_output=True,timeout=25)
        self.assertEqual(proc.returncode,rc,proc.stderr)
        return json.loads(proc.stdout)

    def test_exact_runner_checkpoint_then_noop_and_tamper(self):
        cmd=self.argv("def test_case(): assert 1+1==2\n")
        self.assertEqual(self.invoke(cmd)["state"],"OFFLINE_NAMED_RUN_COMPLETE")
        before=(self.state/"offline-gate-receipts.sqlite").read_bytes()
        self.assertEqual(self.invoke(cmd)["state"],"REUSED_VERIFIED_OFFLINE_RECEIPTS")
        self.assertEqual((self.state/"offline-gate-receipts.sqlite").read_bytes(),before)
        self.testfile.write_text("def test_case(): assert False\n")
        self.assertEqual(self.invoke(cmd,2)["state"],"INVALID_OR_NOT_VERIFIED")

    def test_real_supervisor_sigkill_does_not_duplicate_its_runner(self):
        count=self.directory/"counts"
        release=self.directory/"release"
        cmd=self.argv("from pathlib import Path\nimport time\ndef test_case():\n"
            f"    with Path({str(count)!r}).open('a') as f: f.write('run\\n')\n"
            f"    while not Path({str(release)!r}).exists(): time.sleep(.025)\n")
        child=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            expiry=time.monotonic()+8
            while not count.exists() and child.poll() is None and time.monotonic()<expiry:time.sleep(.02)
            self.assertTrue(count.is_file())
            pulse=json.loads((self.state/"supervisor-heartbeat.json").read_text())
            self.assertEqual(pulse["status"],"RUNNING")
            child.kill();child.wait(timeout=4)
            self.assertEqual(self.invoke(cmd,75)["state"],"BUSY_NO_DUPLICATE")
        finally:
            release.touch()
            if child.poll() is None:child.kill()
            child.wait(timeout=3)
        expiry=time.monotonic()+8
        while True:
            result=subprocess.run(cmd,capture_output=True,timeout=15)
            if result.returncode!=75 or time.monotonic()>=expiry:break
            time.sleep(.02)
        self.assertEqual(result.returncode,0,result.stdout)
        self.assertEqual(json.loads(result.stdout)["attempts"],2)
        self.assertEqual(count.read_text(),"run\n")

    def test_named_scientific_failure_not_retried(self):
        cmd=self.argv("def test_case(): assert False\n")
        self.assertEqual(self.invoke(cmd,2)["reason"],"SCIENTIFIC_TEST_NOT_ALL_PASSED")
        self.assertEqual(self.invoke(cmd,2)["attempts"],1)

    def test_deadline_and_durable_retry_budget(self):
        cmd=self.argv("import time\ndef test_case(): time.sleep(20)\n")
        cmd.extend(["--timeout","1","--attempts","2"])
        self.assertEqual(self.invoke(cmd,2)["state"],"EXHAUSTED")
        self.assertEqual(self.invoke(cmd,2)["attempts"],2)
        db=self.state/"supervisor-checkpoint.sqlite"
        with sqlite3.connect(db) as c:
            self.assertEqual(c.execute("select state from events order by seq").fetchall(),
                             [(x,) for x in ["RUNNING","RETRY","RUNNING","RETRY","EXHAUSTED"]])


if __name__=="__main__":
    unittest.main()
