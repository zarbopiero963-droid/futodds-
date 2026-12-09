"""Private offline incremental math replay over explicitly supplied normalized manifests."""
import argparse
from datetime import date
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import os
import re
import sqlite3
import stat
import subprocess
import sys
import tarfile
import tempfile

IDS=("1","2","8","QR04")
HEX=re.compile(r"[0-9a-f]{64}")
DAY=re.compile(r"partition_manifest__match_snapshots__(\d{4}-\d{2}-\d{2})\.json")
MAX_PARTS=128
MAX_PART_BYTES=256*1024*1024
MAX_ARCHIVE_BYTES=1024*1024*1024

def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def content_hash(path, expected_size):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != expected_size:
        raise ValueError("archive part missing, linked, or wrong size")
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def manifest_pin(path, expected, qa_entries):
    if not HEX.fullmatch(expected) or path.is_symlink() or not path.is_file():
        raise ValueError("expected manifest digest and regular file required")
    if path.stat().st_size > 128*1024:
        raise ValueError("oversized manifest")
    raw=path.read_bytes()
    if digest(raw)!=expected:
        raise ValueError("manifest digest mismatch")
    p=json.loads(raw)
    m=DAY.fullmatch(path.name)
    if m:
        day=date.fromisoformat(m.group(1)).isoformat()
        if p["logical_product"]!=f"match_snapshots__{day}.parquet" or p["partitioned"] is not True:
            raise ValueError("unsupported logical product")
        parts=p["parts"]
        product_manifest=False
    else:
        import pyarrow.parquet as pq
        if p.get("schema")!="PARQUET_MASTER_PRODUCTS_MANIFEST_V1" or p.get("DRIVE_RESTORE_PASS") is not True:
            raise ValueError("unsupported qualified products manifest")
        if qa_entries.get(path.name)!=p:
            raise ValueError("products manifest is not bound to the exact QA checkpoint")
        name=next(x for x in p["products"] if re.fullmatch(r"match_snapshots__\d{4}-\d{2}-\d{2}\.parquet",x["logical_name"]))
        day=date.fromisoformat(name["logical_name"][17:-8]).isoformat()
        raw_name=name["name"]
        if (not re.fullmatch(rf"match_snapshots__{day}__run_[0-9a-f.\-]+__sha256_[0-9a-f]{{64}}\.parquet", raw_name)
                or name.get("local_sha256")!=name.get("remote_sha256")
                or not all(name.get(k) is True for k in ("pass","immutable","DRIVE_RESTORE_PASS"))
                or name.get("run_id")!=p.get("run_id")
                or not HEX.fullmatch(name.get("local_sha256",""))
                or not raw_name.endswith("__sha256_"+name["local_sha256"]+".parquet")
                or type(name.get("bytes")) is not int or not 0<name["bytes"]<=MAX_PART_BYTES):
            raise ValueError("unqualified normalized QA product")
        f=path.parent/raw_name
        if content_hash(f,name["bytes"])!=name["local_sha256"]:
            raise ValueError("normalized QA product digest mismatch")
        rows=pq.ParquetFile(f).metadata.num_rows
        parts=[dict(name=raw_name,bytes=name["bytes"],sha256=name["local_sha256"],rows=rows,source_row_range=[0,rows-1])]
        p={"logical_rows":rows,"parts":parts}
        product_manifest=True
    if not isinstance(parts,list) or not 1<=len(parts)<=MAX_PARTS:
        raise ValueError("parts limit exceeded")
    names=set(); total=cursor=0
    for part in parts:
        name=part["name"]; size=part["bytes"]; rows=part["rows"]; h=part["sha256"]
        if ((not product_manifest and not re.fullmatch(rf"match_snapshots__{day}\.part-\d{{4}}\.parquet",name))
                or name in names or type(size) is not int or not 0<size<=MAX_PART_BYTES
                or type(rows) is not int or rows<=0 or not HEX.fullmatch(h)):
            raise ValueError("invalid bounded normalized part")
        if part["source_row_range"]!=[cursor,cursor+rows-1]:
            raise ValueError("non-contiguous part ranges")
        names.add(name);total+=size;cursor+=rows
        if total>MAX_ARCHIVE_BYTES or cursor>2_000_000:
            raise ValueError("archive resource limit exceeded")
        if content_hash(path.parent/name,size)!=h:
            raise ValueError("normalized part digest mismatch")
    if cursor!=p["logical_rows"]:
        raise ValueError("part row count mismatch")
    return day, cursor, {"logical_rows":cursor,"parts":parts,"source_manifest_sha256":expected}

