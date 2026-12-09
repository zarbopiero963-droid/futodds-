"""E08 IDs 24/25: shared authentic PL10 scan, arithmetic only, no live/PIT claim."""
import argparse
from collections import Counter
from decimal import Decimal as D, localcontext
from functools import lru_cache
from hashlib import file_digest
import json
import os
import tempfile
from pathlib import Path
from time import perf_counter
import numpy as np
from pyarrow.parquet import ParquetFile

import e08_id20_all_cohorts as route
import e08_id20_empirical_totals as base
from futodds.science import count_models as count, distributions as dist
from run_math_batch import anchored, execution_slot, private_state

LIMITS = (0, 4, 12)
MINUTES = (0, 1, 45, 90, 120)
ALPHAS = (0, 0.25, 1)
ATOL = 3e-14
BLOB = "c60a3a537446e0989149d57aebbbe3c42674fa62"
SPEC = "6fb17fae44b449f3b6d039c35cbf7173d92d82a9"

def decimal_masses(mu, limit, alpha=0, minutes=90):
    # Independent starting atom and probability ratio; does not call production/SciPy.
    with localcontext() as precision:
        precision.prec = 70
        mean = D.from_float(float(mu)) * D(min(minutes, 90)) / D(90)
        if alpha:
            inv = D(1) / D.from_float(float(alpha))
            denominator = inv + mean
            q = mean / denominator
            p = (inv / denominator) ** inv
            ans = [p]
            for k in range(limit):
                ans.append(ans[-1] * (inv+k) * q / (k+1))
        else:
            ans = [(-mean).exp()]
            for k in range(limit):
                ans.append(ans[-1] * mean / (k+1))
        return ans

def check_rate(mu):
    result = {"24": Counter(), "25": Counter()}
    err = {"24": 0.0, "25": 0.0}
    def compare(slot, observed, expected):
        if len(observed) != len(expected):
            raise ValueError("unexpected vector shape")
        for a,b in zip(observed, expected, strict=True):
            y,want=float(a),float(b)
            delta=abs(y-want)
            failed=(not np.isfinite(y) or not 0 <= y <= 1 or delta>ATOL or
                    (want==0 and y!=0) or (want>0 and y==0))
            result[slot]["bins"]+=1
            result[slot]["discrepancies"]+=int(failed)
            err[slot]=max(err[slot],delta if np.isfinite(delta) else 2.0)

    ks=np.arange(max(LIMITS)+1)
    for remaining in MINUTES:
        compare("24", count.remaining_goals_pmf(ks,mu,minutes_remaining=remaining),
                decimal_masses(mu,max(LIMITS),minutes=remaining))
    variants=(("poisson",0),*( (m,a) for m in ("negbin","gamma_poisson") for a in ALPHAS))
    for model,alpha in variants:
        masses=decimal_masses(mu,max(LIMITS),alpha)
        for limit in LIMITS:
            raw=masses[:limit+1]
            with localcontext() as precision:
                precision.prec=70
                total=sum(raw)
                normalized=[x/total for x in raw]
            obtained=dist.team_goal_pmf(mu,model=model,alpha=alpha,max_goals=limit)
            compare("25",obtained,normalized)
            result["25"]["mass_checks"]+=1
            if not np.isfinite(obtained).all() or abs(float(np.sum(obtained))-1)>ATOL:
                result["25"]["mass_failures"]+=1
    return {i:{**v,"max_abs_error":err[i]} for i,v in result.items()}

def pins(dataset):
    models=base.verify_candidate_sources()
    if base._git_blob(count.__file__)!=BLOB:
        raise ValueError("count-model code differs from pinned candidate")
    return {"dataset_sha256":dataset,"source_candidate_sha":base.CANDIDATE,
            "source_candidate_tree":base.TREE,"IDs":["24","25"],"spec_blob":SPEC,
            "model_blobs":{**models,"count_models":BLOB},"tolerance":ATOL,"limits":LIMITS,
            "minutes":MINUTES,"alphas":ALPHAS,"adapter_blob":base._git_blob(__file__),
            "cohort_adapter_blob":base._git_blob(route.__file__),
            "source_guard_blob":base._git_blob(base.__file__)}

def commit_receipt(target, payload):
    """No final name until complete; no concurrent overwrite."""
    descriptor,name=tempfile.mkstemp(prefix=".marginals-",dir=target.parent)
    try:
        with os.fdopen(descriptor,"wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(name,target)
        directory=os.open(target.parent,os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        os.unlink(name)


def run(path, dataset, state):
    started=perf_counter()
    before=json.loads(json.dumps(pins(dataset)))
    anchored(path,dataset)
    state=private_state(state)
    with execution_slot(state):
        target=state/("id24-25-"+route._hash(before)+".json")
        if target.exists():
            if target.is_symlink() or target.stat().st_mode&0o077:
                raise ValueError("unsafe checkpoint")
            doc=json.loads(target.read_bytes())
            stats=doc["result"]
            if stats["pins"]!=before or doc["digest"]!=route._hash(stats):
                raise ValueError("checkpoint altered")
            print(json.dumps({**stats,"mode":"REUSED"},sort_keys=True),flush=True)
            return 0
        with path.open("rb") as f:
            parquet=ParquetFile(f)
            rows=(row for b in parquet.iter_batches(columns=route.COLUMNS,batch_size=8192,use_threads=False)
                  for row in b.to_pylist())
            groups,blocked,total=route.group_eligible(rows)
            if parquet.metadata.num_rows!=total:
                raise ValueError("incomplete source")
            f.seek(0)
            if file_digest(f,"sha256").hexdigest()!=dataset:
                raise ValueError("source changed during scan")
        admitted=chunks=0
        checks={"24":Counter(),"25":Counter()}
        maxima={"24":0.0,"25":0.0}
        @lru_cache(maxsize=16384)
        def both(rate):
            for slot,outcome in check_rate(rate).items():
                checks[slot].update({k:outcome.get(k,0) for k in ("bins","discrepancies","mass_checks","mass_failures")})
                maxima[slot]=max(maxima[slot],outcome["max_abs_error"])
        for _,_,batch in route.chunks(groups):
            n=len(batch)
            admitted+=n
            chunks+=1
            for index in (2,3):
                both(sum(row[index] for row in batch)/n)
        if admitted+sum(blocked.values())!=total:
            raise ValueError("source accounting mismatch")
        ok=not any(c["discrepancies"] or c["mass_failures"] for c in checks.values())
        stats={"pins":before,"status":"PASS" if ok else "FAIL","source_rows":total,
               "admitted":admitted,"blocked":dict(blocked),"chunks":chunks,"cohorts":len(groups),
               "native_rate_inputs_distinct":both.cache_info().misses,"cached_rate_inputs":both.cache_info().hits,
               "formulae":{i:{**v,"max_abs_error":maxima[i]} for i,v in checks.items()},
               "parquet_decoded_passes":1,"predictive_validation":False,"certification":False,
               "live_snapshots":0,"elapsed_seconds":round(perf_counter()-started,3)}
        if ok:
            commit_receipt(target,route._bytes({"digest":route._hash(stats),"result":stats})+b"\n")
        print(json.dumps({**stats,"mode":"EXECUTED"},sort_keys=True),flush=True)
        return int(not ok)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet",type=Path,required=True)
    parser.add_argument("--sha256",required=True)
    parser.add_argument("--state",type=Path,required=True)
    args=parser.parse_args()
    try:
        return run(args.parquet,args.sha256,args.state)
    except BlockingIOError:
        print('{"state":"BUSY_NO_DUPLICATE"}')
        return 75

if __name__=="__main__":
    raise SystemExit(main())
