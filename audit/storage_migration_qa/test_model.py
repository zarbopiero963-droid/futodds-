import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from model import Journal, Conflict, Blocked, digest, canonical_plan

C = digest(b'candidate package')
PLAN = canonical_plan(75,C)
P = digest(PLAN)
S = digest(b'legacy archive')
O = digest(b'original')
class Migration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"journal.db"
        self.j=Journal(self.path)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self.j.close)
    def admit(self, **kw):
        return self.j.admit("legacy-1", S, O, PLAN, P,
                            **({"peak":100,"free":120,"reserve":20} | kw))
    def advance(self,n,target,**kw):
        return self.j.advance(n,target,plan_sha=P,**kw)
    def stage(self):
        return self.advance(0,"STAGED",free=120,reserve=20)
    def verify(self,**kw):
        return self.advance(1,"VERIFIED",**({"observed_original_sha":O,
            "scientific_status":"PASS","scientific_report":b"report","candidate_readback":(75,C)}|kw))
    def test_pipeline_and_replay(self):
        self.assertEqual(self.admit(),0)
        self.assertEqual(self.stage(),1)
        self.assertEqual(self.advance(0,"STAGED"),1)
        self.assertEqual(self.verify(),2)
        self.assertEqual(self.verify(),2)
        with self.assertRaises(Conflict): self.verify(scientific_report=b"changed")
        self.assertEqual(self.advance(2,"READY_LOCAL"),3)
        self.assertEqual(self.advance(2,"READY_LOCAL"),3)
        self.assertEqual(self.admit(free=0),3)
        self.assertEqual(tuple(self.j.read())[-4:],(O,digest(b"report"),75,C))
        self.assertEqual(self.j.read()["legacy_sha"],S)
    def test_admission_fail_closed(self):
        with self.assertRaises(Blocked): self.admit(free=119)
        with self.assertRaises(Blocked): self.admit(peak=True)
        with self.assertRaises(Blocked):
            self.j.admit("legacy-1",S,O,b"wrong",P,peak=100,free=100,reserve=0)
        self.assertIsNone(self.j.read())
        self.admit()
        with self.assertRaises(Conflict): self.admit(peak=101)
        with self.assertRaises(Blocked): self.advance(0,"STAGED",free=119,reserve=20)
        self.assertEqual(self.j.read()["revision"],0)
    def test_separate_proofs_and_cas(self):
        self.admit(); self.stage()
        for kw in ({"observed_original_sha":S},{"scientific_status":"BLOCKED"},{"scientific_report":b""},{"candidate_readback":None},{"candidate_readback":(74,C)},{"candidate_readback":(75,S)}):
            with self.assertRaises(Blocked): self.verify(**kw)
        with self.assertRaises(Conflict): self.advance(1,"READY_LOCAL")
        with self.assertRaises(Conflict): self.advance(0,"READY_LOCAL")
        self.assertEqual(tuple(self.j.read())[-4:],(None,None,None,None))
    def test_busy_then_resume(self):
        self.admit()
        other=Journal(self.path)
        self.addCleanup(other.close)
        other.db.execute("BEGIN IMMEDIATE")
        with self.assertRaisesRegex(sqlite3.OperationalError,"locked"): self.stage()
        self.assertEqual(self.j.read()["state"],"PLANNED")
        other.db.execute("ROLLBACK")
        self.assertEqual(self.stage(),1)
    def test_hook_exception(self):
        self.admit()
        def fail(): raise RuntimeError("failpoint")
        with self.assertRaisesRegex(RuntimeError,"failpoint"):
            self.advance(0,"STAGED",free=120,reserve=20,hook=fail)
        self.assertEqual(self.j.read()["state"],"PLANNED")
        self.assertEqual(self.stage(),1)
    def test_process_crash_and_retry(self):
        self.admit()
        child='''import os,sys
from model import Journal,digest,canonical_plan
PLAN=canonical_plan(75,digest(b"candidate package"))
j=Journal(sys.argv[1])
j.advance(0,"STAGED",plan_sha=digest(PLAN),free=120,reserve=20,
          hook=lambda:os._exit(73))
'''
        r=subprocess.run([sys.executable,"-c",child,str(self.path)],cwd=Path(__file__).parent)
        self.assertEqual(r.returncode,73)
        self.assertEqual(self.j.read()["state"],"PLANNED")
        self.assertEqual(self.stage(),1)
    def test_ready_invariants_and_canonical_plan(self):
        with self.assertRaises(Blocked): self.admit(peak=74)
        padded = PLAN + b" "
        with self.assertRaises(Blocked):
            self.j.admit("legacy-1",S,O,padded,digest(padded),peak=100,free=100,reserve=0)
        self.admit(); self.stage(); self.verify()
        with self.assertRaises(Blocked): self.verify(candidate_readback=(75,S))
        self.advance(2,"READY_LOCAL")
        self.j.db.execute("UPDATE job SET candidate_size=74")
        with self.assertRaises(Blocked): self.j.read()
        self.j.db.execute("UPDATE job SET candidate_size=75,science_proof=NULL")
        with self.assertRaises(Blocked): self.j.read()

    def test_readonly_and_tamper(self):
        self.admit()
        ro=Journal(self.path,readonly=True)
        self.addCleanup(ro.close)
        self.assertEqual(ro.read()["plan"],PLAN)
        with self.assertRaises(sqlite3.OperationalError):
            ro.advance(0,"STAGED",plan_sha=P,free=120,reserve=20)
        self.j.db.execute("UPDATE job SET plan=x'01'")
        with self.assertRaises(Blocked): ro.read()

if __name__=="__main__":
    unittest.main()
