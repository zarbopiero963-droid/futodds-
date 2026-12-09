"""Recheck one exact Git candidate against authentic HT/FT, with native period consumers."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
import subprocess
import sys

PAIR = ("ht_share","second_half_share")
DATA = "220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea"
TIMING = "16d5d7abe8287e0e6b9fab41fddeb3301d743cba"

def git(root,*cmd):
    return subprocess.check_output(["git","-C",str(root),*cmd],text=True).strip()

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--sha",required=True)
    p.add_argument("--tree",required=True)
    p.add_argument("--parquet",type=Path,required=True)
    p.add_argument("--receipt",type=Path,required=True)
    a=p.parse_args()
    root=a.source.resolve()
    def exact():
        if git(root,"rev-parse","HEAD")!=a.sha or git(root,"rev-parse","HEAD^{tree}")!=a.tree or git(root,"status","--porcelain"):
            raise ValueError("exact clean candidate required")
    exact()
    sys.path[0:0]=[str(root/"src"),str(root/"scripts/e08_master_control")]
    import e08_id34_period_ratio as m
    from futodds.science import timing as t
    src=root/"src/futodds/science"
    spec="docs/v6-prematch-evidence/formulas/TIMING_E08_024_035.md"
    if (Path(m.__file__).resolve()!=root/"scripts/e08_master_control/e08_id34_period_ratio.py"
            or Path(t.__file__).resolve()!=src/"timing.py"
            or git(root,"rev-parse","HEAD:src/futodds/science/timing.py")!=TIMING):
        raise ValueError("unexpected verifier origin or timing implementation")
    m.base.CANDIDATE=a.sha
    m.base.TREE=a.tree
    m.base.BLOBS={k:git(root,"rev-parse",f"HEAD:src/futodds/science/{k}.py") for k in m.base.BLOBS}
    m.TIMING_BLOB=TIMING
    m.SPEC_BLOB=git(root,"rev-parse",f"HEAD:{spec}")
    nominal=m.compare_periods
    counts=Counter()
    def both(rows):
        result=nominal(rows)
        early=[h+a for _,_,h,a in rows]
        late=[fh+fa-h-a for fh,fa,h,a in rows]
        denom=sum(early)+sum(late)+4
        exact_h=Fraction(sum(h for h,_,_,_ in rows),len(rows))
        exact_a=Fraction(sum(a for _,a,_,_ in rows),len(rows))
        rf,rs=Fraction(sum(early)+2,denom),Fraction(sum(late)+2,denom)
        got=t.period_goal_ratio_model(early,late,prior_ht_share=.5,prior_strength=4)
        pair={k:got[k] for k in PAIR}
        h,a=float(exact_h),float(exact_a)
        e=(exact_h*rf,exact_a*rf,exact_h*rs,exact_a*rs)
        rates=t.period_lambdas(h,a,**pair)
        def check(actual,expected,group):
            counts[group+"_checks"]+=1
            q=float(expected)
            if not (isfinite(actual) and actual>=0 and (actual==0)==(q==0)
                    and isclose(actual,q,rel_tol=8e-15,abs_tol=2e-15)):
                counts[group+"_failures"]+=1
        for k,r in zip(("lambda_ht_home","lambda_ht_away","lambda_2h_home","lambda_2h_away"),e):
            check(rates[k],r,"split")
        x=t.ht_score_matrix(h,a,**pair,max_goals=2).matrix
        y=t.second_half_score_matrix(h,a,**pair,max_goals=2).matrix
        model=t.second_half_goal_model(h,a,**pair,max_goals=2)
        jh,ja=t.ht_ft_joint_matrix(h,a,**pair,max_ht_goals=2,max_ft_goals=2)
        s=t.ht_to_ft_transition(1,2,h,a,**pair,max_added=2).matrix
        # The independent Poisson identity p(1)/p(0)=lambda holds even after
        # finite-vector normalization; joint comparisons condition on HT=0.
        for arr,lo,hi,r in (
            (x,(0,0),(1,0),e[0]),(x,(0,0),(0,1),e[1]),
            (y,(0,0),(1,0),e[2]),(y,(0,0),(0,1),e[3]),
            (model["home_pmf"],0,1,e[2]),(model["away_pmf"],0,1,e[3]),
            (jh,(0,0),(0,1),e[2]),(ja,(0,0),(0,1),e[3]),
            (s,(1,2),(2,2),e[2]),(s,(1,2),(1,3),e[3])):
            zero=float(arr[lo])
            if not isfinite(zero) or zero<=0:raise ValueError("invalid native zero bin")
            check(float(arr[hi])/zero,r,"consumer")
        counts["chunks"]+=1
        return result
    m.compare_periods=both
    audit=m.audit(a.parquet,DATA,a.receipt)
    exact()
    if counts["chunks"]!=audit["chunks"]:
        raise ValueError("incomplete consumer trace")
    status=(audit["status"]=="PASS" and not any(v for k,v in counts.items() if k.endswith("_failures")))
    out={**audit,"native_calls":dict(counts),"native_entrypoints":["period_lambdas","ht_score_matrix",
        "second_half_score_matrix","second_half_goal_model","ht_ft_joint_matrix","ht_to_ft_transition"],
        "verification_script_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope":"DETERMINISTIC_LIBRARY_HISTORICAL_HT_FT_OFFLINE_QA",
        "status":"PASS" if status else "FAIL"}
    print(json.dumps(out,sort_keys=True,indent=2))
    return not status
if __name__=="__main__":
    raise SystemExit(main())
