import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from dr_backup_sidecar import DirectoryJournal
from dr_remote_tip_qa import TipConflict, advance_with_tip

def h(x): return hashlib.sha256(str(x).encode()).hexdigest()
OLD = dict(generation=118,cursor_sha256=h(118),previous_cursor_sha256=h(117),
           artifact_sha256=h("old"),size=75,object_id="old")
NEW = dict(generation=119,cursor_sha256=h(119),previous_cursor_sha256=h(118),
           artifact_sha256=h("new"),size=76)

class QA(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)
        self.j=DirectoryJournal(self.path)
        self.j.initialize({k:OLD[k] for k in ("generation","cursor_sha256")})
        self.remote=dict(OLD)
        self.puts=self.swaps=self.reads=0

    def publish(self,key,desc):
        self.puts+=1
        self.assertEqual(desc,NEW)
        return "new"

    def readback(self,obj,desc,prior):
        self.assertEqual(prior,OLD)
        self.reads+=1
        return dict(object_id=obj,size=desc["size"],artifact_sha256=desc["artifact_sha256"])

    def cas(self,old,new):
        self.swaps+=1
        if self.remote==old:
            self.remote=dict(new)
            return True
        return False

    def tick(self,write=None):
        def export(i,prev):
            self.assertEqual((i,prev),(119,h(118)))
            return NEW
        return advance_with_tip(self.j,export,self.publish,self.readback,bootstrap_tip=OLD,
                                read_tip=lambda:self.remote,compare_and_set=write or self.cas)

    def test_return_without_independent_read_is_not_commit(self):
        self.assertEqual(self.tick(lambda *_:True),"PENDING_INDEPENDENT_READBACK")
        self.assertEqual(self.j.load()["head"]["generation"],118)
        self.assertEqual(self.tick(),"OBSERVED_INDEPENDENT_BACKUP")
        self.assertEqual((self.puts,self.reads,self.swaps),(1,2,1))

    def test_remote_commit_ambiguous_retry_does_not_repeat_write(self):
        def die(old,new):
            self.cas(old,new)
            raise OSError("ambiguous response")
        with self.assertRaises(OSError):
            self.tick(die)
        self.j=DirectoryJournal(self.path)
        self.assertEqual(self.j.load()["head"]["generation"],118)
        with patch.object(self,"readback",lambda *_:None):
            self.assertEqual(self.tick(),"PENDING_INDEPENDENT_READBACK")
        self.assertEqual(self.tick(),"OBSERVED_INDEPENDENT_BACKUP")
        self.assertEqual((self.puts,self.reads,self.swaps),(1,2,1))

    def test_remote_commit_crash_before_local_save(self):
        save=self.j.save
        def die(payload):
            if payload["head"]["generation"]==119:
                raise OSError("before persistence")
            return save(payload)
        with patch.object(self.j,"save",die),self.assertRaises(OSError):
            self.tick()
        self.j=DirectoryJournal(self.path)
        self.assertEqual(self.tick(),"OBSERVED_INDEPENDENT_BACKUP")
        self.assertEqual((self.puts,self.reads,self.swaps),(1,2,1))

    def test_parallel_fork_blocks_both_commit_and_retry(self):
        def fork(old,new): self.remote=dict(new,object_id="other")
        with self.assertRaises(TipConflict): self.tick(fork)
        self.assertEqual(self.j.load()["head"]["generation"],118)
        with self.assertRaises(TipConflict): self.tick()
        self.assertEqual((self.puts,self.reads,self.swaps),(1,1,0))

    def test_remote_rollback_stops_without_new_upload(self):
        self.tick()
        self.remote=dict(OLD)
        with self.assertRaises(TipConflict): self.tick()
        self.assertEqual((self.puts,self.reads,self.swaps),(1,1,1))

    def test_same_cursor_different_bootstrap_artifact_refused(self):
        self.remote=dict(OLD,artifact_sha256=h("different"))
        with self.assertRaises(TipConflict): self.tick()
        self.assertEqual((self.puts,self.reads,self.swaps),(0,0,0))

    def test_wrong_readback_never_updates_remote(self):
        with patch.object(self,"readback",lambda obj,d,prior:
            dict(object_id="wrong",size=d["size"],artifact_sha256=d["artifact_sha256"])):
            with self.assertRaises(TipConflict): self.tick()
        self.assertEqual(self.remote,OLD)
        self.assertEqual(self.swaps,0)
