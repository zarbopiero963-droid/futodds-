"""E08: independent closed forms for rank-one Gaussian conditioning and pairwise odds."""
from fractions import Fraction
import math

import numpy as np
import pytest

from futodds.science.b3_common import ScienceBatch3Error
from futodds.science.player_models import gaussian_process_team_strength
from futodds.science.strength_models import ordinal_thurstone_probs, plackett_luce_pairwise_probs


@pytest.mark.parametrize("ys,m,v,e", [
    ([2.0], 0.0, 0.5, 1.0), ([1.0, -1.0], -2.0, 2.0, 0.5),
    ([1.0, 1.0, 1.0], 3.0, 4.0, 2.0), ([0.0, 5.0, -3.0, 2.0], 1.0, 0.25, 0.5),
])
def test_gp_replicates_rank_one_reference(ys, m, v, e):
    # Repeated observations reduce to a scalar conjugate Gaussian on their mean.
    # The likelihood splits into one common eigenmode and n−1 contrasts.
    n = len(ys)
    fv, noise2 = Fraction(v), Fraction(e) ** 2
    avg = sum(map(Fraction, ys)) / n
    post_var = 1 / (1 / fv + n / noise2)
    post_mean = post_var * (Fraction(m) / fv + n * avg / noise2)
    common = noise2 + n * fv
    contrast = sum((Fraction(y) - avg) ** 2 for y in ys) / noise2
    quadratic = contrast + n * (avg - Fraction(m)) ** 2 / common
    expected_lml = -0.5 * (float(quadratic) + n * math.log(2 * math.pi)
                            + (n - 1) * math.log(float(noise2)) + math.log(float(common)))
    actual = gaussian_process_team_strength([8] * n, ys, [8, 8], variance=v, noise=e, prior_mean=m)
    np.testing.assert_allclose(actual["mean"], [float(post_mean)] * 2, rtol=0, atol=3e-14)
    np.testing.assert_allclose(actual["cov"], np.full((2, 2), float(post_var)), rtol=0, atol=3e-14)
    np.testing.assert_allclose(actual["std"], [math.sqrt(post_var)] * 2, rtol=0, atol=3e-14)
    assert actual["log_marginal_likelihood"] == pytest.approx(expected_lml, rel=0, abs=1e-13)


@pytest.mark.parametrize("kwargs", [
    {"prior_mean": math.nan}, {"prior_mean": math.inf},
    {"noise": 1e-200}, {"noise": 1e200}, {"noise": 1e-60},
])
def test_gp_unrepresentable_model_refuses_instead_of_faking_fit(kwargs):
    with pytest.raises(ScienceBatch3Error):
        gaussian_process_team_strength([1, 1], [1, 2], [1], **kwargs)


@pytest.mark.parametrize("weights", [
    [1, 3, 10], [0.125, 3, 3], [1.5e308, 1.4e308, 1.0],
    [1.5e308, 1.4e308, 1e-12], [5e-324, 1e-323, 2e-323],
])
def test_pairwise_luce_fraction_and_complement(weights):
    result = plackett_luce_pairwise_probs(weights)
    exact = [Fraction(w) for w in weights]
    for i, wi in enumerate(exact):
        assert result[i, i] == 0
        for j, wj in enumerate(exact):
            if i != j:
                # A nonzero tiny tail must not be rounded to zero by complement.
                expected = float(wi / (wi + wj))
                assert result[i, j] == pytest.approx(expected, rel=4e-15, abs=0)
                assert result[i, j] + result[j, i] == pytest.approx(1, rel=0, abs=3e-16)


@pytest.mark.parametrize("ratings,scale", [
    ([1, 2, 4], 0.5), ([0, 0, 1], 2), ([-1e308, 1e308], 1.5e308),
    ([0, 1e308], 1.5e308), ([0, 5e-324], 5e-324), ([-10, 0, 10], 1),
])
def test_pairwise_probit_erfc_and_complement(ratings, scale):
    result = ordinal_thurstone_probs(ratings, scale=scale)
    for i, x in enumerate(ratings):
        assert result[i, i] == 0
        for j, y in enumerate(ratings):
            if i != j:
                # Φ((x−y)/(sqrt(2)σ)) = erfc((y−x)/(2σ))/2.
                expected = math.erfc(float((Fraction(y) - Fraction(x)) / (2 * Fraction(scale)))) / 2
                assert result[i, j] == pytest.approx(expected, rel=2e-13, abs=0)
                assert result[i, j] + result[j, i] == pytest.approx(1, rel=0, abs=3e-16)
