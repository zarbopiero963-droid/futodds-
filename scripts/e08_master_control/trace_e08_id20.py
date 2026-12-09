"""Bounded dynamic audit for the nominated ID20 library boundary."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

from futodds.science import distributions, markets, scoring
from e08_id20_empirical_totals import compare_totals


def trace_case():
    edges = Counter()
    package = {m.__name__: Path(m.__file__).resolve()
               for m in (distributions, markets, scoring)}
    harness = compare_totals.__module__

    def locate(frame):
        if frame is None:
            return None
        mod = frame.f_globals.get("__name__")
        if mod in package:
            actual = Path(frame.f_code.co_filename).resolve()
            if actual != package[mod]:
                if frame.f_code.co_filename=="<string>" and frame.f_code.co_name=="__init__":
                    return None  # dataclass-generated body; not a file-backed edge
                raise ValueError("unapproved runtime source")
        elif mod not in (harness,"__main__"):
            return None
        return mod+"."+frame.f_code.co_qualname

    def capture(frame, event, _):
        if event != "call":
            return
        dest=locate(frame)
        if dest and frame.f_globals.get("__name__") in package:
            src=locate(frame.f_back)
            if src:
                edges[(src,dest)]+=1

    old=sys.getprofile()
    try:
        sys.setprofile(capture)
        for renormalize in (False,True):
            grid=markets.ScoreMatrix.from_lambdas(.7,1.9,model="independent_poisson",
                                                   max_goals=2,renormalize=renormalize)
            sums=grid.goal_count_distribution()
            if set(sums)!=set(range(5)):
                raise ValueError("projection support changed")
            if abs(sum(sums.values())-(1 if renormalize else 1-grid.tail_mass))>2e-15:
                raise ValueError("projection did not conserve represented mass")
        empirical=compare_totals([(0,0),(0,1),(1,0),(5,5)],2)
        if empirical["discrepant_bins"] or not empirical["tail_plus_bins_reconciles"]:
            raise ValueError("count-oracle mismatch")
    finally:
        sys.setprofile(old)
    evidence=[{"caller":a,"callee":b,"calls":n} for (a,b),n in sorted(edges.items())]
    targets={"futodds.science.markets.ScoreMatrix.goal_count_distribution",
             "futodds.science.distributions.score_matrix_from_lambdas"}
    if not targets<={item["callee"] for item in evidence}:
        raise ValueError("expected route not observed")
    return {"scope":"ID20_LIBRARY_AND_OFFLINE_QA_PROBE_NOT_PRODUCTION_RUNTIME_COVERAGE",
            "source_sha256":{m:hashlib.sha256(p.read_bytes()).hexdigest() for m,p in package.items()},
            "active_legacy_profile_restored":sys.getprofile() is old,"observed_edges":evidence,
            "test_fixtures":"SYNTHETIC","certification":False}

if __name__=="__main__":
    print(json.dumps(trace_case(),sort_keys=True,allow_nan=False))