PREMATCH_KIND="PREMATCH_CSV_DERIVED_PL10"
LIVE_KIND="LIVE_NORMALIZED_PARQUET"
MONTH=re.compile(r"[0-9]{4}-(?:0[1-9]|1[012])")

def pl10_pin(path, expected, month):
    if (not HEX.fullmatch(expected) or not MONTH.fullmatch(month) or path.is_symlink()
            or not path.is_file() or path.stat().st_size>512*1024):
        raise ValueError("invalid pinned PL-10 manifest or calendar month")
    raw=path.read_bytes()
    if digest(raw)!=expected:
        raise ValueError("PL-10 manifest digest mismatch")
    p=json.loads(raw)
    if (p.get("schema")!="FUTODDS_PL10_REBUILD_PLAN/v1" or p.get("verdict")!="PASS"
            or p.get("mode")!="APPLY" or p.get("source")!="authorized PL-9 FEATURE_STORE"
            or p.get("uses_futodds_api") is not False or p.get("writes_official_master") is not False):
        raise ValueError("unsupported PL-10 lineage")
    approved=[item for item in p["artifacts"] if item["name"]=="matches_prepared.parquet"]
    if len(approved)!=1:
        raise ValueError("ambiguous prepared data")
    part=approved[0]; rows=part["rows"]; size=part["bytes"]; h=part["sha256"]
    if (type(rows) is not int or not 1<=rows<=1_000_000 or rows!=p.get("source_rows")
            or type(size) is not int or not 1<=size<=MAX_PART_BYTES or not HEX.fullmatch(h)):
        raise ValueError("invalid prepared data bounds")
    if content_hash(path.parent/part["name"],size)!=h:
        raise ValueError("prepared data digest mismatch")
    return month,rows,dict(logical_rows=rows,parts=[part],source_manifest_sha256=expected,
                           source_kind=PREMATCH_KIND,source_month=month)


def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)

def parse_report(text, expected, rows, kind=LIVE_KIND):
    v=json.loads(text)
    if v["manifest_sha256"]!=expected or v.get("source_kind",LIVE_KIND)!=kind or v["input_rows_read"]!=rows:
        raise ValueError("kernel source coverage mismatch")
    seen=set(v["comparisons_by_id"])
    if not seen<=set(IDS):
        raise ValueError("unapproved formula ID")
    evidence={}
    for i in IDS:
        count=v["comparisons_by_id"].get(i,0)
        if i not in seen:
            evidence[i]={"state":"INPUT_MISSING","reason":"NO_ELIGIBLE_SCORE_COHORT_OR_SUPPORT","comparisons":0}
            continue
        bad=v["failures_by_id"][i]
        if type(count) is not int or type(bad) is not int or not 0<=bad<=count or count==0:
            raise ValueError("invalid comparison counters")
        evidence[i]={"state":"DISCREPANCY" if bad else "VERIFIED_REAL_ARITHMETIC",
                     "comparisons":count,"failed":bad,"max_abs_error":v["abs_error_by_id"][i],
                     "matches":v["matches_by_id"][i],"cohorts":v["cohorts_by_id"][i]}
    count_key="snapshot_rows" if kind==LIVE_KIND else "prepared_rows"
    return {count_key:rows,"source_kind":kind,"records_in_slice":v["records_in_slice"],"score_matches":v["distinct_score_matches"],"formulas":evidence,
            "seconds_kernel":v["seconds"],"peak_mib_kernel":v["peak_mib"],
            "tolerance":{"atol":v["abs_tol"],"rtol":v["rel_tol"]},"certified":0}

