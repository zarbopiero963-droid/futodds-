"""PR #43 ID21 local audit: signed empirical goal differences, never forecasts."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import file_digest,sha256
import json
from math import fsum,isfinite
from pathlib import Path
import re
from time import perf_counter

import numpy as np
import e08_id20_all_cohorts as route
import e08_id20_empirical_totals as base

FORMULA_ID="21"
SYMBOL="ScoreMatrix.goal_difference_distribution"
SIGNS=("negative","zero","positive")


def _sign(n):
    return "positive" if n>0 else "negative" if n<0 else "zero"


def audit_differences(scores,limit,*,atol=base.ATOL):
    """Compare signed bins against raw-record Counter, not grid diagonals."""
    if type(limit) is not int or not 0<=limit<=16:
        raise ValueError("bounded score grid required")
    if type(scores) not in (tuple,list) or not 1<=len(scores)<=base.MAX_ROWS:
        raise ValueError("nonempty bounded score cohort required")
    n=len(scores)
    counts=np.zeros((limit+1,limit+1),dtype=np.int64)
    for h,a in scores:
        if not base._score(h,a):
            raise ValueError("verified nonnegative integer goal pairs required")
        if h<=limit and a<=limit:
            counts[h,a]+=1
    cells=counts.astype(float)/n
    outside=sum(1 for h,a in scores if max(h,a)>limit)
    tail=Fraction(outside,n)
    engine=base.markets.ScoreMatrix(cells,tail_mass=float(tail),renormalized=False)
    actual=engine.goal_difference_distribution()
    # Independent reference from raw observations only. An outside row
    # sharing a difference with an inside row must not enter that bin.
    eligible=[h-a for h,a in scores if h<=limit and a<=limit]
    totals=Counter(eligible)
    expected={k:Fraction(totals[k],n) for k in range(-limit,limit+1)}
    discrepancy=len(set(actual)^set(expected))
    max_error=0.
    for k in actual.keys() & expected.keys():
        v=actual[k]
        if not isfinite(v) or not 0<=v<=1:
            discrepancy+=1
            continue
        delta=abs(v-float(expected[k]))
        max_error=max(max_error,delta)
        discrepancy+=int(delta>atol)
    mass_reconciles=(all(isfinite(v) for v in actual.values()) and
                     abs(fsum(actual.values())+float(tail)-1)<=atol)
    signs=Counter(_sign(v) for v in eligible)
    return {"limit":limit,"expected_bin_checks":len(expected),"discrepant_bins":discrepancy,
            "in_grid_signed_row_counts":{k:signs[k] for k in SIGNS},
            "in_grid":len(eligible),"outside_grid":outside,
            "tail_plus_bins_reconciles":mass_reconciles,"max_abs_error":max_error}


def audit(path,pin,receipts_path,*,chunk_size=base.MAX_ROWS):
    from pyarrow.parquet import ParquetFile

    if type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}",pin) is None:
        raise ValueError("expected private dataset SHA-256 required")
    start=perf_counter()
    blobs=base.verify_candidate_sources()
    scope_pins={"dataset_sha256":pin,"formula_id":FORMULA_ID,"formula_symbol":SYMBOL,
                "source_candidate_sha":base.CANDIDATE,"source_candidate_tree":base.TREE,
                "verified_module_blobs":blobs,"id21_adapter_blob":base._git_blob(__file__),
                "cohort_adapter_blob":base._git_blob(route.__file__),
                "shared_candidate_pin_guard_blob":base._git_blob(base.__file__),
                "cohort_taxonomy":route.TAXONOMY,"chunk_size_limit":chunk_size,
                "grid_limits":list(base.GRIDS),"absolute_tolerance":base.ATOL}
    with Path(path).open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("PL10 dataset pin mismatch")
        f.seek(0)
        parquet=ParquetFile(f)
        rows=(r for b in parquet.iter_batches(columns=route.COLUMNS,batch_size=8192,use_threads=False)
              for r in b.to_pylist())
        groups,blocked,total_rows=route.group_eligible(rows)
        if parquet.metadata.num_rows!=total_rows:
            raise ValueError("incomplete PL10 scan")
        f.seek(0)
        if file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("PL10 changed during audit")

    totals=Counter()
    full_signs=Counter()
    by_grid={g:Counter() for g in base.GRIDS}
    admitted_ids=set()
    receipts=[]
    max_error=0.
    max_chunk=0
    for cohort,idx,records in route.chunks(groups,chunk_size):
        members={r[1] for r in records}
        if admitted_ids & members:
            raise ValueError("a fixture would be counted in multiple receipts")
        admitted_ids.update(members)
        scores=[(r[2],r[3]) for r in records]
        full_signs.update(_sign(h-a) for h,a in scores)
        grid=[audit_differences(scores,g) for g in base.GRIDS]
        result={"bin_comparisons":sum(r["expected_bin_checks"] for r in grid),
                "discrepant_bins":sum(r["discrepant_bins"] for r in grid),
                "failed_grid_checks":sum(not r["tail_plus_bins_reconciles"] for r in grid),
                "grid_checks":grid}
        cohort_pin=route._hash([pin,route.TAXONOMY,cohort])
        membership_pin=route._hash([pin,cohort_pin,idx,records])
        rec={"cohort_sha256":cohort_pin,"membership_sha256":membership_pin,
             "chunk_ordinal":idx,"admitted_rows":len(records),**result}
        receipt={**rec,"receipt_sha256":route._hash([scope_pins,rec])}
        receipts.append(receipt)
        totals["admitted_rows"]+=len(records)
        max_chunk=max(max_chunk,len(records))
        totals["chunks"]+=1
        for key in ("bin_comparisons","discrepant_bins","failed_grid_checks"):
            totals[key]+=result[key]
        for r in grid:
            g=by_grid[r["limit"]]
            g.update(r["in_grid_signed_row_counts"])
            g["outside_grid"]+=r["outside_grid"]
        max_error=max(max_error,*(r["max_abs_error"] for r in grid))
    if (not receipts or totals["admitted_rows"]+sum(blocked.values())!=total_rows
            or sum(full_signs.values())!=totals["admitted_rows"]
            or any(sum(g.values())!=totals["admitted_rows"] for g in by_grid.values())):
        raise ValueError("audit row accounting did not reconcile")
    manifest={"schema":"e08-id21-private-receipts.v1","scope_pins":scope_pins,"receipts":receipts,
              "aggregate_counts":dict(totals),"blocked_reasons":dict(blocked)}
    receipt_bytes=route._bytes(manifest)
    route._private_write(receipts_path,receipt_bytes)
    return {**scope_pins,"status":"PASS" if not (totals["discrepant_bins"] or totals["failed_grid_checks"]) else "FAIL",
            "scope":"EMPIRICAL_SIGNED_SCORE_DIFFERENCE_IDENTITY_ONLY","input_rows":total_rows,
            "cohorts":len(groups),"cohorts_needing_split":sum(len(r)>chunk_size for r in groups.values()),
            "max_chunk_rows":max_chunk,**dict(totals),"blocked_rows":sum(blocked.values()),
            "blocked_reasons":dict(blocked),"max_abs_error":max_error,
            "all_admitted_signed_row_counts":{k:full_signs[k] for k in SIGNS},
            "per_grid_included_signed_row_counts_and_excluded_tail":
                {str(k):{x:g[x] for x in (*SIGNS,"outside_grid")} for k,g in by_grid.items()},
            "private_receipt_manifest_sha256":sha256(receipt_bytes+b"\n").hexdigest(),
            "private_receipts_contain_only_hashes_not_raw_identities":True,"exported_cohort_ids":0,
            "fixture_ids_are_provisional":True,"predictive_validation":False,
            "pit_attested":False,"certification":False,
            "elapsed_seconds":round(perf_counter()-start,3)}


if __name__=="__main__":
    a=ArgumentParser(description=__doc__)
    a.add_argument("--parquet",required=True)
    a.add_argument("--sha256",required=True)
    a.add_argument("--private-receipts",required=True)
    options=a.parse_args()
    result=audit(options.parquet,options.sha256,options.private_receipts)
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(result["status"]!="PASS")
