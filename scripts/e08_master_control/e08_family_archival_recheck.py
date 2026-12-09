"""One exact-data scan for ID20/24/25 and neutral-dependence checks for ID3/4."""
import argparse
from collections import Counter
from functools import lru_cache
from math import isfinite
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from pyarrow.parquet import ParquetFile
from futodds.science import distributions, markets, scoring, count_models
from run_math_batch import anchored, execution_slot, private_state
import e08_id20_all_cohorts as route
import e08_id20_empirical_totals as oracle
import e08_goal_marginals as marginals

CHANGED="37ce451b21b5f593bb35c0bcd134ecb5f27717d8"
OBSERVED_DEPENDENCIES={"distributions":CHANGED,
    "markets":"e5f6f996ad58b28f60569bbd86b1b8330c2bd59c",
    "scoring":"ab7a9bc70aa2dcc4062764b88e47628a94fc985c",
    "count_models":marginals.BLOB}

def pins(dataset):
    keys=(distributions,markets,scoring,count_models)
    observed={obj.__name__.rsplit(".",1)[-1]:oracle._git_blob(obj.__file__) for obj in keys}
    if observed!=OBSERVED_DEPENDENCIES:
        raise ValueError("actual modules differ from nominated trial")
    return {"dataset_sha256":dataset,"module_blobs":observed,"scope":"ARCHIVAL_DESCRIPTIVE_NO_PIT_NO_CERTIFICATION",
            "ids":["3","4","20","24","25"],"adapter_blobs":{Path(p).name:oracle._git_blob(p) for p in
                    (route.__file__,oracle.__file__,marginals.__file__,__file__)}}

def run(path,sha,state):
    t0=perf_counter()
    before=pins(sha)
    anchored(path,sha)
    state=private_state(state)
    with execution_slot(state):
        target=state/("family-"+route._hash(before)+".json")
        if target.exists():
            if target.is_symlink() or target.stat().st_mode & 0o077:
                raise ValueError("unsafe checkpoint")
            doc=json.loads(target.read_bytes())
            stats=doc["result"]
            if stats["pins"]!=before or doc["digest"]!=route._hash(stats) or route._hash(doc["receipts"])!=stats["chunk_receipts_digest"]:
                raise ValueError("checkpoint altered")
            print(json.dumps({**stats,"mode":"REUSED"},sort_keys=True))
            return 0
        with path.open("rb") as f:
            p=ParquetFile(f)
            rows=(row for b in p.iter_batches(columns=route.COLUMNS,batch_size=8192,use_threads=False)
                  for row in b.to_pylist())
            groups,blocked,scanned=route.group_eligible(rows)
            if p.metadata.num_rows!=scanned:raise ValueError("incomplete PL10 scan")
            f.seek(0)
            if hashlib.file_digest(f,"sha256").hexdigest()!=sha:raise ValueError("input changed")
        totals={s:Counter() for s in before["ids"]}
        chunks=[]
        admitted=0
        max_id20=0.
        @lru_cache(maxsize=16384)
        def marginal(rate):
            for slot,x in marginals.check_rate(rate).items():
                totals[slot].update({"checks":x["bins"],
                        "failures":x["discrepancies"]+x.get("mass_failures",0),
                        "mass_checks":x.get("mass_checks",0)})
        @lru_cache(maxsize=16384)
        def neutral(h,a):
            n=4
            ref=distributions.independent_poisson_score_matrix(h,a,n,renormalize=False)
            for i,f in (("3",distributions.dixon_coles_score_matrix),("4",distributions.bivariate_poisson_score_matrix)):
                got=f(h,a,0.0,n,renormalize=False)
                # Cross-implementation reduction only; independent Decimal
                # oracles and associated-dependence cases live in pytest.
                delta=np.abs(got[0]-ref[0])
                t_delta=abs(got[1]-ref[1])
                totals[i].update({"checks":got[0].size+1,
                    "failures":int(not isfinite(t_delta) or t_delta>2e-14)
                               +int((~np.isfinite(delta)|(delta>2e-14)).sum())})
        for cohort,i,records in route.chunks(groups):
            n=len(records)
            admitted+=n
            scores=[(r[2],r[3]) for r in records]
            h=sum(t[0] for t in scores)/n
            a=sum(t[1] for t in scores)/n
            neutral(h,a)
            for m in (h,a):marginal(m)
            checked=[oracle.compare_totals(scores,g) for g in oracle.GRIDS]
            found={"checks":sum(r["expected_bin_checks"] for r in checked),
                  "failures":sum(r["discrepant_bins"]+int(not r["tail_plus_bins_reconciles"]) for r in checked)}
            max_id20=max(max_id20,*(r["max_abs_error"] for r in checked))
            totals["20"].update(found)
            chunks.append({"membership":route._hash([sha,cohort,i,records]),"observations":n,**found})
        if (admitted+sum(blocked.values())!=scanned or len({r["membership"] for r in chunks})!=len(chunks)):
            raise ValueError("source/membership accounting mismatch")
        if any(c["failures"] for c in totals.values()):raise ValueError("scoped replay discrepancy")
        stats={"pins":before,"admitted":admitted,"scanned":scanned,"blocked":dict(blocked),
               "decode_passes":1,"cohorts":len(groups),"chunks":len(chunks),"chunk_receipts_digest":route._hash(chunks),
               "unique_marginal_inputs":marginal.cache_info().misses,"unique_neutral_input_pairs":neutral.cache_info().misses,
               "results":{k:dict(v) for k,v in totals.items()},"max_id20_error":max_id20,
               "certification":False,"elapsed_seconds":round(perf_counter()-t0,3)}
        marginals.commit_receipt(target,route._bytes({"digest":route._hash(stats),"result":stats,"receipts":chunks})+b"\n")
        print(json.dumps({**stats,"mode":"EXECUTED"},sort_keys=True))
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet",required=True,type=Path)
    parser.add_argument("--sha256",required=True)
    parser.add_argument("--state",required=True,type=Path)
    args=parser.parse_args()
    return run(args.parquet,args.sha256,args.state)

if __name__=="__main__":
    try:raise SystemExit(main())
    except BlockingIOError:
        print('{"state":"BUSY_NO_DUPLICATE"}')
        raise SystemExit(75)
