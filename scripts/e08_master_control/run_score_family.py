"""One E08 slot, sequential empirical-adapter stage, immutable evidence reuse."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

import e08_id20_all_cohorts as totals
import e08_id21_all_cohorts as difference
import e08_id22_all_cohorts as exact_score
import e08_id20_empirical_totals as base
from run_math_batch import CANDIDATE,TREE,anchored,execution_slot,private_state

STAGES={"20":totals,"21":difference,"22":exact_score}

def inspect_receipt(path,formula,parquet_sha):
    if path.is_symlink() or not path.is_file() or path.stat().st_mode&0o077:
        raise ValueError("unapproved private receipt")
    raw=path.read_bytes()
    if len(raw)>8_000_000:raise ValueError("oversized signed receipt")
    d=json.loads(raw)
    pins=d["scope_pins"];counts=d["aggregate_counts"];rs=d["receipts"]
    want={"formula_id":formula,"dataset_sha256":parquet_sha,"source_candidate_sha":CANDIDATE,
          "source_candidate_tree":TREE,"cohort_adapter_blob":base._git_blob(totals.__file__)}
    if formula=="20":want["independent_oracle_blob"]=base._git_blob(base.__file__)
    if formula=="21":want.update(id21_adapter_blob=base._git_blob(difference.__file__),shared_candidate_pin_guard_blob=base._git_blob(base.__file__))
    if formula=="22":want.update(id22_adapter_blob=base._git_blob(exact_score.__file__),shared_candidate_pin_guard_blob=base._git_blob(base.__file__))
    if any(pins.get(k)!=v for k,v in want.items()):
        raise ValueError("receipt does not bind requested calculation")
    if pins["verified_module_blobs"]!=base.verify_candidate_sources():
        raise ValueError("loaded model identity changed")
    fail_keys=exact_score.FAIL_KEYS if formula=="22" else ("discrepant_bins","failed_grid_checks")
    checks="bulk_ordered_cells" if formula=="22" else "bin_comparisons"
    if len(rs)!=counts["chunks"] or any(counts[k] for k in fail_keys):
        raise ValueError("missing or discrepant empirical chunks")
    for r in rs:
        expected=totals._hash([pins,{k:v for k,v in r.items() if k!="receipt_sha256"}])
        if r["receipt_sha256"]!=expected:raise ValueError("chunk receipt content changed")
    if len({r["membership_sha256"] for r in rs})!=len(rs):
        raise ValueError("duplicate membership receipt")
    if (sum(r[checks] for r in rs)!=counts[checks] or
        sum(r["admitted_rows"] for r in rs)!=counts["admitted_rows"]):raise ValueError("receipt counts mismatch")
    return raw,{"records":counts["admitted_rows"],"checks":counts[checks],"blocks":len(rs)}

def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parquet",type=Path,required=True);p.add_argument("--sha256",required=True)
    p.add_argument("--state",type=Path,required=True)
    p.add_argument("--import-receipt",nargs=3,action="append",default=[],metavar=("ID","PRIVATE_PATH","SHA256"))
    a=p.parse_args()
    state=private_state(a.state)
    anchored(a.parquet,a.sha256)
    seeds={k:(Path(s),pin) for k,s,pin in a.import_receipt}
    if set(seeds)-set(STAGES) or len(seeds)!=len(a.import_receipt):raise ValueError("invalid seed list")
    os.umask(0o077)
    try:
        with execution_slot(state):
            for formula,module in STAGES.items():
                target=state/("id"+formula+"-receipts.json")
                if target.exists():
                    raw,w=inspect_receipt(target,formula,a.sha256);mode="REUSED"
                else:
                    with tempfile.TemporaryDirectory(prefix=".e08-score-",dir=state) as d:
                        tmp=Path(d)/"receipt.json"
                        if formula in seeds:
                            source,pin=seeds[formula];anchored(source,pin)
                            raw,w=inspect_receipt(source,formula,a.sha256)
                            tmp.write_bytes(raw)
                            mode="IMPORTED_EXACT"
                        else:
                            module.audit(a.parquet,a.sha256,tmp)
                            raw,w=inspect_receipt(tmp,formula,a.sha256)
                            mode="EXECUTED"
                        with tmp.open("rb") as f:os.fsync(f.fileno())
                        os.link(tmp,target)
                        fd=os.open(state,os.O_DIRECTORY)
                        try:os.fsync(fd)
                        finally:os.close(fd)
                print(json.dumps({"id":formula,"mode":mode,"receipt_sha256":hashlib.sha256(raw).hexdigest(),
                                  "scope":"REAL_DESCRIPTIVE_EMPIRICAL_ONLY","certified":False,**w},sort_keys=True),flush=True)
    except BlockingIOError:
        print(json.dumps({"pr":43,"state":"BUSY_NO_DUPLICATE"}));return 75
    return 0
if __name__=="__main__":
    raise SystemExit(cli())
