"""Measure reachable calls in the immutable authentic-data QA recipe; no site/provider."""
from collections import Counter
import contextlib, io, json
from pathlib import Path
import sys
from e08_family_archival_recheck import run
from futodds.science import count_models, distributions

codes={count_models.remaining_goals_pmf.__code__:"24",distributions.team_goal_pmf.__code__:"25"}
calls={i:Counter() for i in codes.values()}
def trace(frame,event,arg):
    if event=="call" and (i:=codes.get(frame.f_code)):
        calls[i][frame.f_back.f_code.co_name]+=1
prior=sys.getprofile()
out=io.StringIO()
try:
    sys.setprofile(trace)
    with contextlib.redirect_stdout(out):
        run(Path(sys.argv[1]),"220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea",Path(sys.argv[2]))
finally:
    sys.setprofile(prior)
a=json.loads(out.getvalue())
if (a["mode"]!="EXECUTED" or any(a["results"][i]["failures"] for i in calls)
    or set(calls["24"])!={"check_rate"} or set(calls["25"])!={"check_rate"}
    or calls["24"]["check_rate"]!=5*a["unique_marginal_inputs"]
    or calls["25"]["check_rate"]!=21*a["unique_marginal_inputs"]):
    raise ValueError("unqualified library acceptance trace")
print(json.dumps({"candidate_sha":"9473f1e6e73ff0ae1759f2ff9a68dbd69342ed83",
                  "scope":"CASE_ATTRIBUTION_AND_LIBRARY_QA_NO_EVENT_TIMES_NO_PIT_NO_CERTIFICATION",
                  "calls":calls,"receipt":a},sort_keys=True))
