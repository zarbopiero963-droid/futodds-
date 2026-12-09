"""PR #43 ID34 matched archival HT/FT period-share audit, not a forecast."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import file_digest,sha256
import json
from math import isfinite
from pathlib import Path
import re
from time import perf_counter

from futodds.science import batch2_common,count_models,timing
import e08_id20_all_cohorts as route
import e08_id20_empirical_totals as base

FORMULA_ID="34"
SYMBOL="period_goal_ratio_model"
TIMING_BLOB="3a862d978f28844a40bada15d5390eec219369d5"
COUNT_BLOB="c60a3a537446e0989149d57aebbbe3c42674fa62"
COMMON_BLOB="66293ba133a8a1343440b284234739344a05e5d1"
CATALOG_BLOB="e5c7f1c888e44f0aa2fd42d01a66ba025bea17a1"
SPEC_BLOB="6fb17fae44b449f3b6d039c35cbf7173d92d82a9"
COLUMNS=(*route.COLUMNS,"ht_score","ht_home_goals","ht_away_goals")
PRIOR_SHARE=Fraction(1,2)
PRIOR_STRENGTH=Fraction(4)
ATOL=2e-15


def _check_exact_code():
    blobs=base.verify_candidate_sources()
    extra={"timing":(timing.__file__,TIMING_BLOB),
           "count_models":(count_models.__file__,COUNT_BLOB),
           "batch2_common":(batch2_common.__file__,COMMON_BLOB),
           "catalog_511":(Path(timing.__file__).parent/"data"/"catalog_511.json",CATALOG_BLOB)}
    for k,(p,expected) in extra.items():
        observed=base._git_blob(p)
        if observed!=expected:
            raise ValueError(f"{k} differs from exact candidate")
        blobs[k]=observed
    catalog=json.loads(Path(extra["catalog_511"][0]).read_text(encoding="utf-8"))
    slots=[s for s in catalog["slots"] if s["slot_id"]==FORMULA_ID]
    if (len(slots)!=1 or slots[0]["implementation_symbol"]!=SYMBOL or
            slots[0]["implementation_module"]!="futodds.science.timing"):
        raise ValueError("catalog does not identify this ID34 formula")
    return blobs


def _decode_ht(raw):
    if type(raw) is not str:
        return None
    h,sep,a=raw.partition("-")
    h,a=h.strip(),a.strip()
    if not sep or not (h.isdecimal() and a.isdecimal()) or max(len(h),len(a))>3:
        return None
    return int(h),int(a)


def qualify_periods(rows):
    metadata={}
    def watch():
        for r in rows:
            key=r["match_entity_id"]
            if route._id(key) and r["is_primary"] is True and r["is_eval_eligible"] is True:
                metadata[key]=r["ht_score"],r["ht_home_goals"],r["ht_away_goals"]
            yield r
    base_groups,base_blocked,total=route.group_eligible(watch())
    blocked=Counter()
    accepted={}
    for cohort,records in base_groups.items():
        selected=[]
        for kickoff,key,ft_h,ft_a in records:
            raw,h,a=metadata[key]
            if h is None and a is None:
                if raw is None or raw=="":
                    blocked["NO_HT_SOURCE_VALUE"]+=1
                elif type(raw) is str and raw.strip()=="-":
                    blocked["HT_SOURCE_DASH_SENTINEL"]+=1
                elif _decode_ht(raw) is None:
                    blocked["HT_SOURCE_NONCANONICAL"]+=1
                else:
                    blocked["HT_RAW_TYPED_MISMATCH"]+=1
                continue
            if _decode_ht(raw)!=(h,a) or not base._score(h,a):
                blocked["HT_RAW_TYPED_MISMATCH"]+=1
                continue
            if h>ft_h or a>ft_a:
                blocked["HT_EXCEEDS_FT_BY_TEAM"]+=1
                continue
            selected.append((kickoff,key,ft_h,ft_a,h,a))
        if selected:
            accepted[cohort]=selected
    return accepted,base_blocked,blocked,total,len(base_groups)


def compare_periods(records,*,prior_share=PRIOR_SHARE,prior_strength=PRIOR_STRENGTH):
    """Integer FT/HT provenance and independent rational pseudo-count oracles."""
    if type(records) not in (tuple,list) or not 1<=len(records)<=base.MAX_ROWS:
        raise ValueError("bounded nonempty archival cohort required")
    if type(prior_share) is not Fraction or not 0<prior_share<1 or type(prior_strength) is not Fraction or prior_strength<=0:
        raise ValueError("explicit rational smoothing prior required")
    early,late=[],[]
    sum_full=0
    sum_home_ht=sum_away_ht=0
    for ft_h,ft_a,h,a in records:
        if not (base._score(ft_h,ft_a) and base._score(h,a) and h<=ft_h and a<=ft_a):
            raise ValueError("explicit compatible HT/FT score pairs required")
        early.append(h+a)
        late.append((ft_h-h)+(ft_a-a))
        sum_full+=ft_h+ft_a
        sum_home_ht+=h
        sum_away_ht+=a
    output=timing.period_goal_ratio_model(early,late,prior_ht_share=float(prior_share),
                                          prior_strength=float(prior_strength))
    first=sum_home_ht+sum_away_ht
    second=sum_full-first
    denom=sum_full+prior_strength
    references=((first+prior_strength*prior_share)/denom,
                (second+prior_strength*(1-prior_share))/denom)
    max_error=0.
    failures=0
    for k,v in zip(("ht_share","second_half_share"),references):
        got=output.get(k)
        if type(got) not in (float,int) or not isfinite(got) or not 0<=got<=1:
            failures+=1
            continue
        d=abs(got-float(v))
        max_error=max(max_error,d)
        failures+=int(d>ATOL)
    miss_account=sum(output.get(k)!=v for k,v in (
        ("ht_goals",first),("second_half_goals",second),("n_matches",len(records))))
    miss_config=sum(output.get(k)!=v for k,v in (
        ("prior_ht_share",float(prior_share)),("prior_strength",float(prior_strength))))
    x,y=output.get("ht_share"),output.get("second_half_share")
    unit=type(x) in (float,int) and type(y) in (float,int) and isfinite(x) and isfinite(y) and abs(x+y-1)<=ATOL
    return {"rational_share_checks":2,"rational_share_failures":failures,"integer_accounting_checks":3,
            "integer_accounting_failures":miss_account,"prior_echo_checks":2,"prior_echo_failures":miss_config,
            "complement_checks":1,"complement_failures":int(not unit),
            "first_half_goals":first,"second_half_goals":second,"max_abs_error":max_error}


KEYS=("rational_share_checks","rational_share_failures","integer_accounting_checks","integer_accounting_failures",
      "prior_echo_checks","prior_echo_failures","complement_checks","complement_failures",
      "first_half_goals","second_half_goals")
FAILS=tuple(k for k in KEYS if k.endswith("_failures"))


def audit(path,pin,receipts_path,*,chunk_size=base.MAX_ROWS):
    from pyarrow.parquet import ParquetFile

    if type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}",pin) is None:
        raise ValueError("expected private dataset SHA-256 required")
    started=perf_counter()
    blobs=_check_exact_code()
    scope_pins={"dataset_sha256":pin,"formula_id":FORMULA_ID,"formula_symbol":SYMBOL,
                "source_candidate_sha":base.CANDIDATE,"source_candidate_tree":base.TREE,
                "verified_module_blobs":blobs,"formula_spec_blob":SPEC_BLOB,
                "id34_adapter_blob":base._git_blob(__file__),"cohort_adapter_blob":base._git_blob(route.__file__),
                "cohort_taxonomy":route.TAXONOMY,"chunk_size_limit":chunk_size,"absolute_tolerance":ATOL,
                "prior_ht_share":str(PRIOR_SHARE),"prior_strength":str(PRIOR_STRENGTH)}
    with Path(path).open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("PL10 dataset pin mismatch")
        f.seek(0)
        parquet=ParquetFile(f)
        rows=(r for b in parquet.iter_batches(columns=COLUMNS,batch_size=8192,use_threads=False)
              for r in b.to_pylist())
        groups,base_blocked,ht_blocked,total,base_groups=qualify_periods(rows)
        if parquet.metadata.num_rows!=total:
            raise ValueError("incomplete PL10 scan")
        f.seek(0)
        if file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("PL10 changed during audit")

    totals=Counter()
    receipts=[]
    member_ids=set()
    maximum_error=0.
    for cohort,idx,records in route.chunks(groups,chunk_size):
        members={r[1] for r in records}
        if members & member_ids:
            raise ValueError("repeated period membership")
        member_ids.update(members)
        result=compare_periods([r[2:] for r in records])
        cohort_pin=route._hash([pin,route.TAXONOMY,cohort])
        membership_pin=route._hash([pin,cohort_pin,idx,records])
        rec={"cohort_sha256":cohort_pin,"membership_sha256":membership_pin,
             "chunk_ordinal":idx,"admitted_rows":len(records),"checks":result}
        receipts.append({**rec,"receipt_sha256":route._hash([scope_pins,rec])})
        totals.update({k:result[k] for k in KEYS})
        totals["admitted_rows"]+=len(records)
        maximum_error=max(maximum_error,result["max_abs_error"])
    old_blocked=sum(base_blocked.values()); new_blocked=sum(ht_blocked.values())
    if not receipts or totals["admitted_rows"]+old_blocked+new_blocked!=total:
        raise ValueError("audit row accounting did not reconcile")
    manifest={"schema":"e08-id34-private-receipts.v1","scope_pins":scope_pins,"receipts":receipts,
              "aggregate_counts":dict(totals),"base_blocked_reasons":dict(base_blocked),
              "additional_period_blocked_reasons":dict(ht_blocked)}
    receipt_bytes=route._bytes(manifest)
    route._private_write(receipts_path,receipt_bytes)
    return {**scope_pins,"status":"PASS" if not any(totals[k] for k in FAILS) else "FAIL",
            "scope":"ARCHIVAL_HT_FT_PERIOD_SHARE_IDENTITY_ONLY","input_rows":total,
            "base_cohorts":base_groups,"cohorts":len(groups),"chunks":len(receipts),
            "cohorts_needing_split":sum(len(r)>chunk_size for r in groups.values()),**dict(totals),
            "base_admitted_rows":total-old_blocked,"base_blocked_rows":old_blocked,
            "additional_period_blocked_rows":new_blocked,"blocked_rows":old_blocked+new_blocked,
            "base_blocked_reasons":dict(base_blocked),"additional_period_blocked_reasons":dict(ht_blocked),
            "max_abs_error":maximum_error,"private_receipt_manifest_sha256":sha256(receipt_bytes+b"\n").hexdigest(),
            "private_receipts_contain_only_hashes_not_raw_identities":True,"exported_cohort_ids":0,
            "provider_regulation_or_timing_attested":False,"predictive_validation":False,
            "pit_attested":False,"certification":False,"live_enabled":False,
            "elapsed_seconds":round(perf_counter()-started,3)}


if __name__=="__main__":
    a=ArgumentParser(description=__doc__)
    a.add_argument("--parquet",required=True)
    a.add_argument("--sha256",required=True)
    a.add_argument("--private-receipts",required=True)
    options=a.parse_args()
    result=audit(options.parquet,options.sha256,options.private_receipts)
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(result["status"]!="PASS")
