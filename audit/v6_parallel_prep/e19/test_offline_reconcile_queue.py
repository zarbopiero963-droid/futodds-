from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from offline_reconcile_queue import Queue, synthetic


class QueueTest(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.path=Path(t.name)/"queue.sqlite"

    def test_duplicates_versions_and_identity_quarantine(self):
        q=Queue(self.path,cap=4)
        one,status,new=q.enqueue(synthetic())
        self.assertEqual((status,new),("PENDING",True))
        self.assertEqual(q.enqueue(synthetic()),(one,"PENDING",False))
        v2,_,_=q.enqueue(synthetic(version="v2"))
        self.assertNotEqual(one,v2)
        with self.assertRaises(ValueError):
            q.enqueue(synthetic(candidates=["SYNTHETIC_2"]))
        for n,candidates in ((2,[]),(3,["SYNTHETIC_A","SYNTHETIC_B"]),
                             (4,["SYNTHETIC_A","SYNTHETIC_A"])):
            key,status,new=q.enqueue(synthetic(n,candidates=candidates))
            self.assertEqual(status,"QUARANTINED_AMBIGUOUS_IDENTITY")
            self.assertEqual(q.reserve(key,10),(status,None))
        self.assertEqual(q.tick(10)["completed"],2)
        self.assertEqual(q.tick(11)["completed"],0)
        with sqlite3.connect(self.path) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM receipts").fetchone(),(2,))
            with self.assertRaises(sqlite3.IntegrityError):
                c.execute("DELETE FROM journal")
        with self.assertRaises(ValueError):
            Queue(self.path,cap=2)

    def test_transient_exhaustion_and_global_throttle(self):
        q=Queue(self.path,cap=4,window=20,lease=5)
        k,_,_=q.enqueue(synthetic())
        other,_,_=q.enqueue(synthetic(2))
        _,token=q.reserve(k,10)
        q.complete(k,token,10,"THROTTLED",delay=3)
        self.assertEqual(q.reserve(other,11),("DEFERRED",13))
        _,token=q.reserve(k,13)
        q.complete(k,token,13,"TRANSIENT",delay=1)
        self.assertEqual(q.reserve(k,16),("DEFERRED",17))
        _,token=q.reserve(k,17)
        q.complete(k,token,17,"TRANSIENT",delay=1)
        self.assertEqual(q.reserve(k,100),("EXHAUSTED",None))
        with self.assertRaises(ValueError):
            q.state(other,16)

    def test_actual_process_loss_lease_fence_and_idempotent_receipt(self):
        prog="""from offline_reconcile_queue import Queue, synthetic
import sys,time
from pathlib import Path
q=Queue(Path(sys.argv[1]),lease=4)
k,_,_=q.enqueue(synthetic())
state,token=q.reserve(k,100)
print(k,token,flush=True)
time.sleep(60)
"""
        child=subprocess.Popen([sys.executable,"-B","-c",prog,str(self.path)],text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            k,old=child.stdout.readline().strip().split()
            child.kill()
            child.communicate(timeout=5)
        finally:
            if child.poll() is None:
                child.kill()
                child.communicate(timeout=5)
        q=Queue(self.path,lease=4)
        self.assertEqual(q.state(k,103),("REQUESTED",None))
        self.assertFalse(q.expire(k,103))
        self.assertTrue(q.expire(k,104))
        self.assertFalse(q.expire(k,104))
        self.assertEqual(q.reserve(k,105),("DEFERRED",106))
        state,new=q.reserve(k,106)
        self.assertEqual(state,"REQUESTED")
        with self.assertRaises(ValueError):
            q.complete(k,int(old),106,"VERIFIED")
        one=q.complete(k,new,106,"VERIFIED")
        self.assertEqual(q.complete(k,new,107,"VERIFIED"),(one[0],one[1],False))
        self.assertEqual(q.tick(107)["completed"],0)
        with sqlite3.connect(self.path) as c:
            self.assertEqual(c.execute("SELECT COUNT(*) FROM receipts").fetchone(),(1,))
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchone(),("ok",))


if __name__=="__main__":
    unittest.main()