def load_qa_checkpoint(path, pin):
    if path.is_symlink() or not path.is_file() or path.stat().st_size>8*1024*1024:
        raise ValueError("invalid private QA checkpoint")
    body=path.read_bytes()
    if not HEX.fullmatch(pin) or digest(body)!=pin:
        raise ValueError("QA checkpoint digest mismatch")
    payload=json.loads(body)
    out={}
    for day in payload["committed"]:
        if not (day["DRIVE_RESTORE_PASS"] is True and day["CROSS_FILE_RECONSTRUCTION_PASS"] is True):
            continue
        x=day["drive_restore"]["manifest"]
        if x["name"] in out:
            raise ValueError("duplicate QA manifest")
        out[x["name"]]=x["payload"]
    return out

def private_db(path):
    if not path.parent.is_dir() or stat.S_IMODE(path.parent.stat().st_mode)&0o077:
        raise ValueError("ledger parent must be an owner-only directory")
    if path.is_symlink() or (path.exists() and (not path.is_file() or stat.S_IMODE(path.stat().st_mode)&0o077)):
        raise ValueError("ledger must be an owner-only regular SQLite file")
    db=sqlite3.connect(path)
    db.execute("PRAGMA synchronous=FULL")
    db.execute("CREATE TABLE IF NOT EXISTS evidence (run_key TEXT PRIMARY KEY, payload TEXT NOT NULL)")
    return db

def checked_tree(repo,candidate,tree):
    for x in (candidate,tree):
        if not re.fullmatch("[0-9a-f]{40}",x):
            raise ValueError("full candidate and tree required")
    actual=subprocess.check_output(["git","-C",str(repo),"rev-parse","--verify",candidate+"^{tree}"],text=True,timeout=10).strip()
    if actual!=tree:
        raise ValueError("candidate tree mismatch")

def restore_src(repo,candidate,dest):
    archive=subprocess.check_output(["git","-C",str(repo),"archive",candidate,"src/futodds"],timeout=20)
    import io
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        if any(not (m.isfile() or m.isdir()) for m in tar.getmembers()):
            raise ValueError("candidate source contains non-file members")
        tar.extractall(dest,filter="data")

