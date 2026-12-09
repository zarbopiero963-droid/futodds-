"""PR #43 ID23 unpatched Correct Score Top-N, retrospective PL10 inputs only."""
from argparse import ArgumentParser
from collections import Counter
from decimal import Decimal,localcontext
from functools import lru_cache
from hashlib import file_digest,sha256
import json
from math import fsum,isfinite
from pathlib import Path
import re
from time import perf_counter

from futodds.science import engines_prematch as engine
import e08_id20_all_cohorts as route
import e08_id20_empirical_totals as base

FORMULA_ID="23"
SYMBOL="correct_score_engine"
ENGINE_BLOB="e0486d4c65183743510879768e9a20b75b9b33f5"
SPEC_BLOB="7ac25f887952716bdd1cabab38f045152a37703f"
LABELS=tuple(f"{h}-{a}" for h in range(5) for a in range(5))+("AOH","AOA","AOD")
TOPS=(1,3,7,28)
MODEL="independent_poisson"
GRID=8
ATOL=3e-15
CHECKS=("full_bin_checks","full_bin_failures","overflow_bin_checks_included_in_full","overflow_bin_failures_included_in_full",
        "full_order_failures","full_mass_failures","top_n_queries","top_n_ranked_slots","top_n_order_failures",
        "top_n_mass_failures","mathematical_rank_failures","mathematical_near_tie_slots",
        "full_with_binary_ties","top_n_queries_covering_binary_ties","model_tail_not_a_label")
FAILS=("full_bin_failures","full_order_failures","full_mass_failures","top_n_order_failures",
       "top_n_mass_failures","mathematical_rank_failures")


def independent_masses(lh,la,grid):
    """High-precision finite joint atoms; no candidate helpers/labels."""
    if type(grid) is not int or not 0<=grid<=16 or not all(isfinite(x) and 0<=x<=100 for x in (lh,la)):
        raise ValueError("verified finite bounded means and grid required")
    with localcontext() as ctx:
        ctx.prec=85
        h=Decimal.from_float(float(lh))
        a=Decimal.from_float(float(la))
        def weights(mean):
            values=[Decimal(1)]
            for k in range(1,grid+1):
                values.append(values[-1]*mean/k)
            return values
        home,away=weights(h),weights(a)
        ref=dict.fromkeys(LABELS,Decimal(0))
        for i,wi in enumerate(home):
            for j,wj in enumerate(away):
                if i<=4 and j<=4:
                    key=f"{i}-{j}"
                elif i>j:
                    key="AOH"
                elif i<j:
                    key="AOA"
                else:
                    key="AOD"
                ref[key]+=wi*wj
        norm=sum(ref.values())
        # Raw unrepresented mass is not put into any of the 28 categories.
        tail=max(Decimal(0),Decimal(1)-(-(h+a)).exp()*norm)
        return {k:v/norm for k,v in ref.items()},tail


def top_audit(lh,la,grid=GRID):
    ref,tail=independent_masses(lh,la,grid)
    params={"model":MODEL,"max_goals":grid}
    full=engine.correct_score_engine(lh,la,**params)
    out=Counter(dict.fromkeys(CHECKS,0))
    out["full_bin_checks"]=28
    out["overflow_bin_checks_included_in_full"]=3
    out["full_order_failures"]=int(tuple(full)!=LABELS)
    out["model_tail_not_a_label"]=int(tail>0 and "other" not in full)
    max_error=0.
    valid_shape=set(full)==set(LABELS)
    valid_values=all(type(v) in (float,int) and isfinite(v) and 0<=v<=1 for v in full.values())
    if not valid_shape or not valid_values:
        out["full_bin_failures"]+=max(1,len(set(full)^set(LABELS)))
        out["full_mass_failures"]+=1
        return {**dict(out),"max_abs_error":max_error}
    for k,target in ref.items():
        delta=abs(full[k]-float(target))
        max_error=max(max_error,delta)
        if delta>ATOL:
            out["full_bin_failures"]+=1
            if k in ("AOH","AOA","AOD"):
                out["overflow_bin_failures_included_in_full"]+=1
    out["full_mass_failures"]+=int(abs(fsum(full.values())-1)>ATOL)
    binary_ties=Counter(full.values())
    out["full_with_binary_ties"]+=int(any(size>1 for size in binary_ties.values()))
    # Exact machine-value ties must follow the published category order.
    # This ordering oracle consumes full masses already compared separately
    # to independent Decimal atoms; it does not use any Top-N output.
    order=sorted(range(len(LABELS)),key=lambda i:(-full[LABELS[i]],i))
    reference=[LABELS[i] for i in order]
    for n in TOPS:
        top=engine.correct_score_engine(lh,la,top_n=n,**params)
        out["top_n_queries"]+=1
        out["top_n_ranked_slots"]+=n
        out["top_n_queries_covering_binary_ties"]+=int(any(binary_ties[full[k]]>1 for k in reference[:n]))
        out["top_n_order_failures"]+=int(tuple(top)!=tuple(reference[:n]))
        # No rescaling, not even a numerically near-equal recalculation.
        out["top_n_mass_failures"]+=sum(k not in full or v!=full[k] for k,v in top.items())
        unseen=set(LABELS)
        for k in top:
            if k not in unseen:
                out["mathematical_rank_failures"]+=1
                continue
            delta=max(ref[j] for j in unseen)-ref[k]
            if delta>2*Decimal(str(ATOL)):
                out["mathematical_rank_failures"]+=1
            elif delta>Decimal("1e-70"):
                out["mathematical_near_tie_slots"]+=1
            unseen.remove(k)
    return {**dict(out),"max_abs_error":max_error}


