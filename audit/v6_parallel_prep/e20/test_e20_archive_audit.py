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

def invoke(d,code,*fixtures,extra=()):
    repo,c,t=code
    cmd=[sys.executable,"-B",str(HERE/"e20_archive_audit.py"),"--repo",repo,"--candidate",c,
         "--tree",t,"--ledger",str(d/"ledger.sqlite")]
    for h,m,_ in fixtures:
        cmd+=["--manifest",h,m]
    p=subprocess.run(cmd+list(extra),capture_output=True,text=True,timeout=30)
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

    def test_xg_arrival_does_not_invalidate_score_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp); code=local_code(d)
            fixture_row=fixture(d,"2020-01-03",["0-0","1-0","1-1"])
            extract=d/"snapshot_stats.parquet"
            pq.write_table(pa.table({"source_row_index":[1],"event_id":["S0"],
                                      "stat_key":["xg"],"value_raw":['[0.5, 1.1]']}),extract)
            pin=hashlib.sha256(extract.read_bytes()).hexdigest()
            attach=("--xg-member",fixture_row[0],pin,str(extract))
            p, base=invoke(d,code,fixture_row)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(base[0]["result"]["formulas"]["9"]["state"],"INPUT_MISSING")
            p, new=invoke(d,code,fixture_row,extra=attach)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(new[0]["mode"],"REUSED")
            self.assertEqual(new[0]["run_key"],base[0]["run_key"])
            xg=new[0]["result"]["formulas"]["9"]
            self.assertEqual((xg["evidence_mode"],xg["comparisons"]),("EXECUTED",144))
            p, reused=invoke(d,code,fixture_row,extra=attach)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(reused[0]["result"]["formulas"]["9"],xg|{"evidence_mode":"REUSED"})
            extract.write_bytes(b"tampered")
            p, rejected=invoke(d,code,fixture_row,extra=attach)
            self.assertEqual(p.returncode,1)
            self.assertEqual(rejected[0]["mode"],"REUSED")
            self.assertEqual(rejected[0]["result"]["formulas"]["9"]["state"],"NOT_VERIFIED")

    def test_pl10_cli_separate_with_dedup_and_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp); repo,c,t=local_code(d)
            table=d/"matches_prepared.parquet"
            pq.write_table(pa.table({
                "source_file_date":["2020-01-01"]*7+["2020-02-01"],
                "match_entity_id":["A","B","C","D","D","E","F","A"],
                "entity_confidence":["CERTAIN"]*8,
                "entity_class":["SINGLETON"]*7+["CONFLICTING_RESULTS"],
                "status":["FT"]*6+["AET","FT"],"home_goals":[1,2,1,1,2,1,2,1],
                "away_goals":[1,0,1,0,0,1,0,1],"country":["TEST"]*8,
                "competition":["TEST"]*8,"season":["TEST"]*8,
            }),table)
            m=d/"pl10.json"
            m.write_text(json.dumps(dict(schema="FUTODDS_PL10_REBUILD_PLAN/v1",verdict="PASS",
                mode="APPLY",source="authorized PL-9 FEATURE_STORE",uses_futodds_api=False,
                writes_official_master=False,source_rows=8,
                artifacts=[dict(name=table.name,rows=8,bytes=table.stat().st_size,
                                sha256=hashlib.sha256(table.read_bytes()).hexdigest())])))
            h=hashlib.sha256(m.read_bytes()).hexdigest()
            cmd=[sys.executable,"-B",str(HERE/"e20_archive_audit.py"),"--repo",repo,"--candidate",c,
                 "--tree",t,"--ledger",str(d/"ledger.sqlite"),"--pl10-manifest",h,str(m),
                 "--pl10-month","2020-01"]
            def go(extra=()):
                return subprocess.run(cmd+list(extra),capture_output=True,text=True,timeout=30)
            a,b=go(),go()
            self.assertEqual((a.returncode,b.returncode),(0,0),(a.stderr,b.stderr))
            first,second=json.loads(a.stdout),json.loads(b.stdout)
            self.assertEqual((first["mode"],second["mode"]),("EXECUTED","REUSED"))
            self.assertEqual(first["result"],second["result"])
            result=first["result"]
            self.assertEqual(result["source_kind"],"PREMATCH_CSV_DERIVED_PL10")
            self.assertEqual((result["prepared_rows"],result["records_in_slice"],result["score_matches"]),(8,7,4))
            self.assertNotIn("snapshot_rows",result)
            mixed=go(["--manifest",h,str(m)])
            self.assertNotEqual(mixed.returncode,0)
            self.assertIn("must be run separately",mixed.stderr)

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
        report={"manifest_sha256":h,"input_rows_read":3,"records_in_slice":3,"comparisons_by_id":{"1":2},"failures_by_id":{"1":1},
                "abs_error_by_id":{"1":0.001},"matches_by_id":{"1":1},"cohorts_by_id":{"1":1},
                "distinct_score_matches":3,"seconds":0.01,"peak_mib":100,"abs_tol":1e-14,"rel_tol":4e-12}
        out=parse_report(json.dumps(report),h,3)
        self.assertEqual(out["formulas"]["1"]["state"],"DISCREPANCY")
        self.assertEqual(out["formulas"]["8"]["state"],"INPUT_MISSING")
        self.assertEqual(out["certified"],0)

if __name__=="__main__":
    unittest.main()
