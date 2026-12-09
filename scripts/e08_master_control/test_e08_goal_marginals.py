from math import fsum
import numpy as np
import pytest
import e08_goal_marginals as a

@pytest.mark.parametrize("rate", [0.0, 0.125, 3.75, 12.0])
def test_oracles_include_valid_boundary_support(rate):
    results = a.check_rate(rate)
    assert results["24"]["bins"] == 65 and results["24"]["discrepancies"] == 0
    assert results["25"]["bins"] == 133 and results["25"]["discrepancies"] == 0

def test_id24_detects_missing_time_scaling(monkeypatch):
    monkeypatch.setattr(a.count, "remaining_goals_pmf", lambda ks, m, **kw: a.dist.poisson_pmf(ks, m))
    assert a.check_rate(2.5)["24"]["discrepancies"] > 0

def test_id25_detects_wrong_support_normalization(monkeypatch):
    def unnormalized(mu, *, model, alpha, max_goals):
        return np.array([float(x) for x in a.decimal_masses(mu,max_goals,alpha)])
    monkeypatch.setattr(a.dist, "team_goal_pmf", unnormalized)
    assert a.check_rate(2.5)["25"]["discrepancies"] > 0

def test_invalid_arguments_rejected_not_silently_zero():
    for m in (-1.0, float("inf"), float("nan")):
        with pytest.raises(ValueError):
            a.count.remaining_goals_pmf([0],m)
        with pytest.raises(ValueError):
            a.dist.team_goal_pmf(m)
    with pytest.raises(ValueError):
        a.count.remaining_goals_pmf([0], 1, match_length=0)
    with pytest.raises(ValueError):
        a.dist.team_goal_pmf(1, model="unknown")

def test_negative_mass_below_tolerance_is_rejected(monkeypatch):
    remaining=a.count.remaining_goals_pmf
    team=a.dist.team_goal_pmf
    def negative_zeros(original):
        def wrong(*a_,**k_):
            result=original(*a_,**k_)
            result[result == 0]=-1e-15
            return result
        return wrong
    monkeypatch.setattr(a.count,'remaining_goals_pmf',negative_zeros(remaining))
    monkeypatch.setattr(a.dist,'team_goal_pmf',negative_zeros(team))
    found=a.check_rate(0)
    assert found['24']['discrepancies'] and found['25']['discrepancies']

def test_atomic_receipt_absent_if_write_is_interrupted(tmp_path,monkeypatch):
    final=tmp_path/'receipt.json'
    def fail(_):
        raise OSError('injected before commit')
    with monkeypatch.context() as m:
        m.setattr(a.os,'fsync',fail)
        with pytest.raises(OSError):
            a.commit_receipt(final,b'complete')
    assert not final.exists() and not list(tmp_path.iterdir())
    a.commit_receipt(final,b'complete')
    with pytest.raises(FileExistsError):
        a.commit_receipt(final,b'wrong')
    assert final.read_bytes()==b'complete'