def audit(path,pin,receipts_path,*,chunk_size=base.MAX_ROWS):
    from pyarrow.parquet import ParquetFile

    if type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}",pin) is None:
        raise ValueError("expected private dataset SHA-256 required")
    start=perf_counter()
    blobs=base.verify_candidate_sources()
    if base._git_blob(engine.__file__)!=ENGINE_BLOB:
        raise ValueError("loaded Top-N engine does not match exact candidate")
    scope_pins={"dataset_sha256":pin,"formula_id":FORMULA_ID,"formula_symbol":SYMBOL,
                "source_candidate_sha":base.CANDIDATE,"source_candidate_tree":base.TREE,
                "verified_module_blobs":{**blobs,"engines_prematch":ENGINE_BLOB},"formula_spec_blob":SPEC_BLOB,
                "id23_adapter_blob":base._git_blob(__file__),"cohort_adapter_blob":base._git_blob(route.__file__),
                "shared_candidate_pin_guard_blob":base._git_blob(base.__file__),"cohort_taxonomy":route.TAXONOMY,
                "chunk_size_limit":chunk_size,"model":MODEL,"grid_limit":GRID,"rank_sizes":list(TOPS),
                "absolute_tolerance":ATOL}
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
    execution=Counter()
    receipts=[]
    admitted_ids=set()
    max_error=0.
    @lru_cache(maxsize=8192)
    def cached(h,a):
        result=top_audit(h,a)
        execution.update({k:v for k,v in result.items() if k in CHECKS})
        return result

    for cohort,idx,records in route.chunks(groups,chunk_size):
        members={r[1] for r in records}
        if admitted_ids & members:
            raise ValueError("a fixture would be counted in multiple receipts")
        admitted_ids.update(members)
        # Means depend on the same recorded final results: descriptive
        # empirical test inputs, expressly not pre-event model estimates.
        n=len(records)
        h=sum(r[2] for r in records)/n
        a=sum(r[3] for r in records)/n
        checks=cached(h,a)
        cohort_pin=route._hash([pin,route.TAXONOMY,cohort])
        membership_pin=route._hash([pin,cohort_pin,idx,records])
        rec={"cohort_sha256":cohort_pin,"membership_sha256":membership_pin,
             "chunk_ordinal":idx,"admitted_rows":n,"checks":checks}
        receipts.append({**rec,"receipt_sha256":route._hash([scope_pins,rec])})
        totals["admitted_rows"]+=n
        totals["chunks"]+=1
        totals.update({k:v for k,v in checks.items() if k in CHECKS})
        max_error=max(max_error,checks["max_abs_error"])
    if not receipts or totals["admitted_rows"]+sum(blocked.values())!=total_rows:
        raise ValueError("audit row accounting did not reconcile")
    manifest={"schema":"e08-id23-private-receipts.v1","scope_pins":scope_pins,"receipts":receipts,
              "aggregate_counts":dict(totals),"blocked_reasons":dict(blocked)}
    receipt_bytes=route._bytes(manifest)
    route._private_write(receipts_path,receipt_bytes)
    return {**scope_pins,"status":"PASS" if not any(totals[k] for k in FAILS) else "FAIL",
            "scope":"RETROSPECTIVE_EMPIRICAL_RATE_CONDITIONAL_TOP_N_IDENTITY_ONLY","input_rows":total_rows,
            "cohorts":len(groups),**dict(totals),"blocked_rows":sum(blocked.values()),
            "blocked_reasons":dict(blocked),"max_abs_error":max_error,
            "distinct_native_rate_pairs_executed":cached.cache_info().misses,
            "chunk_checks_reused_from_verified_identical_rates":cached.cache_info().hits,
            "distinct_native_execution_counts":dict(execution),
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
