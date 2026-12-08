"""Synthetic test adapters only; no provider, scheduler or worker."""
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from dr_backup_sidecar import advance, accept_verified_full_gap, backup_lag, DirectoryJournal, initial


def snap(n, prev="a", cur="b"):
    return {"generation":n,"previous_cursor_sha256":prev*64,"cursor_sha256":cur*64,
            "artifact_sha256":"d"*64,"size":150}


def readback(oid, desc):
    return {"object_id":oid,"artifact_sha256":desc["artifact_sha256"],"size":desc["size"]}


class MemoryJournal:
    def __init__(self):
        self.body=initial({"generation":13,"cursor_sha256":"a"*64})
    @contextmanager
    def locked(self):
        yield
    def load(self):
        return deepcopy(self.body)
    def save(self, body):
        self.body=deepcopy(body)


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.j=MemoryJournal()
        self.exp=lambda n, previous: snap(n)
        self.pub=lambda key, desc: "first"
    def forbidden(self,*args):
        self.fail("unexpected repeated external job")
    def test_idle_without_new_verified_input(self):
        self.assertEqual(advance(self.j,lambda *a:None,self.forbidden,self.forbidden),
                         "NO_SEALED_GENERATION")
    def test_commit_requires_independent_readback(self):
        self.assertEqual(advance(self.j,self.exp,self.pub,lambda *a:None),"PENDING_INDEPENDENT_READBACK")
        self.assertEqual(self.j.body["head"]["generation"],13)
        self.assertEqual(advance(self.j,self.forbidden,self.forbidden,readback),
                         "OBSERVED_INDEPENDENT_BACKUP")
        self.assertEqual(self.j.body["head"]["generation"],14)
    def test_ack_loss_same_intent_and_no_reexport(self):
        keys=[]
        objects={}
        def publisher(key, desc):
            keys.append(key)
            objects.setdefault(key,"first")
            if len(keys)==1:
                raise TimeoutError("possibly committed")
            return objects[key]
        with self.assertRaises(TimeoutError):
            advance(self.j,self.exp,publisher,self.forbidden)
        self.assertEqual(advance(self.j,self.forbidden,publisher,readback),"OBSERVED_INDEPENDENT_BACKUP")
        self.assertEqual(keys,[keys[0]]*2)
        self.assertEqual(len(objects),1)
    def test_readback_digest_and_object_mismatch_preserve_pending(self):
        for alter in ({"artifact_sha256":"f"*64},{"object_id":"wrong"},{"size":True}):
            with self.subTest(alter=alter),self.assertRaises(ValueError):
                if self.j.body["pending"] is None:
                    advance(self.j,self.exp,self.pub,lambda *args:{**readback(*args),**alter})
                else:
                    advance(self.j,self.forbidden,self.forbidden,lambda *args:{**readback(*args),**alter})
        self.assertEqual(self.j.body["head"]["generation"],13)
    def test_skip_is_held_without_any_upload(self):
        self.assertEqual(advance(self.j,lambda *a:snap(16),self.forbidden,self.forbidden),
                         "BACKUP_GAP_EXPLICIT_FULL_SNAPSHOT_REQUIRED")
        self.assertIsNone(self.j.body["pending"])
    def test_full_snapshot_catchup_preserves_historical_gaps(self):
        self.assertEqual(accept_verified_full_gap(self.j,snap(16),"gap",lambda *a:None),
                         "BACKUP_GAP_PENDING_FULL_SNAPSHOT_READBACK")
        result=accept_verified_full_gap(self.j,snap(16),"gap",lambda a,b,c:readback(a,b))
        self.assertEqual(result,"OBSERVED_FULL_SNAPSHOT_HISTORICAL_BACKUP_GAP_RETAINED")
        self.assertEqual(self.j.body["gap_ranges"],[[14,15]])
        self.assertEqual(self.j.body["head"]["generation"],16)
    def test_wrong_predecessor_and_older_committed_digest(self):
        with self.assertRaisesRegex(ValueError,"predecessor"):
            advance(self.j,lambda *a:snap(14,prev="e"),self.forbidden,self.forbidden)
        advance(self.j,self.exp,self.pub,readback)
        with self.assertRaisesRegex(ValueError,"already committed"):
            advance(self.j,lambda *a:snap(15,prev="b",cur="a"),self.forbidden,self.forbidden)
    def test_gap_cannot_bypass_pending_intent(self):
        advance(self.j,self.exp,lambda *a:None,self.forbidden)
        with self.assertRaisesRegex(ValueError,"pending"):
            accept_verified_full_gap(self.j,snap(16),"gap",self.forbidden)
    def test_lag_and_delivery_only_dedup_without_dropping_other_days(self):
        first=backup_lag(sealed_generation=17,confirmed_generation=14,
                         observed_utc="2026-01-01T10:00:00Z",previous_detections={},confirmed_alerts=[])
        self.assertEqual(first["needs_alert"],[15,16,17])
        later=backup_lag(sealed_generation=18,confirmed_generation=15,observed_utc="2026-01-01T10:01:00Z",
                         previous_detections=first["first_detected_by_generation"],confirmed_alerts=[15,16])
        self.assertEqual(later["needs_alert"],[17,18])
        self.assertEqual(later["unbacked_generations"],[16,17,18])
        self.assertEqual(later["oldest_detected_utc"],"2026-01-01T10:00:00Z")
    def test_io_rejects_worker_state_directory(self):
        with tempfile.TemporaryDirectory() as path:
            path = Path(path)
            (path/"staged-queue-cursor.json").write_text("{}")
            with self.assertRaisesRegex(ValueError,"worker"):
                DirectoryJournal(path)

    def test_io_journal_reopens_pending_and_rejects_reinitialize(self):
        with tempfile.TemporaryDirectory() as path:
            j=DirectoryJournal(Path(path))
            j.initialize({"generation":13,"cursor_sha256":"a"*64})
            advance(j,self.exp,self.pub,lambda *a:None)
            j=DirectoryJournal(Path(path))
            self.assertEqual(advance(j,self.forbidden,self.forbidden,readback),"OBSERVED_INDEPENDENT_BACKUP")
            with self.assertRaisesRegex(ValueError,"already initialized"):
                j.initialize({"generation":13,"cursor_sha256":"a"*64})


if __name__=="__main__":
    unittest.main()
