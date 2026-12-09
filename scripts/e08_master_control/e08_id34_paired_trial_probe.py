"""Recheck immutable PL10 ID34 evidence with an explicitly uncommitted timing trial."""
import argparse
from hashlib import file_digest,sha256
import importlib.util
import json
from math import isclose
from pathlib import Path
import sys
from time import perf_counter

from e08_id20_empirical_totals import _git_blob,verify_candidate_sources,CANDIDATE,TREE
import e08_id20_all_cohorts as route

PL10_PIN="220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea"
OLD_RECEIPT_PIN="5a4e02a3bceffbe135d1af37efadb9ae71d20486f2c5f32b69c81d50509f72c8"
ORIGINAL_TIMING_BLOB="3a862d978f28844a40bada15d5390eec219369d5"
TRIAL_TIMING_BLOB="16d5d7abe8287e0e6b9fab41fddeb3301d743cba"


def _trial(path):
    import futodds.science as pkg
    from futodds.science import timing as prior
    if _git_blob(prior.__file__)!=ORIGINAL_TIMING_BLOB or _git_blob(path)!=TRIAL_TIMING_BLOB:
        raise ValueError("unexpected baseline or trial timing blob")
    name=prior.__name__
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    pkg.timing=module
    spec.loader.exec_module(module)
    return module


def _consumers(timing,h,a,pair,rates):
    early=timing.ht_score_matrix(h,a,**pair,max_goals=2)
    late=timing.second_half_score_matrix(h,a,**pair,max_goals=2)
    model=timing.second_half_goal_model(h,a,**pair,max_goals=2)
    home,away=timing.ht_ft_joint_matrix(h,a,**pair,max_ht_goals=2,max_ft_goals=2)
    shift=timing.ht_to_ft_transition(1,2,h,a,**pair,max_added=2)
    cases=((early.matrix[1,0]/early.matrix[0,0],rates["lambda_ht_home"]),
           (late.matrix[1,0]/late.matrix[0,0],rates["lambda_2h_home"]),
           (model["home_pmf"][1]/model["home_pmf"][0],rates["lambda_2h_home"]),
           (home[0,1]/home[0,0],rates["lambda_2h_home"]),
           (away[0,1]/away[0,0],rates["lambda_2h_away"]),
           (shift.matrix[2,2]/shift.matrix[1,2],rates["lambda_2h_home"]))
    return len(cases),sum(not isclose(actual,ref,rel_tol=4e-15,abs_tol=2e-15) for actual,ref in cases)


