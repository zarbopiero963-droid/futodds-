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


def test_paired_comparison_uses_one_support_and_scores_independent_known_losses():
    baseline = np.tile([.5, .5], (12, 1))
    alternate = np.tile([.75, .25], (12, 1))
    alternate[0] = np.nan  # unpaired
    alternate[1] = [1, 0]  # training row, must never influence result
    y = np.zeros(12, dtype=int)
    test = np.ones(12, dtype=bool)
    test[1] = False
    r = candidate.paired_comparison({"empirical_baseline": baseline, "engine": alternate},
                                    y, np.arange(12), test, min_n=8)
    assert r["matched_n"] == 10
    assert r["per_candidate"] == {"empirical_baseline": 11, "engine": 10}
    assert r["scores"]["engine"]["n"] == r["scores"]["empirical_baseline"]["n"] == 10
    for metric, expected in (("log_loss", np.log(2 / 3)), ("brier", -.375)):
        v = r["deltas_vs_baseline"]["engine"][metric]
        assert v["n_days"] == 10
        assert np.allclose([v["delta"], v["low"], v["high"]], expected)


def test_paired_requires_enough_shared_days_even_with_many_observations():
    p = np.tile([.5, .5], (60, 1))
    r = candidate.paired_comparison({"empirical_baseline": p, "model": p},
                                    np.zeros(60, dtype=int), np.repeat(np.arange(6), 10),
                                    np.ones(60, dtype=bool))
    assert r["matched_n"] == 60 and r["utc_day_blocks"] == 6
    assert r["deltas_vs_baseline"] == r["scores"] == {}


def test_paired_comparison_rejects_malformed_forecasts_before_scoring():
    import pytest
    p = np.tile([.5, .5], (12, 1))
    for malformed in ([.4, .4], [np.nan, .8], [np.inf, np.inf], [-.3, 1.3]):
        q = p.copy()
        q[0] = malformed
        with pytest.raises(ValueError, match="Invalid holdout probability"):
            candidate.paired_comparison({"empirical_baseline": p, "model": q},
                                        np.zeros(12, dtype=int), np.arange(12), np.ones(12, bool))
