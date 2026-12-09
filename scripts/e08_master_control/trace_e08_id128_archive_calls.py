"""Attest calls on the exact offline archive runner; never claim an application consumer."""
from collections import Counter
import contextlib
import hashlib
import io
import json
import math
from pathlib import Path
import sys

from futodds.science import distributions
from e08_id1_2_8_archival import run

TARGETS={distributions.poisson_pmf.__code__: "ID1",
         distributions.independent_poisson_score_matrix.__code__: "ID2",
         distributions.skellam_pmf.__code__: "ID8"}
PARENTS={"ID1": {"check_one","poisson_pmf_range","skellam_pmf"},
         "ID2": {"check_pair"}, "ID8": {"check_pair"}}
EXPECTED_ARCHIVE="220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea"


def capture(archive,state):
    calls={k:Counter() for k in PARENTS}
    grid_returns=Counter()
    def trace(frame,event,arg):
        if event=="call":
            target=TARGETS.get(frame.f_code)
            if target:
                name=frame.f_back.f_code.co_name
                calls[target][name]+=1
        if event=="return" and frame.f_code==distributions.independent_poisson_score_matrix.__code__:
            if not isinstance(arg,tuple) or len(arg)!=2:
                grid_returns["invalid"]+=1
                return
            tail=arg[1]
            grid_returns["seen"]+=1
            if type(tail) is not float or not math.isfinite(tail) or not 0<=tail<=1:
                grid_returns["invalid"]+=1
            elif tail<1e-8:
                grid_returns["finite_tail_below_1e_8"]+=1
            else:
                grid_returns["finite_tail_at_least_1e_8"]+=1
    log=io.StringIO()
    last=sys.getprofile()
    try:
        sys.setprofile(trace)
        with contextlib.redirect_stdout(log):
            run(archive,EXPECTED_ARCHIVE,state)
    finally:
        sys.setprofile(last)
    proof=json.loads(log.getvalue())
    if (proof["mode"]!="EXECUTED" or proof["discrepancies"] or proof["admitted"]<=0
        or any(not v or not set(v)<=PARENTS[k] for k,v in calls.items())):
        raise ValueError("unqualified offline call trace")
    if (calls["ID2"]["check_pair"]!=proof["unique_pair_checks"]
            or calls["ID8"]["check_pair"]!=proof["unique_pair_checks"]):
        raise ValueError("unbound source-call counts")
    if grid_returns["seen"]!=proof["unique_pair_checks"] or grid_returns["invalid"]:
        raise ValueError("unqualified joint tail trace")
    return {"scope":"AUTHORIZED_ARCHIVE_QA_RUNNER_ONLY_NO_PREDICTION_OR_PRODUCTION",
            "calls":calls,"observed_joint_tail_returns":grid_returns,"run":proof}


if __name__=="__main__":
    print(json.dumps(capture(Path(sys.argv[1]),Path(sys.argv[2])),sort_keys=True))