def check(parquet_path,old_receipt,trial,receipt_out):
    from pyarrow.parquet import ParquetFile

    start=perf_counter()
    verified=verify_candidate_sources()
    old_raw=Path(old_receipt).read_bytes()
    if sha256(old_raw).hexdigest()!=OLD_RECEIPT_PIN:
        raise ValueError("old private receipt pin mismatch")
    old=json.loads(old_raw)
    timing=_trial(trial)
    import e08_id34_period_ratio as adapter
    if adapter.timing is not timing:
        raise ValueError("trial module not used")
    expected=old["receipts"]
    with Path(parquet_path).open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=PL10_PIN:
            raise ValueError("pinned PL10 bytes required")
        f.seek(0)
        obj=ParquetFile(f)
        rows=(r for b in obj.iter_batches(columns=adapter.COLUMNS,batch_size=8192,use_threads=False)
              for r in b.to_pylist())
        groups,base_blocked,period_blocked,total,_=adapter.qualify_periods(rows)
        if obj.metadata.num_rows!=total:
            raise ValueError("incomplete PL10 scan")
        f.seek(0)
        if file_digest(f,"sha256").hexdigest()!=PL10_PIN:
            raise ValueError("PL10 changed during probe")
    signature={"source_candidate_base":CANDIDATE,"source_candidate_base_tree":TREE,
               "old_timing_blob":ORIGINAL_TIMING_BLOB,"uncommitted_trial_timing_blob":TRIAL_TIMING_BLOB,
               "independently_verified_unchanged_core_blobs":verified,
               "adapter_blob":_git_blob(adapter.__file__),"probe_blob":_git_blob(__file__),
               "dataset_sha256":PL10_PIN,"prior_receipt_manifest_sha256":OLD_RECEIPT_PIN}
    results=[]
    discrepancies=0
    share_checks=share_failures=rates_checks=rate_failures=consumer_checks=consumer_failures=0
    for (cohort,idx,records),prior in zip(route.chunks(groups),expected,strict=True):
        cohort_pin=route._hash([PL10_PIN,route.TAXONOMY,cohort])
        membership_pin=route._hash([PL10_PIN,cohort_pin,idx,records])
        if (prior["cohort_sha256"],prior["membership_sha256"],prior["chunk_ordinal"],prior["admitted_rows"]) != (
             cohort_pin,membership_pin,idx,len(records)):
            raise ValueError("new and old provenance do not match")
        compatible=[r[2:] for r in records]
        assessed=adapter.compare_periods(compatible)
        discrepancies+=int(assessed!=prior["checks"])
        share_checks+=assessed["rational_share_checks"]
        share_failures+=assessed["rational_share_failures"]
        early=[h+a for _,_,h,a in compatible]
        late=[(fh-h)+(fa-a) for fh,fa,h,a in compatible]
        est=timing.period_goal_ratio_model(early,late,prior_ht_share=.5,prior_strength=4)
        pair={k:est[k] for k in ("ht_share","second_half_share")}
        lh=sum(r[0] for r in compatible)/len(compatible)
        la=sum(r[1] for r in compatible)/len(compatible)
        rates=timing.period_lambdas(lh,la,**pair)
        references={"lambda_ht_home":lh*pair["ht_share"],"lambda_ht_away":la*pair["ht_share"],
                    "lambda_2h_home":lh*pair["second_half_share"],"lambda_2h_away":la*pair["second_half_share"]}
        rates_checks+=len(references)
        rate_failures+=sum(rates[k]!=v for k,v in references.items())
        if len(results)<32:
            n,failed=_consumers(timing,lh,la,pair,rates)
            consumer_checks+=n
            consumer_failures+=failed
        rec={"cohort_sha256":cohort_pin,"membership_sha256":membership_pin,
             "old_receipt_sha256":prior["receipt_sha256"],"admitted_rows":len(records),"checks":assessed}
        results.append({**rec,"trial_receipt_sha256":route._hash([signature,rec])})
    if sum(r["admitted_rows"] for r in results)+sum(base_blocked.values())+sum(period_blocked.values())!=total:
        raise ValueError("period row balance does not reconcile")
    private=route._bytes({"scope":"LOCAL_TRIAL_ID34_ARCHIVAL_ONLY","pins":signature,"receipts":results})
    route._private_write(receipt_out,private)
    return {**signature,"scope":"UNCOMMITTED_TIMING_TRIAL_ARCHIVAL_EQUIVALENCE_ONLY",
            "expected_chunks":len(expected),"prior_chunk_check_dictionaries_differing":discrepancies,
            "rational_share_checks":share_checks,"rational_share_failures":share_failures,
            "paired_rate_checks":rates_checks,"paired_rate_failures":rate_failures,
            "native_consumer_checks":consumer_checks,"native_consumer_failures":consumer_failures,
            "admitted_rows":sum(r["admitted_rows"] for r in results),
            "trial_receipt_manifest_sha256":sha256(private+b"\n").hexdigest(),
            "predictive_validation":False,"pit_attested":False,"certification":False,
            "elapsed_seconds":round(perf_counter()-start,3)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parquet",required=True)
    p.add_argument("--old-private-receipt",required=True)
    p.add_argument("--timing-trial",required=True)
    p.add_argument("--private-receipt-out",required=True)
    a=p.parse_args()
    result=check(a.parquet,a.old_private_receipt,a.timing_trial,a.private_receipt_out)
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(any(result[k] for k in ("prior_chunk_check_dictionaries_differing","rational_share_failures",
                                             "paired_rate_failures","native_consumer_failures")))