def xg_evidence(db, *, attachment, manifest_sha, recipe, plugin, temporary, repo, src):
    """ID9 has its own receipt key: new xG does not re-run the four count formulas."""
    if attachment is None:
        return {"state":"INPUT_MISSING","reason":"NO_PINNED_XG_MEMBER","comparisons":0},src
    member_pin, path = attachment
    from e20_archive_xg import pin_member
    pin_member(path, member_pin)
    xg_pin=recipe|{"formula_id":"9","plugin_sha256":digest(plugin.read_bytes()),
                   "manifest_sha256":manifest_sha,"normalized_member_sha256":member_pin,
                   "source_kind":LIVE_KIND}
    key=digest(canonical(xg_pin).encode())
    db.execute("BEGIN IMMEDIATE")
    old=db.execute("SELECT payload FROM evidence WHERE run_key=?",(key,)).fetchone()
    if old:
        row=json.loads(old[0])
        mode="REUSED"
    else:
        if src is None:
            restore_src(repo,recipe["candidate"],temporary)
            src=Path(temporary)/"src"
        env=os.environ.copy()
        env.update(PYTHONPATH=str(src),PYTHONNOUSERSITE="1",OPENBLAS_NUM_THREADS="1",
                   OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1")
        proc=subprocess.run([sys.executable,"-B",str(plugin),"--member",str(Path(path).absolute()),
                             "--expected-sha256",member_pin],cwd=temporary,env=env,
                            capture_output=True,text=True,timeout=90,check=False)
        if proc.returncode not in (0,1):
            raise ValueError("pinned xG arithmetic run did not complete")
        row=json.loads(proc.stdout)
        if (row["formula_id"]!="9" or row["normalized_member_sha256"]!=member_pin
                or row["certified"]!=0 or row["xga_substitution_performed"] is not False
                or row["state"] not in ("VERIFIED_REAL_ARITHMETIC","INPUT_MISSING","DISCREPANCY")
                or (proc.returncode==1)!=(row["state"]=="DISCREPANCY")):
            raise ValueError("xG kernel report binding mismatch")
        if type(row["comparisons"]) is not int or type(row["failed"]) is not int or not (
                0 <= row["failed"] <= row["comparisons"]):
            raise ValueError("invalid xG evidence counts")
        db.execute("INSERT INTO evidence VALUES (?,?)",(key,canonical(row)))
        mode="EXECUTED"
    db.commit()
    return row|{"evidence_mode":mode,"run_key":key},src


def run(args):
    checked_tree(args.repo,args.candidate,args.tree)
    here=Path(__file__).resolve().parent
    kernel=here/"e20_archive_probability_kernel.py"
    recipe={"candidate":args.candidate,"tree":args.tree,"kernel_sha256":digest(kernel.read_bytes()),
            "runner_sha256":digest(Path(__file__).read_bytes()),"python":sys.version.split()[0],
            "packages":{k:md.version(k) for k in ("numpy","scipy","pyarrow")}}
    kind=PREMATCH_KIND if args.pl10_manifest else LIVE_KIND
    qa_entries=load_qa_checkpoint(Path(args.qa_checkpoint[1]),args.qa_checkpoint[0]) if args.qa_checkpoint else {}
    recipe["qa_checkpoint_sha256"]=args.qa_checkpoint[0] if args.qa_checkpoint else None
    os.umask(0o077)
    bad=False
    src=None
    attachments={}
    for manifest_pin_sha, member_pin, path in args.xg_member:
        if (not HEX.fullmatch(manifest_pin_sha) or not HEX.fullmatch(member_pin)
                or manifest_pin_sha in attachments):
            raise ValueError("invalid or duplicate explicit xG member binding")
        attachments[manifest_pin_sha]=(member_pin,path)
    if not set(attachments) <= {entry[0] for entry in (args.manifest or ())}:
        raise ValueError("xG attachment does not belong to an admitted LIVE manifest")
    plugin=here/"e20_archive_xg.py"
    with tempfile.TemporaryDirectory(dir=args.ledger.absolute().parent) as tmp, private_db(args.ledger) as db:
        for expected,manifest in ([args.pl10_manifest] if args.pl10_manifest else args.manifest):
            try:
                if kind==PREMATCH_KIND:
                    day,rows,plan=pl10_pin(Path(manifest),expected,args.pl10_month)
                else:
                    day,rows,plan=manifest_pin(Path(manifest),expected,qa_entries)
                pin=recipe|{"manifest_sha256":expected,"source_kind":kind,"source_month":args.pl10_month}
                key=digest(canonical(pin).encode())
                # Serialize publication and replay decision across local runners.
                db.execute("BEGIN IMMEDIATE")
                row=db.execute("SELECT payload FROM evidence WHERE run_key=?",(key,)).fetchone()
                if row:
                    result=json.loads(row[0]); mode="REUSED"
                else:
                    if src is None:
                        restore_src(args.repo,args.candidate,tmp)
                        src=Path(tmp)/"src"
                    env=os.environ.copy()
                    env.update(PYTHONPATH=str(src),PYTHONNOUSERSITE="1",OPENBLAS_NUM_THREADS="1",
                               OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1")
                    plan_path=Path(tmp)/"normalized-plan.json"
                    plan_path.write_text(canonical(plan))
                    proc=subprocess.run([sys.executable,"-B",str(kernel),str(plan_path),str(Path(manifest).absolute().parent)],
                                        cwd=tmp,env=env,capture_output=True,text=True,timeout=90,check=True)
                    result=parse_report(proc.stdout,expected,rows,kind)|{"pins":pin}
                    db.execute("INSERT INTO evidence VALUES (?,?)",(key,canonical(result)))
                    mode="EXECUTED"
                db.commit()
                if kind==LIVE_KIND:
                    try:
                        xg, src=xg_evidence(db,attachment=attachments.get(expected),manifest_sha=expected,
                                             recipe=recipe,plugin=plugin,temporary=tmp,repo=args.repo,src=src)
                    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError,sqlite3.Error):
                        db.rollback()
                        xg={"state":"NOT_VERIFIED","reason":"XG_MEMBER_OR_KERNEL_NOT_QUALIFIED","comparisons":0}
                    result=result|{"formulas":result["formulas"]|{"9":xg}}
                print(canonical({"day":day,"mode":mode,"run_key":key,"result":result}))
                bad |= any(e["state"] in ("DISCREPANCY","NOT_VERIFIED") for e in result["formulas"].values())
            except (OSError,ValueError,TypeError,KeyError,StopIteration,subprocess.SubprocessError,sqlite3.Error) as exc:
                db.rollback()
                print(canonical({"manifest_sha256":expected,"mode":"NOT_VERIFIED",
                                 "failure_class":type(exc).__name__}))
                bad=True
    return int(bad)

def load_inventory(pin, path, archive_root):
    root=Path(archive_root).resolve(strict=True)
    file=Path(path)
    if file.is_symlink() or not file.is_file() or file.stat().st_size>64*1024:
        raise ValueError("invalid bounded inventory")
    raw=file.read_bytes()
    if not HEX.fullmatch(pin) or digest(raw)!=pin:
        raise ValueError("inventory digest mismatch")
    inventory=json.loads(raw)
    if set(inventory)!={"schema","manifests"} or inventory["schema"]!="FUTODDS_LOCAL_ARCHIVE_INVENTORY_V1":
        raise ValueError("invalid inventory schema")
    entries=inventory["manifests"]
    if not isinstance(entries,list) or not 1<=len(entries)<=16:
        raise ValueError("inventory manifest limit")
    out=[]; seen=set()
    for entry in entries:
        if set(entry)!={"sha256","relative_path"} or not HEX.fullmatch(entry["sha256"]):
            raise ValueError("invalid inventory entry")
        candidate=Path(entry["relative_path"])
        if candidate.is_absolute() or ".." in candidate.parts or not candidate.parts or candidate in seen:
            raise ValueError("unsafe or duplicate inventory entry")
        seen.add(candidate)
        joined=root/candidate
        if not joined.resolve().is_relative_to(root):
            raise ValueError("inventory path escapes archive root")
        out.append((entry["sha256"],joined))
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--candidate",required=True)
    parser.add_argument("--tree",required=True)
    parser.add_argument("--ledger",type=Path,required=True)
    parser.add_argument("--manifest",action="append",nargs=2,metavar=("SHA256","FILE"))
    parser.add_argument("--inventory",nargs=3,metavar=("SHA256","FILE","ARCHIVE_ROOT"))
    parser.add_argument("--qa-checkpoint",nargs=2,metavar=("SHA256","FILE"))
    parser.add_argument("--pl10-manifest",nargs=2,metavar=("SHA256","FILE"))
    parser.add_argument("--pl10-month")
    parser.add_argument("--xg-member",action="append",nargs=3,default=[],
                        metavar=("LIVE_MANIFEST_SHA256","MEMBER_SHA256","FILE"))
    args=parser.parse_args()
    if args.pl10_manifest:
        if args.pl10_month is None or not MONTH.fullmatch(args.pl10_month):
            parser.error("--pl10-manifest requires a valid --pl10-month YYYY-MM")
        if args.manifest or args.inventory or args.qa_checkpoint or args.xg_member:
            parser.error("PL-10 and LIVE inputs must be run separately")
        return run(args)
    if args.pl10_month:
        parser.error("--pl10-month requires --pl10-manifest")
    if bool(args.manifest)==bool(args.inventory):
        parser.error("use either --manifest entries or --inventory, not both")
    if args.inventory:
        args.manifest=load_inventory(*args.inventory)
    if not 1<=len(args.manifest)<=16:
        parser.error("one to sixteen manifests per batch")
    return run(args)
if __name__=="__main__":
    raise SystemExit(main())
