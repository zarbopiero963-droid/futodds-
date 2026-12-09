"""PR #43 ID22 local audit: exact ordered FT score cells and raw overflow."""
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

FORMULA_ID="22"
SYMBOL="ScoreMatrix.correct_score"
SPEC_BLOB="7ac25f887952716bdd1cabab38f045152a37703f"


def audit_exact_cells(scores,limit,*,atol=base.ATOL):
    """Use ordered raw-score Counter; compare bulk, point, and overflow scopes."""
    if type(limit) is not int or not 0<=limit<=16:
        raise ValueError("bounded score grid required")
    if type(scores) not in (tuple,list) or not 1<=len(scores)<=base.MAX_ROWS:
        raise ValueError("nonempty bounded score cohort required")
    n=len(scores)
    grid=np.zeros((limit+1,limit+1),dtype=np.int64)
    for h,a in scores:
        if not base._score(h,a):
            raise ValueError("verified nonnegative integer goal pairs required")
        if h<=limit and a<=limit:
            grid[h,a]+=1
    # Independent reference: raw record pairs, not cells read from the matrix.
    all_pairs=Counter(scores)
    expected={(h,a):Fraction(all_pairs[h,a],n) for h in range(limit+1) for a in range(limit+1)}
    outside=sum(count for (h,a),count in all_pairs.items() if h>limit or a>limit)
    tail=Fraction(outside,n)
    engine=base.markets.ScoreMatrix(grid.astype(float)/n,tail_mass=float(tail),renormalized=False)
    mapping=engine.correct_score()
    keys={f"{h}-{a}" for h,a in expected}
    bulk_bad=len((set(mapping)-{"other"})^keys)
    point_bad=0
    maximum_error=0.
    def numerical(v,truth):
        nonlocal maximum_error
        if type(v) not in (float,int) or not isfinite(v) or not 0<=v<=1:
            return False
        delta=abs(v-float(truth))
        maximum_error=max(maximum_error,delta)
        return delta<=atol

    for (h,a),truth in expected.items():
        key=f"{h}-{a}"
        if key in mapping:
            bulk_bad+=int(not numerical(mapping[key],truth))
        result=engine.correct_score(h,a)
        point_bad+=int(type(result) is not dict or set(result)!={"probability","in_grid"}
                       or result["in_grid"] is not True or not numerical(result["probability"],truth))

    # These are explicit out-of-grid lookup placeholders, never claims P=0.
    overflow_bad=0
    for h,a in ((limit+1,0),(0,limit+1)):
        marker=engine.correct_score(h,a)
        overflow_bad+=int(type(marker) is not dict or set(marker)!={"probability","in_grid"}
                          or marker["in_grid"] is not False or not numerical(marker["probability"],Fraction(0)))
    tail_ok=numerical(mapping.get("other"),tail)
    all_finite=all(type(v) in (float,int) and isfinite(v) for v in mapping.values())
    mass_ok=all_finite and abs(fsum(mapping.values())-1)<=atol
    return {"limit":limit,"bulk_ordered_cells":len(expected),"bulk_discrepant_cells":bulk_bad,
            "in_grid_point_queries":len(expected),"in_grid_point_failures":point_bad,
            "out_of_grid_placeholder_queries":2,"out_of_grid_placeholder_failures":overflow_bad,
            "tail_comparisons":1,"tail_failures":int(not tail_ok),
            "mass_reconciliations":1,"mass_reconciliation_failures":int(not mass_ok),
            "in_grid_rows":n-outside,"outside_grid_rows":outside,
            "distinct_observed_in_grid_pairs":sum(pair in all_pairs for pair in expected),
            "max_abs_error":maximum_error}


CHECK_KEYS=("bulk_ordered_cells","bulk_discrepant_cells","in_grid_point_queries","in_grid_point_failures",
            "out_of_grid_placeholder_queries","out_of_grid_placeholder_failures","tail_comparisons",
            "tail_failures","mass_reconciliations","mass_reconciliation_failures")
FAIL_KEYS=("bulk_discrepant_cells","in_grid_point_failures","out_of_grid_placeholder_failures",
           "tail_failures","mass_reconciliation_failures")


def audit(path,pin,receipts_path,*,chunk_size=base.MAX_ROWS):
    from pyarrow.parquet import ParquetFile

    if type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}",pin) is None:
        raise ValueError("expected private dataset SHA-256 required")
    start=perf_counter()
    blobs=base.verify_candidate_sources()
    scope_pins={"dataset_sha256":pin,"formula_id":FORMULA_ID,"formula_symbol":SYMBOL,
                "source_candidate_sha":base.CANDIDATE,"source_candidate_tree":base.TREE,
                "verified_module_blobs":blobs,"formula_spec_blob":SPEC_BLOB,
                "id22_adapter_blob":base._git_blob(__file__),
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
        grid=[audit_exact_cells(scores,g) for g in base.GRIDS]
        result={key:sum(r[key] for r in grid) for key in CHECK_KEYS}
        cohort_pin=route._hash([pin,route.TAXONOMY,cohort])
        membership_pin=route._hash([pin,cohort_pin,idx,records])
        rec={"cohort_sha256":cohort_pin,"membership_sha256":membership_pin,
             "chunk_ordinal":idx,"admitted_rows":len(records),**result,"grid_checks":grid}
        receipts.append({**rec,"receipt_sha256":route._hash([scope_pins,rec])})
        totals["admitted_rows"]+=len(records)
        max_chunk=max(max_chunk,len(records))
        totals["chunks"]+=1
        totals.update(result)
        for r in grid:
            g=by_grid[r["limit"]]
            g.update({k:r[k] for k in ("in_grid_rows","outside_grid_rows","distinct_observed_in_grid_pairs")})
        max_error=max(max_error,*(r["max_abs_error"] for r in grid))
    if (not receipts or totals["admitted_rows"]+sum(blocked.values())!=total_rows
            or any(g["in_grid_rows"]+g["outside_grid_rows"]!=totals["admitted_rows"] for g in by_grid.values())):
        raise ValueError("audit row accounting did not reconcile")
    manifest={"schema":"e08-id22-private-receipts.v1","scope_pins":scope_pins,"receipts":receipts,
              "aggregate_counts":dict(totals),"blocked_reasons":dict(blocked)}
    receipt_bytes=route._bytes(manifest)
    route._private_write(receipts_path,receipt_bytes)
    return {**scope_pins,"status":"PASS" if not any(totals[k] for k in FAIL_KEYS) else "FAIL",
            "scope":"EMPIRICAL_ORDERED_EXACT_SCORE_AND_RAW_TAIL_IDENTITY_ONLY","input_rows":total_rows,
            "cohorts":len(groups),"cohorts_needing_split":sum(len(r)>chunk_size for r in groups.values()),
            "max_chunk_rows":max_chunk,**dict(totals),"blocked_rows":sum(blocked.values()),
            "blocked_reasons":dict(blocked),"max_abs_error":max_error,
            "per_grid_included_and_excluded_raw_rows":{str(k):dict(v) for k,v in by_grid.items()},
            "private_receipt_manifest_sha256":sha256(receipt_bytes+b"\n").hexdigest(),
            "private_receipts_contain_only_hashes_not_raw_identities":True,"exported_cohort_ids":0,
            "fixture_ids_are_provisional":True,"top_n_evaluated":False,"predictive_validation":False,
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
