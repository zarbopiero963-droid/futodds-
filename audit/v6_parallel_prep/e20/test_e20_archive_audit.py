import hashlib
import shutil
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from e20_archive_audit import load_inventory, parse_report

HERE=Path(__file__).parent
ROOT=next(path for path in HERE.parents if (path/"src"/"futodds").is_dir())

def local_code(d):
    source=d/"repo"
    shutil.copytree(ROOT/"src"/"futodds",source/"src"/"futodds",
                    ignore=shutil.ignore_patterns("__pycache__"))
    def git(*args):
        return subprocess.check_output(["git","-C",str(source),*args],text=True).strip()
    git("init","-q")
    git("add","src")
    git("-c","user.name=FUTODDS Test","-c","user.email=test@example.invalid",
        "commit","-qm","fixture")
    return str(source),git("rev-parse","HEAD"),git("rev-parse","HEAD^{tree}")

def fixture(d,day,scores):
    rows=dict(event_id=[f"S{i}" for i in range(len(scores))],league_id=["SYN"]*len(scores),
              source_row_index=list(range(len(scores))),captured_at=[f"{day}T21:59:00Z"]*len(scores),
              cleanup_reason=["game_ended"]*len(scores),score_summary=scores)
    part=d/f"match_snapshots__{day}.part-0001.parquet"
    pq.write_table(pa.table(rows),part)
    body=part.read_bytes()
    m=dict(logical_product=f"match_snapshots__{day}.parquet", partitioned=True, logical_rows=len(scores),
           parts=[dict(name=part.name,source_row_range=[0,len(scores)-1],bytes=len(body),
                       rows=len(scores),sha256=hashlib.sha256(body).hexdigest())])
    path=d/f"partition_manifest__match_snapshots__{day}.json"
    path.write_text(json.dumps(m))
    return hashlib.sha256(path.read_bytes()).hexdigest(),str(path),part

def invoke(d,code,*fixtures):
    repo,c,t=code
    cmd=[sys.executable,"-B",str(HERE/"e20_archive_audit.py"),"--repo",repo,"--candidate",c,
         "--tree",t,"--ledger",str(d/"ledger.sqlite")]
    for h,m,_ in fixtures:
        cmd+=["--manifest",h,m]
    p=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
    return p,[json.loads(x) for x in p.stdout.splitlines()]

class IncrementalTest(unittest.TestCase):
    def test_two_dates_and_cache_hash_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            code=local_code(d)
            a=fixture(d,"2020-01-01",["0-0","1-0","1-1"])
            b=fixture(d,"2020-01-02",["1-1"])
            p, first=invoke(d,code,a,b)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual([x["mode"] for x in first],["EXECUTED","EXECUTED"])
            self.assertEqual(first[0]["result"]["formulas"]["1"]["state"],"VERIFIED_REAL_ARITHMETIC")
            self.assertTrue(all(x["state"]=="INPUT_MISSING" for x in first[1]["result"]["formulas"].values()))
            p,second=invoke(d,code,b,a)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual([x["mode"] for x in second],["REUSED","REUSED"])
            self.assertEqual([x["result"] for x in first],[x["result"] for x in reversed(second)])
            part=a[2];body=bytearray(part.read_bytes());body[len(body)//2]^=1;part.write_bytes(body)
            p,third=invoke(d,code,a,b)
            self.assertEqual(p.returncode,1,p.stderr)
            self.assertEqual([x["mode"] for x in third],["NOT_VERIFIED","REUSED"])

    def test_inventory_pin_and_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp); f=d/"inventory.json"
            entry={"relative_path":"a/manifest.json","sha256":"a"*64}
            def write(entries):
                f.write_text(json.dumps({"schema":"FUTODDS_LOCAL_ARCHIVE_INVENTORY_V1","manifests":entries}))
                return hashlib.sha256(f.read_bytes()).hexdigest()
            good=write([entry])
            self.assertEqual(load_inventory(good,f,d),[("a"*64,d/"a/manifest.json")])
            with self.assertRaises(ValueError): load_inventory("z"*64,f,d)
            bad=write([entry|{"relative_path":"../escape.json"}])
            with self.assertRaises(ValueError): load_inventory(bad,f,d)

    def test_discrepancy_kept_separate_from_missing(self):
        h="a"*64
        report={"manifest_sha256":h,"capture_rows":3,"comparisons_by_id":{"1":2},"failures_by_id":{"1":1},
                "abs_error_by_id":{"1":0.001},"matches_by_id":{"1":1},"cohorts_by_id":{"1":1},
                "distinct_score_matches":3,"seconds":0.01,"peak_mib":100,"abs_tol":1e-14,"rel_tol":4e-12}
        out=parse_report(json.dumps(report),h,3)
        self.assertEqual(out["formulas"]["1"]["state"],"DISCREPANCY")
        self.assertEqual(out["formulas"]["8"]["state"],"INPUT_MISSING")
        self.assertEqual(out["certified"],0)

if __name__=="__main__":
    unittest.main()
