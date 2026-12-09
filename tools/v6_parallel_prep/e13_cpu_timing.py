"""Measure the exact E13 history training path without modifying scientific receipts."""
from contextlib import contextmanager
import platform
from time import perf_counter_ns, process_time_ns

from e13_history_model import _train

PHASES=("input_validation","feature_preparation","training","backtest","calibration_diagnostic")


def benchmark_history(matches, *, league, lineage, research_estimated=False):
    """Report one completed bounded train call; process-lifetime Linux high-water RSS."""
    if platform.system()!="Linux":
        raise RuntimeError("CPU timing receipt requires Linux RSS units")
    import resource
    stages={}
    @contextmanager
    def phase(name):
        if name not in PHASES or name in stages:
            raise RuntimeError("unexpected repeated timing phase")
        wall,cpu=perf_counter_ns(),process_time_ns()
        yield
        stages[name]={"status":"EXECUTED","wall_ns":perf_counter_ns()-wall,
                      "cpu_ns":process_time_ns()-cpu}
    wall,cpu=perf_counter_ns(),process_time_ns()
    model=_train(matches,league=league,lineage=lineage,research_estimated=research_estimated,phase=phase)
    total_wall,total_cpu=perf_counter_ns()-wall,process_time_ns()-cpu
    if tuple(stages)!=PHASES:
        raise RuntimeError("incomplete timing receipt")
    if not model["holdout"]["rows"]:
        stages["backtest"]["status"]="NO_SCORABLE_SUPPORT"
    if not model["calibration"]["rows"]:
        stages["calibration_diagnostic"]["status"]="NO_SCORABLE_SUPPORT"
    stages["calibration_fit"]={"status":"NOT_RUN","reason":"MODEL_HAS_DIAGNOSTICS_ONLY"}
    stages["hyperparameter_search"]={"status":"NOT_RUN","reason":"MODEL_HAS_FIXED_CONFIGURATION"}
    return model, {"schema":"E13_HISTORY_CPU_TIMING_V1","phase_ns":stages,
                   "total_wall_ns":total_wall,"total_cpu_ns":total_cpu,
                   "includes_import_or_data_load":False,
                   "process_lifetime_peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                   "model_scope":model["scope"],"rows_input":len(matches),
                   "rows_fit":model["fit_rows"],"rows_holdout":model["holdout"]["rows"],
                   "rows_calibration":model["calibration"]["rows"],
                   "model_sha256":model["model_sha256"],"certification":False}
