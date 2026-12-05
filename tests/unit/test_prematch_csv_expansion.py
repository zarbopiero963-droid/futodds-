"""Public fixture tests for paired holdout and uncertainty, not real forecasts."""
import numpy as np

from scripts import run_prematch_csv_expansion as candidate


def test_sparse_joint_coverage_refuses_ranking():
    P=np.ones((60,3))/3
    Q=P.copy()
    Q[:15]=np.nan
    y=np.zeros(60,dtype=int)
    r=candidate.common_table({"all":P,"limited":Q},y,np.arange(60),np.ones(60,bool))
    assert r["matched_n"]==45
    assert r["per_candidate"]=={"all":60,"limited":45}
    assert r["models"]=={} and r["status"]=="INSUFFICIENT_COMMON_SAMPLE_NO_RANK"


def test_seeded_match_day_intervals_have_declared_metrics():
    p=np.asarray([[.7,.3],[.3,.7]]*10)
    y=np.asarray([0,1,1,1]*5)
    days=np.repeat(np.arange(10),2)
    a=candidate.bootstrap_by_day(p,y,days,draws=25)
    assert a==candidate.bootstrap_by_day(p,y,days,draws=25)
    assert set(a)=={"log_loss","brier","accuracy","ece"}
    assert all(lo<=hi for lo,hi in a.values())
