"""Deployed-form synthetic metadata; never opens Agent37, Drive or actual datasets."""
from datetime import date, timedelta
from pathlib import Path
import tempfile
import tarfile
import unittest

from archive_snapshot_export import (BASELINE, CURSOR, FORMAT, INTEGRITY, INTRA, PROFILE, INVENTORY,
                                     SnapshotError, SPECIAL, TOTAL, canonical, digest, export)


def write(path, obj):
    raw=canonical(obj)
    path.write_bytes(raw)
    path.chmod(0o600)
    return raw


def lex(day, base, size=48):
    return {"name":f"{day}.parquet","size":size,"sha256":digest(base.encode()),"drive_id":base}


def gen(base, official_path="warehouse/manifest.json"):
    state=base/"state"
    backup=base/"private-backup"
    state.mkdir(mode=0o700)
    backup.mkdir(mode=0o700)
    rows=[lex(date(2025,9,16)+timedelta(days=i),f"source-{i}") for i in range(TOTAL)]
    ref=lambda name: {"drive_id":name,"size":72,"sha256":digest(name.encode())}
    meta={"schema":"FUTODDS_FIRST_ARCHIVE_STAGE_V1","workspace":str(state),"scratch":str(base/"scratch"),
          "reader":str(base/"guards"/"read.json"),"writer":str(base/"guards"/"write.json"),
          "destination":"isolation-destination","destination_parent":"isolation-parent","originals":"originals",
          "source":rows[13],"prior_source":rows[12],"official_manifest_sha":"1"*64,
          "prior":{"kind":"DW2_DIRECTORY","folder":"legacy-folder","reconciliation":ref("legacy-rec"),
                   "partition_manifest":ref("legacy-part"),"checksums":ref("legacy-checks"),
                   "official_snapshot_manifest":{"path":official_path,"size":9,"sha256":"1"*64}}}
    # These bytes must never be reached via the reference-only profile.
    (base/"guards").mkdir(mode=0o700)
    write(base/"guards"/"read.json",{"synthetic_fixture_secret":"never-copy"})
    write(base/"guards"/"write.json",{"synthetic_fixture_secret":"never-copy"})
    # Extra unknown files must not be copied.
    write(state/"master-untouched.json",{"untouched":True})
    profile=digest(write(state/PROFILE,meta))
    inventory=digest(write(state/INVENTORY,{"folder":"originals","hash_source":
        "Drive SHA-256 metadata of the original immutable blobs","files":[
        {"file_id":v["drive_id"],"name":v["name"],"size":v["size"],"expected_sha256":v["sha256"]} for v in rows]}))
    prev=meta["prior"]
    for i in (13,14):
        s=rows[i]
        day=s["name"][:-8]
        here=state/day
        here.mkdir(mode=0o700)
        ev=here/"evidence"
        ev.mkdir(mode=0o700)
        manifest={"schema":FORMAT,"source":s,"previous":prev,"destination":meta["destination"],
                   "normalization":{"audit":"synthetic","schema":"synthetic"},
                   "integrity":{v:True for v in INTEGRITY-{"MANIFEST_READBACK_PASS"}},
                   "members":[{k:s[k] for k in ("name","size","sha256")}],
                   "archive":{"size":45,"sha256":digest(f"archive-{i}".encode()),
                              "segments":[{"index":0,"offset":0,"size":45,"sha256":digest(f"segment-{i}".encode()),
                                           "name":f"segment-{i}.part","drive_id":f"segment-{i}"}]},
                   "gates":{"intra":{"status":"MASTER_PASS_INTRA","gates":{v:True for v in INTRA}},
                            "specialized":{v:True for v in SPECIAL},
                            "cross":{"CROSS_FILE_RECONSTRUCTION_PASS":True}}}
        mr=write(ev/"manifest.readback.json",manifest)
        receipt={"status":"VERIFIED","source":s,"integrity":{v:True for v in INTEGRITY},"certified_at":1.0+i,
                 "manifest":{"sha256":digest(mr),"size":len(mr),"drive_id":f"manifest-{i}"}}
        rr=write(here/"receipt.json",receipt)
        if i==BASELINE:
            seed=digest(rr)
        ident={"schema":FORMAT,"folder":meta["destination"],"source":s,"first":False,"previous":prev,
               "expected_previous":rows[i-1],"scratch_layout":digest(canonical({"path":str(base/"scratch"/day)}))}
        j={"identity":ident,"receipt":receipt,"cleaned":True,"manifest_readback_id":receipt["manifest"]["drive_id"]}
        write(here/"checkpoint.json",{"data":j,"sha256":digest(canonical(j))})
        prev=receipt["manifest"]
    bind=digest(canonical({"profile":profile,"inventory":inventory,"seed_receipt":seed}))
    cursor={"binding":bind,"next":15,"predecessor_receipt":digest(rr)}
    write(state/CURSOR,{"payload":cursor,"sha256":digest(canonical(cursor))})
    return state,backup,{"profile_sha":profile,"inventory_sha":inventory,"seed_receipt_sha":seed}


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="futodds-dr-test-")
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name).resolve()
        self.state,self.backup,self.pins=gen(self.root)
        self.destination=self.backup/"snapshot.tar"

    def run_export(self,**kw):
        return export(self.state,self.destination,**(self.pins|kw))

    def test_exact_allowlist_private_and_deterministic(self):
        before={p.relative_to(self.state):digest(p.read_bytes()) for p in self.state.rglob("*") if p.is_file()}
        report=self.run_export()
        self.assertEqual(report["sealed_staging_days"],2)
        self.assertFalse(report["master_written"])
        self.assertEqual(self.destination.stat().st_mode & 0o777,0o600)
        self.assertEqual(report["local_snapshot_sha256"],digest(self.destination.read_bytes()))
        second=self.backup/"snapshot2.tar"
        self.assertEqual(export(self.state,second,**self.pins), report)
        self.assertEqual(second.read_bytes(),self.destination.read_bytes())
        with tarfile.open(self.destination) as bundle:
            expected={PROFILE,INVENTORY,CURSOR,"snapshot-index.json"}
            expected.update(f"{day}/{kind}" for day in ("2025-09-29","2025-09-30")
                            for kind in ("receipt.json","evidence/manifest.readback.json"))
            self.assertEqual(set(bundle.getnames()),expected)
            self.assertTrue(all(entry.isreg() and entry.mode==0o600 for entry in bundle))
            self.assertNotIn(b"never-copy",self.destination.read_bytes())
        self.assertEqual(before,{p.relative_to(self.state):digest(p.read_bytes())
                                 for p in self.state.rglob("*") if p.is_file()})

    def test_concurrent_cursor_inode_or_prefix_changes_leave_no_destination(self):
        for target in (CURSOR,"2025-09-29/receipt.json"):
            with self.subTest(target=target):
                raw=(self.state/target).read_bytes()
                def change():
                    # Preserve exact bytes but replace inode, testing stale consistency.
                    temporary=self.state/"test-replacement.json"
                    temporary.write_bytes(raw)
                    temporary.chmod(0o600)
                    temporary.replace(self.state/target)
                with self.assertRaisesRegex(SnapshotError,"STALE_DOUBLE_READ"):
                    self.run_export(before_recheck=change)
                self.assertEqual(list(self.backup.iterdir()),[])

    def test_replaced_live_root_refuses_stale_fd_snapshot(self):
        def replace_root():
            self.state.rename(self.root/"original-state")
            self.state.mkdir(mode=0o700)
        with self.assertRaisesRegex(SnapshotError,"STALE_DIRECTORY_REPLACEMENT"):
            self.run_export(before_recheck=replace_root)
        self.assertEqual(list(self.backup.iterdir()),[])

    def test_missing_or_symlink_prefix_fails_readonly(self):
        target=self.state/"2025-09-30/evidence/manifest.readback.json"
        target.unlink()
        with self.assertRaises(FileNotFoundError):
            self.run_export()
        target.symlink_to(self.root/"guards/read.json")
        with self.assertRaises(OSError):
            self.run_export()
        self.assertFalse(self.destination.exists())

    def test_manifest_and_seed_hash_mismatches_rejected(self):
        target=self.state/"2025-09-30/evidence/manifest.readback.json"
        original=target.read_bytes()
        target.write_bytes(original[:-1]+b" ")
        with self.assertRaisesRegex(SnapshotError,"MANIFEST_READBACK_PIN"):
            self.run_export()
        target.write_bytes(original)
        # Rebind cursor deliberately; seed prefix must still independently match.
        import json
        path=self.state/CURSOR
        wrapper=json.loads(path.read_bytes())
        new_seed="3"*64
        wrapper["payload"]["binding"]=digest(canonical({"profile":self.pins["profile_sha"],
            "inventory":self.pins["inventory_sha"],"seed_receipt":new_seed}))
        wrapper["sha256"]=digest(canonical(wrapper["payload"]))
        write(path,wrapper)
        with self.assertRaisesRegex(SnapshotError,"SEED_RECEIPT_PIN"):
            self.run_export(seed_receipt_sha=new_seed)
        self.assertFalse(self.destination.exists())

    def test_refuse_destination_overwrite_or_live_tree(self):
        self.destination.write_bytes(b"retain this")
        with self.assertRaises(FileExistsError):
            self.run_export()
        self.assertEqual(self.destination.read_bytes(),b"retain this")
        with self.assertRaisesRegex(SnapshotError,"OUTSIDE"):
            export(self.state,self.state/"never.tar",**self.pins)
        self.assertFalse((self.state/"never.tar").exists())

    def test_absolute_prior_manifest_path_is_only_lexical(self):
        absolute="/definitely/missing/never_dereference/manifest.json"
        another=self.root/"absolute"
        another.mkdir(mode=0o700)
        state,backup,pins=gen(another,absolute)
        result=export(state,backup/"snapshot.tar",**pins)
        self.assertEqual(result["sealed_staging_days"],2)
        unsafe=self.root/"unsafe"
        unsafe.mkdir(mode=0o700)
        state,backup,pins=gen(unsafe,"/bad/../manifest.json")
        with self.assertRaisesRegex(SnapshotError,"PROFILE_OFFICIAL_MANIFEST"):
            export(state,backup/"snapshot.tar",**pins)

    def test_post_link_fsync_failure_not_reported_as_refusal(self):
        import json
        import os
        import stat
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch
        from archive_snapshot_export import main
        original=os.fsync
        def fail_dir(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                raise OSError("private detail")
            return original(fd)
        args=["export","--state-root",str(self.state),"--destination",str(self.destination)]
        for field,value in self.pins.items():
            args.extend(["--"+field.replace("_","-"),value])
        stdout=StringIO()
        with patch("sys.argv",args), patch("os.fsync",side_effect=fail_dir), redirect_stdout(stdout):
            self.assertEqual(main(),3)
        output=json.loads(stdout.getvalue())
        self.assertEqual(output["status"],"SNAPSHOT_DURABILITY_UNCONFIRMED")
        self.assertFalse(output["safe_to_upload"])
        self.assertTrue(output["final_link_created"])
        self.assertNotIn("private detail",stdout.getvalue())
        self.assertTrue(self.destination.is_file())
        self.assertFalse(any(self.backup.glob(".futodds-dr-temp-*")))

    def test_requires_fsynced_journal_custody_and_closed_profile(self):
        import json
        path=self.state/"2025-09-29/checkpoint.json"
        obj=json.loads(path.read_bytes())
        obj["data"]["cleaned"]=False
        obj["sha256"]=digest(canonical(obj["data"]))
        write(path,obj)
        with self.assertRaisesRegex(SnapshotError,"JOURNAL_NOT_SEALED"):
            self.run_export()
        profile=self.state/PROFILE
        obj=json.loads(profile.read_bytes())
        obj["client_secret"]="synthetic never copy"
        changed=digest(write(profile,obj))
        with self.assertRaisesRegex(SnapshotError,"PROFILE_SCHEMA"):
            self.run_export(profile_sha=changed)
        self.assertFalse(self.destination.exists())


if __name__=="__main__":
    unittest.main()
