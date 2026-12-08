import copy
import tempfile
import unittest
from contextlib import nullcontext
from pathlib import Path

from archive_snapshot_export import CURSOR, canonical, digest, export
from test_archive_snapshot_export import gen, write
from test_snapshot_delta import snapshot
import snapshot_delta as delta
import dr_backup_sidecar as sidecar
from dr_adapter_glue import Adapter

class Journal:
    def __init__(self,head):
        self.state=sidecar.initial(head)
        self.crash=False
    def load(self): return copy.deepcopy(self.state)
    def locked(self): return nullcontext()
    def save(self,new):
        if self.crash and new["pending"] is None:
            raise OSError("test crash after offhost tip")
        self.state=copy.deepcopy(new)

class Tests(unittest.TestCase):
    def setUp(self):
        self.a,self.b=map(snapshot,(14,15))
        self.old=delta.decode_snapshot(self.a,delta.sha(self.a))[0]["cursor_sha256"]
        self.j=Journal({"generation":14,"cursor_sha256":self.old})
        self.receipt="a"*64
        self.committed=None
        self.staged={}
        self.remote={}
        self.observe=self.b
        self.uploads=0
        self.reads_blocked=False
        self.adapter=Adapter(export_observed=lambda:(delta.sha(self.observe),self.observe),
           read_tip=lambda k:(self.receipt,delta.sha(self.a),self.a),
           stage=self.staged.__setitem__,load_staged=self.staged.__getitem__,
           upload_reserved=self.upload,read_object=self.read,commit_tip=self.commit)
    def upload(self,key,desc,blob):
        self.uploads+=1
        self.remote["fixture"]=blob
        return "fixture"
    def read(self,key,desc):
        if not self.reads_blocked:
            return self.remote[key]
    def commit(self,parent,expected,receipt):
        self.assertEqual(parent,self.receipt)
        self.assertEqual(expected,delta.sha(delta.canonical(receipt)))
        if self.committed is not None:
            self.assertEqual(self.committed,expected)
        self.committed=expected
        return expected
    def test_exact_v1_exporter_interop(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            state,backup,pins=gen(root)
            latest=(state/CURSOR).read_bytes()
            p=delta.parse(latest)["payload"]
            p.update(next=14,predecessor_receipt=digest((state/"2025-09-29/receipt.json").read_bytes()))
            write(state/CURSOR,{"payload":p,"sha256":digest(canonical(p))})
            a,b=(backup/"prev.tar",backup/"current.tar")
            pa=export(state,a,**pins)["local_snapshot_sha256"]
            (state/CURSOR).write_bytes(latest)
            pb=export(state,b,**pins)["local_snapshot_sha256"]
            frame=delta.encode(a.read_bytes(),b.read_bytes(),previous_pin=pa,current_pin=pb)
            self.assertEqual(delta.apply(a.read_bytes(),frame,previous_pin=pa,delta_pin=delta.sha(frame)),
                             b.read_bytes())
    def test_independent_read_before_tip_and_no_reupload(self):
        self.reads_blocked=True
        self.assertEqual(self.adapter.tick(self.j),"PENDING_INDEPENDENT_READBACK")
        self.assertIsNone(self.committed)
        self.reads_blocked=False
        self.assertEqual(self.adapter.tick(self.j),"OBSERVED_INDEPENDENT_BACKUP")
        self.assertEqual(self.uploads,1)
    def test_crash_between_offhost_tip_and_local_save(self):
        self.j.crash=True
        with self.assertRaises(OSError):
            self.adapter.tick(self.j)
        expected=self.committed
        self.j.crash=False
        self.assertEqual(self.adapter.tick(self.j),"OBSERVED_INDEPENDENT_BACKUP")
        self.assertEqual(expected,self.committed)
        self.assertEqual(self.uploads,1)
    def test_gap_is_not_uploaded_and_stale_fork_refused(self):
        self.observe=snapshot(16)
        self.assertEqual(self.adapter.tick(self.j),"BACKUP_GAP_EXPLICIT_FULL_SNAPSHOT_REQUIRED")
        self.assertEqual(self.uploads,0)
        self.observe=snapshot(14,True)
        with self.assertRaises(ValueError):
            self.adapter.tick(self.j)
        self.observe=self.a
        self.assertEqual(self.adapter.tick(self.j),"NO_SEALED_GENERATION")

if __name__=="__main__":
    unittest.main()
