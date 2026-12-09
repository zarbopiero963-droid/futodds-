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
import e08_id23_all_cohorts as score_top
import e08_id34_period_ratio as periods
import e08_id20_empirical_totals as base
from run_math_batch import CANDIDATE,TREE,anchored,execution_slot,private_state

STAGES={"20":totals,"21":difference,"22":exact_score,"23":score_top,"34":periods}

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
    expected_modules=base.verify_candidate_sources()
    if formula=="23":
        want.update(id23_adapter_blob=base._git_blob(score_top.__file__),
                    shared_candidate_pin_guard_blob=base._git_blob(base.__file__),
                    formula_spec_blob=score_top.SPEC_BLOB,model=score_top.MODEL,
                    grid_limit=score_top.GRID,rank_sizes=list(score_top.TOPS),
                    absolute_tolerance=score_top.ATOL)
        expected_modules={**expected_modules,"engines_prematch":base._git_blob(score_top.engine.__file__)}
        if expected_modules["engines_prematch"]!=score_top.ENGINE_BLOB:
            raise ValueError("loaded Top-N engine changed")
    if formula=="34":
        want.update(id34_adapter_blob=base._git_blob(periods.__file__),
                    formula_spec_blob=periods.SPEC_BLOB,absolute_tolerance=periods.ATOL,
                    prior_ht_share=str(periods.PRIOR_SHARE),prior_strength=str(periods.PRIOR_STRENGTH))
        expected_modules=periods._check_exact_code()
    if any(pins.get(k)!=v for k,v in want.items()):
        raise ValueError("receipt does not bind requested calculation")
    if pins["verified_module_blobs"]!=expected_modules:
        raise ValueError("loaded model identity changed")
    fail_keys=exact_score.FAIL_KEYS if formula=="22" else ("discrepant_bins","failed_grid_checks")
    checks="bulk_ordered_cells" if formula=="22" else "bin_comparisons"
    if formula=="23":
        fail_keys=(*score_top.FAILS,"overflow_bin_failures_included_in_full")
        checks="full_bin_checks"
    if formula=="34":
        fail_keys=periods.FAILS
        checks="rational_share_checks"
    if (len(rs)!=counts.get("chunks",len(rs)) or not rs or any(counts[k] for k in fail_keys)):
        raise ValueError("missing or discrepant empirical chunks")
    for r in rs:
        expected=totals._hash([pins,{k:v for k,v in r.items() if k!="receipt_sha256"}])
        if r["receipt_sha256"]!=expected:raise ValueError("chunk receipt content changed")
    if len({r["membership_sha256"] for r in rs})!=len(rs):
        raise ValueError("duplicate membership receipt")
    check_rows=[r["checks"] for r in rs] if formula in {"23","34"} else rs
    totals_to_verify=(checks,"top_n_queries",*fail_keys) if formula=="23" else (checks,)
    if formula=="34":
        totals_to_verify=periods.KEYS
    if (any(sum(r[key] for r in check_rows)!=counts[key] for key in totals_to_verify) or
        sum(r["admitted_rows"] for r in rs)!=counts["admitted_rows"]):raise ValueError("receipt counts mismatch")
    result={"records":counts["admitted_rows"],"checks":counts[checks],"blocks":len(rs)}
    if formula=="23":
        result["scope"]="REAL_RETROSPECTIVE_RATE_CONDITIONAL_TOP_N_ONLY"
        result["checks_label"]="COHORT_COVERAGE_INCLUDING_VERIFIED_RATE_REUSE"
        result["top_n_queries_covered"]=counts["top_n_queries"]
    if formula=="34":
        result["scope"]="ARCHIVAL_HT_FT_PERIOD_SHARE_IDENTITY_ONLY"
    return raw,result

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
