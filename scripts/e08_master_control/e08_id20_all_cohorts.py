"""Bounded descriptive ID20 audit across all exact provisional PL10 cohorts."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import file_digest,sha256
import json
import os
from pathlib import Path
import re
import stat
from time import perf_counter

import e08_id20_empirical_totals as oracle
from e08_id20_empirical_totals import (
    ATOL, CANDIDATE, FORMULA_ID, GRIDS, MAX_ROWS, TREE,
    _git_blob, _score, compare_totals, verify_candidate_sources,
)

COLUMNS=("country","competition","season","kickoff","match_entity_id","entity_confidence",
         "is_tbc","is_primary","is_eval_eligible","status","home_goals","away_goals")
SCHEMA="e08-id20-private-receipts.v1"
TAXONOMY="EXACT_SOURCE_COUNTRY_COMPETITION_SEASON_PROVISIONAL"


def _bytes(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")


def _hash(value):
    return sha256(_bytes(value)).hexdigest()


def _id(value):
    return type(value) is str and 0<len(value)<=256 and value.strip()==value


def _kickoff(value):
    if not isinstance(value,datetime) or value.utcoffset() is None:
        return None
    try:
        # A storage-only ordering key, never publication evidence or cutoff.
        return value.astimezone(timezone.utc).isoformat(timespec="microseconds")
    except (ValueError,OverflowError):
        return None


def group_eligible(rows):
    """Match identity is provisional; repeated IDs anywhere fail closed."""
    candidates=[]
    source_ids=Counter()
    blocked=Counter()
    row_count=0
    for r in rows:
        row_count+=1
        key=r["match_entity_id"]
        if _id(key):
            source_ids[key]+=1
        if (r["is_primary"] is not True or r["is_eval_eligible"] is not True or
                r["status"]!="FT" or r["is_tbc"] is not False):
            blocked["NOT_PRIMARY_ELIGIBLE_FINAL"]+=1
            continue
        if not _id(key) or r["entity_confidence"]!="CERTAIN":
            blocked["UNRESOLVED_LOCAL_IDENTITY"]+=1
            continue
        cohort=tuple(r[k] for k in ("country","competition","season"))
        if not all(map(_id,cohort)):
            blocked["NO_EXACT_SOURCE_COHORT"]+=1
            continue
        kickoff=_kickoff(r["kickoff"])
        if kickoff is None:
            blocked["NO_RECORDED_SORT_CLOCK"]+=1
            continue
        h,a=r["home_goals"],r["away_goals"]
        if not _score(h,a):
            blocked["INVALID_FINAL_GOALS"]+=1
            continue
        candidates.append((cohort,kickoff,key,h,a))
    groups=defaultdict(list)
    for cohort,kickoff,key,h,a in candidates:
        if source_ids[key]!=1:
            blocked["DUPLICATE_LOCAL_ID_IN_FULL_INPUT"]+=1
        else:
            groups[cohort].append((kickoff,key,h,a))
    return groups, blocked, row_count


def chunks(groups,chunk_size=MAX_ROWS):
    if type(chunk_size) is not int or not 1<=chunk_size<=MAX_ROWS:
        raise ValueError("chunk size outside approved bounded limit")
    for cohort,records in sorted(groups.items()):
        ordered=sorted(records,key=lambda item:(item[0],item[1]))
        local_ids=[r[1] for r in ordered]
        if len(set(local_ids))!=len(local_ids):
            raise ValueError("repeated member not admissible")
        for idx,start in enumerate(range(0,len(ordered),chunk_size)):
            yield cohort,idx,ordered[start:start+chunk_size]


def _private_write(path, payload):
    p=Path(path)
    mode=p.parent.lstat().st_mode
    if not stat.S_ISDIR(mode) or mode&0o077:
        raise ValueError("use an owner-only private receipt directory")
    # New file only. Do not follow links or replace prior evidence.
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb") as file:
        file.write(payload)
        file.write(b"\n")


def audit(path,pin,receipts_path,*,chunk_size=MAX_ROWS):
    from pyarrow.parquet import ParquetFile

    if type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}",pin) is None:
        raise ValueError("expected private dataset SHA-256 required")
    start=perf_counter()
    blobs=verify_candidate_sources()
    scope_pins={"dataset_sha256":pin,"formula_id":FORMULA_ID,"source_candidate_sha":CANDIDATE,
                "source_candidate_tree":TREE,"verified_module_blobs":blobs,
                "independent_oracle_blob":_git_blob(oracle.__file__),
                "cohort_adapter_blob":_git_blob(__file__),"cohort_taxonomy":TAXONOMY,
                "chunk_size_limit":chunk_size,"grid_limits":list(GRIDS),"absolute_tolerance":ATOL}
    with Path(path).open("rb") as f:
        if file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("PL10 dataset pin mismatch")
        f.seek(0)
        parquet=ParquetFile(f)
        rows=(r for b in parquet.iter_batches(columns=COLUMNS,batch_size=8192,use_threads=False)
              for r in b.to_pylist())
        groups,blocked,total_rows=group_eligible(rows)
        if parquet.metadata.num_rows!=total_rows:
            raise ValueError("incomplete PL10 scan")
        f.seek(0)
        if file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("PL10 changed during audit")

    totals=Counter()
    hist=Counter()
    admitted_ids=set()
    receipts=[]
    max_error=0.
    for cohort,idx,records in chunks(groups,chunk_size):
        members={r[1] for r in records}
        if admitted_ids & members:
            raise ValueError("a fixture would be counted in multiple receipts")
        admitted_ids.update(members)
        scores=[(r[2],r[3]) for r in records]
        grid=[compare_totals(scores,g) for g in GRIDS]
        result={"bin_comparisons":sum(r["expected_bin_checks"] for r in grid),
                "discrepant_bins":sum(r["discrepant_bins"] for r in grid),
                "failed_grid_checks":sum(not r["tail_plus_bins_reconciles"] for r in grid),
                "grid_checks":grid}
        cohort_pin=_hash([pin,TAXONOMY,cohort])
        membership_pin=_hash([pin,cohort_pin,idx,records])
        rec={"cohort_sha256":cohort_pin,"membership_sha256":membership_pin,
             "chunk_ordinal":idx,"admitted_rows":len(records),**result}
        receipt={**rec,"receipt_sha256":_hash([scope_pins,rec])}
        receipts.append(receipt)
        totals["admitted_rows"]+=len(records)
        totals["chunks"]+=1
        totals["bin_comparisons"]+=result["bin_comparisons"]
        totals["discrepant_bins"]+=result["discrepant_bins"]
        totals["failed_grid_checks"]+=result["failed_grid_checks"]
        max_error=max(max_error,*(r["max_abs_error"] for r in grid))
        hist[str(len(records))]+=1
    if not receipts or totals["admitted_rows"]+sum(blocked.values())!=total_rows:
        raise ValueError("audit row accounting did not reconcile")
    manifest={"schema":SCHEMA,"scope_pins":scope_pins,"receipts":receipts,
              "aggregate_counts":dict(totals),"blocked_reasons":dict(blocked)}
    receipt_bytes=_bytes(manifest)
    _private_write(receipts_path,receipt_bytes)
    sizes=[len(v) for v in groups.values()]
    return {**scope_pins,"status":"PASS" if not (totals["discrepant_bins"] or totals["failed_grid_checks"]) else "FAIL",
            "scope":"EMPIRICAL_SCORE_TOTAL_IDENTITY_ONLY","input_rows":total_rows,
            "cohorts":len(groups),"cohorts_needing_split":sum(n>chunk_size for n in sizes),
            "singleton_cohorts":sum(n==1 for n in sizes),"min_cohort_rows":min(sizes),
            "max_cohort_rows":max(sizes),"max_chunk_rows":max(map(int,hist)),
            **dict(totals),"blocked_rows":sum(blocked.values()),"blocked_reasons":dict(blocked),
            "max_abs_error":max_error,"private_receipt_manifest_sha256":sha256(receipt_bytes+b"\n").hexdigest(),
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
