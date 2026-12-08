import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import cold_chain_audit as c
import snapshot_delta as s
from test_snapshot_delta import snapshot, encode

COMMIT="a"*40

def snap(n):
    raw=snapshot(n)
    idx,files=s.decode_snapshot(raw,s.sha(raw))
    idx["deployed_commit"]=COMMIT
    files[s.INDEX]=s.canonical(idx)
    return s._tar(files)


class AuditTest(unittest.TestCase):
    def setUp(self):
        a,b,d=map(snap,(14,15,16))
        self.files={"base.tar":a,"delta-001.json":encode(a,b),"delta-002.json":encode(b,d)}
        idx,_=s.decode_snapshot(d,s.sha(d))
        self.last=idx
        def desc(name):
            raw=self.files[name]
            return dict(size=len(raw),sha256=s.sha(raw),object_id=name.split(".")[0])
        last=desc("delta-002.json")
        tip={"generation":3,"cursor_sha256":idx["cursor_sha256"],
             "previous_cursor_sha256":s.decode_snapshot(b,s.sha(b))[0]["cursor_sha256"],
             "size":last["size"],"artifact_sha256":last["sha256"],"object_id":last["object_id"]}
        self.files["tip.json"]=s.canonical({"schema":c.TIP_SCHEMA,"scope":c.TIP_SCOPE,"chain":"b"*64,"tip":tip})
        self.plan={"base":desc("base.tar"),"deltas":[desc("delta-001.json"),last],"tip":desc("tip.json"),
                   "chain":"b"*64,"worker_commit":COMMIT,"expected_tar_sha256":s.sha(d),
                   "expected_cursor_sha256":idx["cursor_sha256"],"expected_generation":3}

    def verify(self):
        return c.verify(self.plan,lambda name,_:self.files[name])

    def test_exact_chain(self):
        result=self.verify()
        self.assertEqual((result["verified_generation"],result["next_inventory_index"]),(3,16))
        self.assertFalse(result["safe_to_start"])

    def test_newest_anchor_stale(self):
        self.plan["expected_generation"]=4
        with self.assertRaises(ValueError): self.verify()

    def test_reordered_or_missing_delta(self):
        self.plan["deltas"].reverse()
        with self.assertRaises(ValueError): self.verify()
        self.plan["deltas"].pop()
        with self.assertRaises(ValueError): self.verify()

    def test_whole_tar_and_raw_cursor_pins(self):
        for key in ("expected_tar_sha256","expected_cursor_sha256","chain"):
            prev=self.plan[key]
            self.plan[key]="d"*64
            with self.assertRaises(ValueError): self.verify()
            self.plan[key]=prev

    def test_pointer_parent_even_with_external_pointer_hash(self):
        p=s.parse(self.files["tip.json"])
        p["tip"]["previous_cursor_sha256"]="f"*64
        raw=self.files["tip.json"]=s.canonical(p)
        self.plan["tip"].update(sha256=s.sha(raw),size=len(raw))
        with self.assertRaises(ValueError): self.verify()

    def test_cli_open_files_and_refuse_symlink_invalid_tar(self):
        script=Path(c.__file__).resolve()
        with tempfile.TemporaryDirectory() as td:
            td=Path(td)
            for name,raw in self.files.items():
                p=td/name
                p.write_bytes(raw)
                p.chmod(0o600)
            def cli():
                p=td/"plan.json"
                got=s.canonical(self.plan)
                p.write_bytes(got)
                p.chmod(0o600)
                return subprocess.run([sys.executable,"-B",str(script),"--private-directory",str(td),
                                       "--expected-plan-sha256",s.sha(got)],capture_output=True,check=False)
            self.assertEqual(cli().returncode,0)
            p=td/"base.tar"
            p.rename(td/"renamed")
            p.symlink_to(td/"renamed")
            err=cli()
            self.assertEqual(err.returncode,2)
            self.assertEqual(err.stderr,b"")
            p.unlink()
            p.write_bytes(b"bad")
            p.chmod(0o600)
            self.plan["base"].update(size=3,sha256=s.sha(b"bad"))
            err=cli()
            self.assertEqual(err.returncode,2)
            self.assertEqual(err.stderr,b"")
