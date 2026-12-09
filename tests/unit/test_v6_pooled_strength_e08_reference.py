"""Known-parameter recovery on balanced exact fixture expectations."""
from fractions import Fraction
from itertools import permutations

import numpy as np
import pytest

from futodds.science.ratings import RatingError, expected_goals, fit_attack_defence

Q = Fraction
ATTACK = {"a": Q(1, 2), "b": Q(1), "c": Q(3, 2)}
CONCESSION = {"a": Q(3, 4), "b": Q(1), "c": Q(5, 4)}


def _fixtures(advantage, base=Q(1)):
    rows = []
    for h, a in permutations(ATTACK, 2):
        ih = 32 * base * ATTACK[h] * CONCESSION[a] * advantage
        ia = 32 * base * ATTACK[a] * CONCESSION[h]
        assert ih.denominator == ia.denominator == 1
        for i in range(32):
            rows.append((h, a, ih//32 + int(i < ih%32), ia//32 + int(i < ia%32)))
    return rows


@pytest.mark.hard
@pytest.mark.parametrize("advantage", [Q(1,2), Q(1), Q(3,2)])
def test_pooled_strength_exact_parameter_recovery(advantage):
    rows = _fixtures(advantage)
    fit = fit_attack_defence(*zip(*rows), max_iter=500, tol=1e-12)
    assert fit.converged
    for team in ATTACK:
        assert fit.attack[team] == pytest.approx(float(ATTACK[team]), rel=0, abs=1e-11)
        assert fit.defence[team] == pytest.approx(float(CONCESSION[team]), rel=0, abs=1e-11)
    assert fit.home_advantage == pytest.approx(float(advantage), rel=0, abs=1e-11)
    # Direct expected match rates on the known synthetic data.
    for h, a in permutations(ATTACK, 2):
        pairs = [(x,y) for H,A,x,y in rows if (h,a) == (H,A)]
        n = len(pairs)
        h_obs = Q(sum(x for x,_ in pairs), n)
        a_obs = Q(sum(y for _,y in pairs), n)
        assert fit.attack[h]*fit.defence[a]*fit.home_advantage == pytest.approx(float(h_obs), rel=0, abs=1e-11)
        assert fit.attack[a]*fit.defence[h] == pytest.approx(float(a_obs), rel=0, abs=1e-11)


@pytest.mark.hard
def test_pooled_strength_common_weight_rescaling_and_order():
    rows = list(reversed(_fixtures(Q(3,2))))
    w = np.full(len(rows), 4.0)
    fit = fit_attack_defence(*zip(*rows), weights=w, tol=1e-12)
    assert fit.converged
    for team in ATTACK:
        assert fit.attack[team] == pytest.approx(float(ATTACK[team]), rel=0, abs=1e-11)
        assert fit.defence[team] == pytest.approx(float(CONCESSION[team]), rel=0, abs=1e-11)
    assert fit.home_advantage == pytest.approx(1.5, rel=0, abs=1e-11)


@pytest.mark.fast
@pytest.mark.parametrize("params", [
    {"tol": 0.0}, {"tol": float("nan")}, {"max_iter": 0}, {"max_iter": True},
    {"initial_home_advantage": float("inf")}, {"initial_home_advantage": float("nan")},
])
def test_pooled_strength_rejects_bad_fit_contract(params):
    with pytest.raises(RatingError):
        fit_attack_defence(*zip(*_fixtures(Q(1))), **params)


@pytest.mark.fast
def test_pooled_strength_rejects_zero_weight_and_non_vector():
    rows = _fixtures(Q(1))
    with pytest.raises(RatingError, match="positive finite match weight"):
        fit_attack_defence(*zip(*rows), weights=np.zeros(len(rows)))
    with pytest.raises(RatingError, match="one-dimensional"):
        fit_attack_defence(("a","b"),("b","a"),[[1,2]],[[3],[4]])


@pytest.mark.hard
def test_pooled_strength_iteration_limit_does_not_certify_convergence():
    fit = fit_attack_defence(*zip(*_fixtures(Q(3,2))), max_iter=1, tol=1e-12)
    assert fit.iterations == 1
    assert not fit.converged


@pytest.mark.hard
@pytest.mark.parametrize("base,advantage", [(Q(1,2),Q(3,2)), (Q(3,2),Q(1)), (Q(2),Q(1,2))])
def test_opt_in_pooled_base_recovers_venue_levels_and_exact_parameters(base,advantage):
    rows = _fixtures(advantage, base)
    new = fit_attack_defence(*zip(*rows), max_iter=500, tol=1e-12, fit_league_base=True)
    old = fit_attack_defence(*zip(*rows), max_iter=500, tol=1e-12)
    assert new.converged
    assert old.base_rate == 1
    assert new.base_rate == pytest.approx(float(base), rel=0, abs=1e-11)
    assert new.home_advantage == pytest.approx(float(advantage), rel=0, abs=1e-11)
    for team in ATTACK:
        assert new.attack[team] == pytest.approx(float(ATTACK[team]), rel=0, abs=1e-11)
        assert new.defence[team] == pytest.approx(float(CONCESSION[team]), rel=0, abs=1e-11)
    for h, a in permutations(ATTACK, 2):
        pairs = [(x,y) for H,A,x,y in rows if (h,a) == (H,A)]
        nh, na = expected_goals(new.attack[h],new.defence[a],new.attack[a],new.defence[h],
                                new.home_advantage,base_rate=new.base_rate)
        assert nh == pytest.approx(float(Q(sum(x for x,_ in pairs),len(pairs))), rel=0, abs=1e-11)
        assert na == pytest.approx(float(Q(sum(y for _,y in pairs),len(pairs))), rel=0, abs=1e-11)


@pytest.mark.fast
@pytest.mark.parametrize("one_side", [0,1])
def test_opt_in_base_rejects_nonidentifiable_zero_scoring_venue(one_side):
    rows = [(h,a,0 if not one_side else hg,ag if not one_side else 0)
            for h,a,hg,ag in _fixtures(Q(1))]
    with pytest.raises(RatingError, match="weighted goals at both venues"):
        fit_attack_defence(*zip(*rows),fit_league_base=True)


@pytest.mark.hard
def test_opt_in_base_ignores_zero_weight_team_and_invariant_to_common_scale():
    rows = _fixtures(Q(3,2), Q(3,2))
    clean = fit_attack_defence(*zip(*rows), tol=1e-12, fit_league_base=True)
    contaminated = rows + [("ghost","a",10,8)]
    w = [4] * len(rows) + [0]
    fit = fit_attack_defence(*zip(*contaminated), weights=w, tol=1e-12, fit_league_base=True)
    assert fit.converged and set(fit.attack) == set(fit.defence) == set(ATTACK)
    for k in ATTACK:
        assert fit.attack[k] == pytest.approx(clean.attack[k], rel=0, abs=1e-11)
        assert fit.defence[k] == pytest.approx(clean.defence[k], rel=0, abs=1e-11)
    assert fit.base_rate == pytest.approx(clean.base_rate, rel=0, abs=1e-11)
    assert fit.home_advantage == pytest.approx(clean.home_advantage, rel=0, abs=1e-11)


@pytest.mark.hard
def test_expected_goals_retains_finite_product_with_extreme_intermediate():
    assert expected_goals(1e200,1e-200,1e-200,1,1e-200,base_rate=1e200) == pytest.approx((1,1))
    with pytest.raises(RatingError, match="floating-point range"):
        expected_goals(1e200,1e200,1,1,1)
    with pytest.raises(RatingError, match="floating-point range"):
        expected_goals(1e-200,1e-200,1,1,1)
