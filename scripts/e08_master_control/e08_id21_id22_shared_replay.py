"""One immutable PL10 read for ID21 and ID22, with private durable reuse."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
from time import perf_counter

import pyarrow as pa
from pyarrow.parquet import ParquetFile

from futodds.science import distributions,markets,scoring
import e08_id20_all_cohorts as route
import e08_id20_empirical_totals as base
import e08_id21_all_cohorts as id21
import e08_id22_all_cohorts as id22

HEAD="7a525bda3beab1f48a7e3169f34a7bc84b07176d"
SPEC_BLOB="7ac25f887952716bdd1cabab38f045152a37703f"
NATIVE={"markets":"e5f6f996ad58b28f60569bbd86b1b8330c2bd59c",
        "distributions":"37ce451b21b5f593bb35c0bcd134ecb5f27717d8",
        "scoring":"ab7a9bc70aa2dcc4062764b88e47628a94fc985c"}
ORACLES={"candidate_pin_helpers":"6ec46395fdf0642bb4d4a90658f40ffe0b929eeb",
         "cohort_adapter":"370c2e82939d3aa1ef587964a2f72cc68cbb62de",
         "ID21":"a6defa182df895bdc48afbb5bf6cf9c420c34f28",
         "ID22":"e094d70e8cdc77fbd64049ce104fdb906e67e010"}
MAX_ARCHIVE=128*1024*1024
MAX_RECEIPT=32*1024*1024
SCHEMA="e08-id21-id22-shared-archive-receipts.v1"
HEX=re.compile(r"[a-f0-9]{64}")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _is_pin(v):
    return type(v) is str and HEX.fullmatch(v) is not None


def scope(pin,chunk_size):
    if not _is_pin(pin) or type(chunk_size) is not int or not 1<=chunk_size<=base.MAX_ROWS:
        raise ValueError("archive pin and bounded chunk size are required")
    native={m.__name__.rsplit(".",1)[-1]:base._git_blob(m.__file__)
            for m in (markets,distributions,scoring)}
    oracles={tag:base._git_blob(mod.__file__) for tag,mod in
             (("candidate_pin_helpers",base),("cohort_adapter",route),("ID21",id21),("ID22",id22))}
    if native!=NATIVE or oracles!=ORACLES:
        raise ValueError("loaded native code or established oracle differs from its pin")
    return {"candidate_sha":HEAD,"native_module_blobs":native,"prior_oracle_blobs":oracles,
            "formula_spec_blob":SPEC_BLOB,"archive_sha256":pin,"harness_blob":base._git_blob(__file__),
            "grid_limits":list(base.GRIDS),"absolute_tolerance":base.ATOL,"chunk_size_limit":chunk_size,
            "cohort_taxonomy":route.TAXONOMY,"columns":list(route.COLUMNS),"formula_ids":["21","22"]}


def _private_directory(p):
    fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    info=os.fstat(fd)
    if not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.geteuid() or info.st_mode&0o077:
        os.close(fd)
        raise ValueError("require the current owner's private receipt directory")
    return fd


def _read_receipt(directory,name):
    fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=directory)
    with os.fdopen(fd,"rb") as f:
        info=os.fstat(f.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid!=os.geteuid() or info.st_mode&0o077
                or not 0<info.st_size<=MAX_RECEIPT):
            raise ValueError("invalid owner-only receipt")
        payload=f.read(MAX_RECEIPT+1)
        if len(payload)!=info.st_size:
            raise ValueError("invalid receipt size")
    return payload


def _publish_receipt(directory,name,payload):
    # Same-directory exclusive staging followed by a no-overwrite hard link.
    # No final name becomes visible until the complete payload is durable.
    if len(payload)>MAX_RECEIPT:
        raise ValueError("bounded receipt size exceeded")
    temp=".candidate-"+secrets.token_hex(16)
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=directory)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.link(temp,name,src_dir_fd=directory,dst_dir_fd=directory,follow_symlinks=False)
        os.fsync(directory)
    finally:
        os.unlink(temp,dir_fd=directory)
        os.fsync(directory)


def _archive_once(path,pin,counters):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    counters["archive_file_opens"]+=1
    with os.fdopen(fd,"rb") as f:
        st=os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or not 0<st.st_size<=MAX_ARCHIVE:
            raise ValueError("private archive exceeds bounded immutable-buffer reader")
        blob=f.read(MAX_ARCHIVE+1)
        counters["archive_full_read_calls"]+=1
        if not 0<len(blob)<=MAX_ARCHIVE or len(blob)!=st.st_size or _sha(blob)!=pin:
            raise ValueError("archive pin mismatch")
    # The checksum and parquet decoder use the same immutable bytes; no
    # filesystem second pass or possibility of replacing them after hashing.
    file=ParquetFile(pa.BufferReader(blob))
    reader=file.iter_batches(columns=route.COLUMNS,batch_size=8192,use_threads=False)
    counters["shared_parquet_scans"]+=1
    rows=(r for b in reader for r in b.to_pylist())
    groups,blocked,total=route.group_eligible(rows)
    if file.metadata.num_rows!=total:
        raise ValueError("incomplete PL10 scan")
    counters["archive_bytes_read"]=len(blob)
    return groups,blocked,total


def _evaluate(groups,blocked,total,pins):
    n21,n22=Counter(),Counter()
    max21=max22=0.
    receipts=[]
    all_members=set()
    admitted=0
    for cohort,idx,records in route.chunks(groups,pins["chunk_size_limit"]):
        members={r[1] for r in records}
        if all_members & members:
            raise ValueError("duplicate membership across chunks")
        all_members.update(members)
        scores=[(r[2],r[3]) for r in records]
        a=[id21.audit_differences(scores,k) for k in base.GRIDS]
        b=[id22.audit_exact_cells(scores,k) for k in base.GRIDS]
        for r in a:
            n21["bin_comparisons"]+=r["expected_bin_checks"]
            n21["discrepant_bins"]+=r["discrepant_bins"]
            n21["tail_plus_bins_checks"]+=1
            n21["tail_plus_bins_failures"]+=int(not r["tail_plus_bins_reconciles"])
            max21=max(max21,r["max_abs_error"])
        for r in b:
            n22.update({k:r[k] for k in id22.CHECK_KEYS})
            max22=max(max22,r["max_abs_error"])
        cohort_pin=route._hash([pins["archive_sha256"],route.TAXONOMY,cohort])
        member_pin=route._hash([pins["archive_sha256"],cohort_pin,idx,records])
        rec={"cohort_sha256":cohort_pin,"membership_sha256":member_pin,"chunk_ordinal":idx,
             "admitted_rows":len(records),"ID21":a,"ID22":b}
        receipts.append({**rec,"receipt_sha256":route._hash([pins,rec])})
        admitted+=len(records)
    if not receipts or admitted+sum(blocked.values())!=total:
        raise ValueError("admissibility counts did not reconcile")
    summary={"input_rows":total,"admitted_rows":admitted,"blocked_rows":sum(blocked.values()),
             "blocked_reasons":dict(blocked),"provisional_cohorts":len(groups),"shared_chunks":len(receipts),
             "membership_chain_sha256":route._hash([(r["cohort_sha256"],r["chunk_ordinal"],r["membership_sha256"],r["admitted_rows"])
                                                   for r in receipts]),
             "ID21":{**dict(n21),"max_abs_error":max21,
                     "status":"FAIL" if n21["discrepant_bins"] or n21["tail_plus_bins_failures"] else "PASS"},
             "ID22":{**dict(n22),"max_abs_error":max22,
                     "status":"FAIL" if any(n22[k] for k in id22.FAIL_KEYS) else "PASS"},
             "exported_identities":0,"top_n_evaluated":False,"pit_attested":False,
             "predictive_validation":False,"certification":False}
    return {"schema":SCHEMA,"pins":pins,"summary":summary,"receipts":receipts}


def run(archive_path,pin,receipt_path,*,reuse_sha256=None,chunk_size=base.MAX_ROWS):
    """Reuse only an independently retained prior digest with exact scope pins."""
    p=Path(receipt_path)
    pins=scope(pin,chunk_size)
    counters=dict(archive_file_opens=0,archive_full_read_calls=0,shared_parquet_scans=0,archive_bytes_read=0)
    started=perf_counter()
    directory=_private_directory(p.parent)
    try:
        if reuse_sha256 is not None:
            if not _is_pin(reuse_sha256):
                raise ValueError("verified receipt SHA-256 required")
            payload=_read_receipt(directory,p.name)
            if _sha(payload)!=reuse_sha256:
                raise ValueError("receipt digest mismatch")
            manifest=json.loads(payload)
            if manifest.get("schema")!=SCHEMA or manifest.get("pins")!=pins:
                raise ValueError("receipt scope, code, or input pin changed")
            mode="REUSED_VERIFIED_RECEIPT"
        else:
            try:
                os.stat(p.name,dir_fd=directory,follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                raise ValueError("existing receipt requires explicit SHA-verified reuse")
            groups,blocked,total=_archive_once(archive_path,pin,counters)
            manifest=_evaluate(groups,blocked,total,pins)
            payload=route._bytes(manifest)+b"\n"
            _publish_receipt(directory,p.name,payload)
            mode="FRESH_SHARED_ARCHIVE_READ"
    finally:
        os.close(directory)
    return {"scope":"EMPIRICAL_ID21_ID22_SHARED_ARCHIVE_ONLY","run_mode":mode,
            "pins":pins,"archive_io_this_run":counters,"receipt_sha256":_sha(payload),
            "summary":manifest["summary"],"elapsed_seconds":round(perf_counter()-started,3)}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--parquet",required=True)
    p.add_argument("--sha256",required=True)
    p.add_argument("--private-receipt",required=True)
    p.add_argument("--reuse-receipt-sha256")
    a=p.parse_args()
    result=run(a.parquet,a.sha256,a.private_receipt,reuse_sha256=a.reuse_receipt_sha256)
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(any(result["summary"][k]["status"]!="PASS" for k in ("ID21","ID22")))
