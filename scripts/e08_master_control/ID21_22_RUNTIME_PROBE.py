"""Scoped same-runtime call trace of the two finite-grid consumers."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

from futodds.science import distributions, markets, scoring
from e08_id21_all_cohorts import audit_differences
from e08_id22_all_cohorts import audit_exact_cells

def probe():
    scope={o.__name__:Path(o.__file__).resolve() for o in (distributions,markets,scoring)}
    evidence=Counter()
    def locate(frame):
        if frame is None: return None
        mod=frame.f_globals.get("__name__")
        if mod in scope:
            if frame.f_code.co_filename=="<string>" and frame.f_code.co_name=="__init__":return None
            if Path(frame.f_code.co_filename).resolve()!=scope[mod]:
                raise ValueError("unexpected code provenance")
        elif mod not in (audit_differences.__module__,audit_exact_cells.__module__,"__main__"):return None
        return mod+"."+frame.f_code.co_qualname
    def trace(frame,event,arg):
        if event!="call" or frame.f_globals.get("__name__") not in scope:return
        target=locate(frame); caller=locate(frame.f_back)
        if caller and target:evidence[(caller,target)]+=1
    old=sys.getprofile()
    try:
        sys.setprofile(trace)
        for cond in (False,True):
            m=markets.ScoreMatrix.from_lambdas(.7,1.9,model="independent_poisson",max_goals=3,renormalize=cond)
            if set(m.goal_difference_distribution())!=set(range(-3,4)):
                raise ValueError("unexpected signed support")
            if m.correct_score(1,2)["probability"]!=m.correct_score()["1-2"]:
                raise ValueError("unexpected score point conversion")
        x=audit_differences([(0,0),(0,1),(1,0),(5,5)],2)
        y=audit_exact_cells([(0,0),(0,1),(1,0),(5,5)],2)
        if (x["discrepant_bins"] or not x["tail_plus_bins_reconciles"]
                or any(n for k,n in y.items() if k.endswith(("_failures","_discrepant_cells")))):
            raise ValueError("empirical input probe failed")
    finally:
        sys.setprofile(old)
    need={"futodds.science.markets.ScoreMatrix.goal_difference_distribution",
          "futodds.science.markets.ScoreMatrix.correct_score",
          "futodds.science.distributions.score_matrix_from_lambdas"}
    if not need<={dest for _,dest in evidence}:raise ValueError("missing runtime edge")
    return {"scope":"EXECUTED_LIBRARY_AND_OFFLINE_QA_PROBE_NOT_PRODUCTION_RUNTIME_COVERAGE",
            "ids":["21","22"],"fixture_source":"synthetic",
            "module_sha256":{m:hashlib.sha256(p.read_bytes()).hexdigest() for m,p in scope.items()},
            "edges":[{"caller":a,"callee":b,"count":n} for (a,b),n in sorted(evidence.items())]}
if __name__=="__main__":
    print(json.dumps(probe(),sort_keys=True,allow_nan=False))
