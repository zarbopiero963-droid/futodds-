"""Only disposable private synthetic processes and their own checkpoints."""
from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import unittest

from e13_history_model import train
from e13_history_checkpoint import freeze, restore
from e13_checkpoint_recovery import safe_checkpoint
from test_e13_history_model import fixture

LINEAGE={"source_sha256":"a"*64,"manifest_sha256":"b"*64}
HERE=Path(__file__).resolve().parent
CODE=sha256((HERE/"e13_history_model.py").read_bytes()).hexdigest()


class RecoveryTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="e13-isolated-test-",dir=os.getenv("E13_QA_TMPDIR"))
        self.addCleanup(self.temp.cleanup)
        self.directory=Path(self.temp.name)
        rows=fixture()
        self.report=train(rows,league="synthetic",lineage=LINEAGE,research_estimated=True)
        self.raw=freeze(self.report,rows,lineage=LINEAGE,code_sha=CODE)
        self.expected="ebfe47d843971e6f5aaef13ff6e78d85ebd677896b3a39f1deb6ab429f0abcdd"
        self.assertEqual(sha256(self.raw).hexdigest(),self.expected)
        self.pending=self.directory/(self.expected+".pending.json")
        self.final=self.directory/(self.expected+".model.json")

    def test_only_own_child_killed_after_fsynced_stage_and_cold_resumed_no_fit(self):
        stage_child="""import signal,sys
from e13_checkpoint_recovery import safe_checkpoint
def pause():
 print('PENDING_VERIFIED',flush=True)
 signal.pause()
safe_checkpoint(sys.argv[1],expected_sha=sys.argv[2],raw=sys.stdin.buffer.read(),after_pending=pause)
"""
        proc=subprocess.Popen([sys.executable,"-B","-c",stage_child,str(self.directory),self.expected],
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=HERE)
        try:
            proc.stdin.write(self.raw)
            proc.stdin.close()
            readable,_,_=select.select([proc.stdout],[],[],3)
            self.assertTrue(readable)
            self.assertEqual(proc.stdout.readline(),b"PENDING_VERIFIED\n")
            self.assertEqual(self.pending.read_bytes(),self.raw)
            self.assertFalse(self.final.exists())
            proc.kill()  # only this disposable test child
            self.assertEqual(proc.wait(timeout=3),-signal.SIGKILL)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=3)
            for stream in (proc.stdout,proc.stderr):
                stream.close()
        resumed_child="""import json,sys
from unittest.mock import patch
from e13_checkpoint_recovery import safe_checkpoint
from e13_history_checkpoint import restore
from e13_history_model import Match
r=json.load(sys.stdin)
with patch("e13_history_model.train",side_effect=AssertionError("unexpected fit")):
 raw,status=safe_checkpoint(sys.argv[1],expected_sha=sys.argv[2])
 result=restore(raw,[Match(**x) for x in r["rows"]],expected_sha=sys.argv[2],lineage=r["lineage"],code_sha=r["code"])
print(json.dumps({"state":status,"restored":result},sort_keys=True))
"""
        rows=json.dumps({"rows":[asdict(r) for r in fixture()],"lineage":LINEAGE,"code":CODE})
        def cold():
            return json.loads(subprocess.run(
                [sys.executable,"-B","-c",resumed_child,str(self.directory),self.expected],
                input=rows,text=True,cwd=HERE,capture_output=True,timeout=4,check=True).stdout)
        run=cold()
        self.assertEqual(run["state"],"RESUMED_PENDING")
        self.assertEqual(run["restored"]["forecast_sha256"],self.report["holdout"]["prediction_sha256"])
        self.assertEqual(run["restored"]["model_sha256"],self.report["model_sha256"])
        self.assertEqual(run["restored"]["forecast_count"],25)
        before=self.final.stat()
        repeated=cold()
        self.assertEqual(repeated["state"],"ALREADY_COMMITTED")
        self.assertEqual(repeated["restored"],run["restored"])
        after=self.final.stat()
        self.assertEqual((before.st_ino,before.st_mtime_ns),(after.st_ino,after.st_mtime_ns))
        self.assertEqual(self.final.read_bytes(),self.raw)

    def test_refuse_tamper_missing_resume_and_mode(self):
        with self.assertRaisesRegex(ValueError,"no complete"):
            safe_checkpoint(self.directory,expected_sha=self.expected)
        with self.assertRaisesRegex(ValueError,"pinned"):
            safe_checkpoint(self.directory,expected_sha=self.expected,raw=self.raw+b"x")
        safe_checkpoint(self.directory,expected_sha=self.expected,raw=self.raw)
        self.final.chmod(0o644)
        with self.assertRaisesRegex(ValueError,"private"):
            safe_checkpoint(self.directory,expected_sha=self.expected,raw=self.raw)
        self.final.chmod(0o600)
        self.final.write_bytes(b"tamper")
        with self.assertRaisesRegex(ValueError,"pinned"):
            safe_checkpoint(self.directory,expected_sha=self.expected,raw=self.raw)
        self.assertEqual(self.final.read_bytes(),b"tamper")


if __name__=="__main__":
    unittest.main()
