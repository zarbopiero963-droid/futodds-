"""PR #43 ID20 offline audit: empirical FT totals over bounded raw score grids."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import file_digest,sha1
import json
from math import fsum,isfinite
from pathlib import Path
import re
from time import perf_counter

import numpy as np
from futodds.science import distributions,markets,scoring

FORMULA_ID="20"
CANDIDATE="1bf69fc3cc6ac306c6d7e86df875cb4d6bdde18a"
TREE="798dfbd75cbbd79d5fe9dac02d6e0d313e8e78aa"
BLOBS={"markets":"e5f6f996ad58b28f60569bbd86b1b8330c2bd59c",
       "distributions":"34c1a0fc11b06ef6b0ac3428b4e0cb14623dc066",
       "scoring":"ab7a9bc70aa2dcc4062764b88e47628a94fc985c"}
COHORT=("Italy","Serie A")
COLUMNS=("country","competition","match_entity_id","entity_confidence","is_tbc","is_primary",
         "is_eval_eligible","status","home_goals","away_goals")
GRIDS=(0,2,4,8)
MAX_ROWS=2000
ATOL=2e-15


def _git_blob(path):
    raw=Path(path).read_bytes()
    # Git's SHA-1 object identity, not a standalone security attestation.
    return sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()


def verify_candidate_sources():
    observed={mod.__name__.rsplit(".",1)[-1]:_git_blob(mod.__file__)
              for mod in (markets,distributions,scoring)}
    if observed!=BLOBS:
        raise ValueError("loaded formula modules do not match exact candidate")
    return observed


def _score(h,a):
    return all(type(g) is int and 0<=g<=100 for g in (h,a))


def admitted(rows):
    """Fixed descriptive cohort, not a qualified historical benchmark split."""
    groups={}
    blocked=Counter()
    scanned=0
    for r in rows:
        if (r["country"],r["competition"])!=COHORT:
            continue
        scanned+=1
        if scanned>MAX_ROWS:
            raise ValueError("cohort exceeds declared bounded audit")
        if (r["is_primary"] is not True or r["is_eval_eligible"] is not True or
                r["status"]!="FT" or r["is_tbc"] is not False):
            blocked["NOT_PRIMARY_ELIGIBLE_FINAL"]+=1
            continue
        key=r["match_entity_id"]
        if (r["entity_confidence"]!="CERTAIN" or type(key) is not str or not key or key.strip()!=key):
            blocked["UNRESOLVED_LOCAL_IDENTITY"]+=1
            continue
        score=r["home_goals"],r["away_goals"]
        if not _score(*score):
            blocked["INVALID_FINAL_GOALS"]+=1
            continue
        groups.setdefault(key,[]).append(score)
    out=[]
    for group in groups.values():
        if len(group)==1:
            out.append(group[0])
        else:
            blocked["DUPLICATE_LOCAL_IDENTITY"]+=len(group)
    return out,dict(blocked)


def compare_totals(scores,limit,*,atol=ATOL):
    """Compare every ID20 bin with Fraction counts directly from source scores."""
    if type(limit) is not int or not 0<=limit<=16:
        raise ValueError("bounded score grid required")
    if type(scores) not in (tuple,list) or not 1<=len(scores)<=MAX_ROWS:
        raise ValueError("nonempty bounded score cohort required")
    n=len(scores)
    counts=np.zeros((limit+1,limit+1),dtype=np.int64)
    for h,a in scores:
        if not _score(h,a):
            raise ValueError("verified nonnegative integer goal pairs required")
        if h<=limit and a<=limit:
            counts[h,a]+=1
    cells=counts.astype(float)/n
    outside=sum(1 for h,a in scores if max(h,a)>limit)
    tail=Fraction(outside,n)
    engine=markets.ScoreMatrix(cells,tail_mass=float(tail),renormalized=False)
    actual=engine.goal_count_distribution()
    # Independent reference: raw record totals, not matrix diagonals or
    # the candidate output. Out-of-grid matches never enter a visible bin.
    eligible=[h+a for h,a in scores if h<=limit and a<=limit]
    totals=Counter(eligible)
    expected={k:Fraction(totals[k],n) for k in range(2*limit+1)}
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
    return {"limit":limit,"expected_bin_checks":len(expected),"discrepant_bins":discrepancy,
            "in_grid":len(eligible),"outside_grid":outside,"tail_plus_bins_reconciles":mass_reconciles,
            "max_abs_error":max_error}


def audit(path,pin):
    from pyarrow.parquet import ParquetFile

    if type(pin) is not str or re.fullmatch(r"[a-f0-9]{64}",pin) is None:
        raise ValueError("expected private dataset SHA-256 required")
    start=perf_counter()
    blobs=verify_candidate_sources()
    with Path(path).open("rb") as f:
        data_sha=file_digest(f,"sha256").hexdigest()
        if data_sha!=pin:
            raise ValueError("PL10 dataset pin mismatch")
        f.seek(0)
        parquet=ParquetFile(f)
        rows=(r for b in parquet.iter_batches(columns=COLUMNS,batch_size=8192,use_threads=False)
              for r in b.to_pylist())
        scores,blocked=admitted(rows)
        f.seek(0)
        if file_digest(f,"sha256").hexdigest()!=pin:
            raise ValueError("PL10 changed during audit")
    checks=[compare_totals(scores,k) for k in GRIDS]
    bad=sum(r["discrepant_bins"] for r in checks)
    ok=bad==0 and all(r["tail_plus_bins_reconciles"] for r in checks)
    return {"formula_id":FORMULA_ID,"formula_symbol":"ScoreMatrix.goal_count_distribution",
            "source_candidate_sha":CANDIDATE,"source_candidate_tree":TREE,"verified_module_blobs":blobs,
            "dataset_sha256":data_sha,"fixed_cohort":list(COHORT),"admitted_rows":len(scores),
            "blocked_rows":sum(blocked.values()),"blocked_reasons":blocked,
            "bin_comparisons":sum(r["expected_bin_checks"] for r in checks),"discrepant_bins":bad,
            "grid_checks":checks,"absolute_tolerance":ATOL,"status":"PASS" if ok else "FAIL",
            "scope":"EMPIRICAL_SCORE_TOTAL_IDENTITY_ONLY","fixture_ids_are_provisional":True,
            "predictive_validation":False,"pit_attested":False,"certification":False,
            "elapsed_seconds":round(perf_counter()-start,3)}


if __name__=="__main__":
    a=ArgumentParser(description=__doc__)
    a.add_argument("--parquet",required=True)
    a.add_argument("--sha256",required=True)
    options=a.parse_args()
    result=audit(options.parquet,options.sha256)
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(result["status"]!="PASS")
