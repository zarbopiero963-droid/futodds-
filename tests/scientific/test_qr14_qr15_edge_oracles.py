"""Independent exact scalar and active-set references for E08 QR14–QR15."""
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations
import math

import numpy as np
import pytest

from futodds.science import quant_research as qr
from futodds.science.b3_common import ScienceBatch3Error


def _scalar_hajek_aipw(y, treated, propensity, m1, m0, clip):
    """Expand actual arithmetic on each arm using exact binary-rational inputs."""
    y, e, m1, m0 = ([Fraction(float(x)) for x in vec] for vec in (y, propensity, m1, m0))
    c = Fraction(float(clip))
    e = [max(c, min(1 - c, p)) for p in e]
    both = 0
    psi = []
    for arm in (0, 1):
        ids = [i for i, t in enumerate(treated) if t == arm]
        pp = e if arm else [1 - p for p in e]
        w = [1 / pp[i] for i in ids]
        mean = sum(y[i] * a for i, a in zip(ids, w, strict=True)) / sum(w)
        both += mean if arm == 1 else -mean
    for i, t in enumerate(treated):
        psi.append(m1[i] - m0[i] + t * (y[i] - m1[i]) / e[i]
                   - (1 - t) * (y[i] - m0[i]) / (1 - e[i]))
    estimated = sum(psi) / len(psi)
    var = sum((point - estimated) ** 2 for point in psi) / (len(psi) * (len(psi) - 1))
    with localcontext() as ctx:
        ctx.prec = 100
        se = (Decimal(var.numerator) / Decimal(var.denominator)).sqrt()
    return dict(ate_ipw=float(both), ate_aipw=float(estimated), se_aipw=float(se))


@pytest.mark.parametrize("clip", [0.0, .125, .49])
def test_qr14_exact_scalar_oracle_with_clipping(clip):
    y = [2, -1, 6, 8, 1, -3]
    t = [1, 0, 0, 1, 0, 1]
    e = [.03125, .875, .4375, .96875, .125, .6875]
    m1 = [1, 2, 0, 1, 2, 4]
    m0 = [-1, 2, 1, 4, -1, 1]
    expected = _scalar_hajek_aipw(y, t, e, m1, m0, clip)
    assert qr.ipw_average_treatment_effect(y, t, e, mu1=m1, mu0=m0, clip=clip) == pytest.approx(
        expected, rel=2e-14, abs=1e-14)


def test_qr14_hajek_subnormal_denominator_and_aipw_cancellation():
    tiny = math.nextafter(0, 1)
    result = qr.ipw_average_treatment_effect([3, -2, 8], [1, 0, 1], [tiny, .5, .5], clip=0)
    assert result == {"ate_ipw": 5.0}
    out = qr.ipw_average_treatment_effect([0., 0.], [1, 0], [.5, .5], mu1=[1e308] * 2,
                                          mu0=[-1e308] * 2)
    assert out == {"ate_ipw": 0.0, "ate_aipw": 0.0, "se_aipw": 0.0}
    with pytest.raises(ScienceBatch3Error, match="not representable"):
        qr.ipw_average_treatment_effect([1e308, -1e308], [1, 0], [.5, .5])


def test_qr14_hajek_tiny_relative_weight_and_common_outcome_level():
    tiny = math.nextafter(0, 1)
    result = qr.ipw_average_treatment_effect([0., 0., 1e308], [1, 0, 1],
                                             [tiny, .5, .75], clip=0)
    expected = _scalar_hajek_aipw([0., 0., 1e308], [1, 0, 1], [tiny, .5, .75],
                                  [0.] * 3, [0.] * 3, 0)["ate_ipw"]
    assert result["ate_ipw"] == pytest.approx(expected, rel=2e-15, abs=0)
    origin = 2 ** 52
    result = qr.ipw_average_treatment_effect([origin + 1, origin, origin, origin],
                                             [1, 1, 0, 0], [.5, .25, .5, .5], clip=0)
    assert result["ate_ipw"] == pytest.approx(1/3, rel=2e-15, abs=0)


def test_qr14_tiny_but_representable_aipw_uncertainty():
    y = [1e-200, -2e-200, 3e-200, 4e-200]
    t, e, models = [1, 0, 1, 0], [.5] * 4, [0.] * 4
    expected = _scalar_hajek_aipw(y, t, e, models, models, 0)
    actual = qr.ipw_average_treatment_effect(y, t, e, mu1=models, mu0=models, clip=0)
    assert actual["se_aipw"] > 0
    assert actual == pytest.approx(expected, rel=2e-14, abs=0)


def test_qr14_aipw_small_uncertainty_at_large_common_score():
    origin = 2 ** 52
    y, t, e = [origin, .125], [1, 0], [.5, .25]
    m1, m0 = [origin, origin], [0, 0]
    expected = _scalar_hajek_aipw(y, t, e, m1, m0, 0)
    actual = qr.ipw_average_treatment_effect(y, t, e, mu1=m1, mu0=m0, clip=0)
    assert actual["se_aipw"] == pytest.approx(1/12, rel=2e-15, abs=0)
    assert actual == pytest.approx(expected, rel=2e-14, abs=0)


def test_qr14_hajek_subtracts_exact_arm_means_before_rounding():
    location = 2 ** 54
    y, t, e = [location + 4, 0, location, 0], [1, 1, 0, 0], [.75, .25, .25, .75]
    reference = _scalar_hajek_aipw(y, t, e, [0] * 4, [0] * 4, 0)
    assert reference["ate_ipw"] == 1
    assert qr.ipw_average_treatment_effect(y, t, e, clip=0)["ate_ipw"] == 1


def test_qr14_aipw_exact_score_accumulation_before_rounding():
    y, t, e = [5e307, .5, 5e307, 0.], [1, 1, 0, 0], [.5] * 4
    reference = _scalar_hajek_aipw(y, t, e, [0] * 4, [0] * 4, 0)
    got = qr.ipw_average_treatment_effect(y, t, e, mu1=[0] * 4, mu0=[0] * 4, clip=0)
    assert reference["ate_aipw"] == .25
    assert got["ate_aipw"] == .25
    assert got["se_aipw"] == pytest.approx(reference["se_aipw"], rel=2e-15, abs=0)


def test_qr14_complement_of_subnormal_propensity_stays_exact():
    y, t, e = [0., 1e308], [1, 0], [.5, math.ulp(0.)]
    m1, m0 = [0., 1e308], [0., 0.]
    reference = _scalar_hajek_aipw(y, t, e, m1, m0, 0)
    got = qr.ipw_average_treatment_effect(y, t, e, mu1=m1, mu0=m0, clip=0)
    assert reference["ate_aipw"] < 0
    assert got["ate_aipw"] == reference["ate_aipw"]
    assert got["se_aipw"] == pytest.approx(reference["se_aipw"], rel=2e-15, abs=0)


def test_qr14_refuses_bad_alignment_positivity_clip_and_nuisance():
    valid = ([0., 1.], [0, 1], [.25, .75])
    for clip in (-.01, .5, .8, math.inf, math.nan, np.complex128(.1)):
        with pytest.raises(ScienceBatch3Error, match="clip"):
            qr.ipw_average_treatment_effect(*valid, clip=clip)
    for reason, kwargs in (("both nuisance", {"mu0": [0., 0.]}),
                           ("must align", {"mu0": [0.], "mu1": [0.]}),
                           ("one-dimensional", {"mu0": [[0., 0.]], "mu1": [0., 0.]}),
                           ("must be finite", {"mu0": [0., np.inf], "mu1": [0., 0.]}),
                           ("must be real", {"mu0": [0j, 0j], "mu1": [0., 0.]})):
        with pytest.raises(ScienceBatch3Error, match=reason):
            qr.ipw_average_treatment_effect(*valid, **kwargs)
    with pytest.raises(ScienceBatch3Error, match="must lie in"):
        qr.ipw_average_treatment_effect(*valid[:2], [0., .75], clip=.125)
    with pytest.raises(ScienceBatch3Error, match="must align"):
        qr.ipw_average_treatment_effect(*valid[:2], [.25])


def _exhaustive_kkt_oracle(v, z):
    """Enumerate all active sets, then test stationarity plus complementarity."""
    x = [Fraction(float(t)) for t in v]
    z = Fraction(float(z))
    s = set(range(len(x)))
    found = []
    for k in range(1, len(x) + 1):
        for active in combinations(s, k):
            multiplier = (sum(x[i] for i in active) - z) / k
            if (any(x[i] <= multiplier for i in active)
                    or any(x[j] > multiplier for j in s.difference(active))):
                continue
            w = [x[i] - multiplier if i in active else Fraction(0) for i in range(len(x))]
            assert sum(w) == z
            found.append(w)
    assert len(found) == 1
    return list(map(float, found[0]))


@pytest.mark.parametrize("scores,mass", [
    ([.5, 1.25, -.25], 1.0), ([1., 1., 0., -3.], .75),
    ([-1e308, 1e308, 1e308], 1.0),
    ([1e308, 1e308, 1e308], 1e308),
    ([1e308, 1e308], 1e-320),
])
def test_qr15_exhaustive_active_set_kkt(scores, mass):
    expected = _exhaustive_kkt_oracle(scores, mass)
    found = qr.project_to_simplex(scores, z=mass)
    np.testing.assert_array_equal(found, expected)
    assert math.fsum(found) == pytest.approx(mass, rel=2e-15, abs=0)


@pytest.mark.parametrize("offset", [2**50, -(2**50)])
def test_qr15_translation_and_permutation_at_preserved_spacing(offset):
    initial = np.array([-.75, .25, 1., 1.25, 0.])
    perm = np.array([3, 0, 4, 1, 2])
    expected = _exhaustive_kkt_oracle(initial, 1.5)
    np.testing.assert_array_equal(qr.project_to_simplex(initial + offset, 1.5), expected)
    np.testing.assert_array_equal(qr.project_to_simplex(initial[perm] + offset, 1.5),
                                  np.array(expected)[perm])


def test_qr15_bad_mass_complex_shapes_and_unrepresentable_distribution():
    for mass in (0, -1, math.inf, np.complex128(1)):
        with pytest.raises(ScienceBatch3Error):
            qr.project_to_simplex([1., 1.], mass)
    for scores in ([[1., 1.]], [None, 1.], np.array([1 + 1j], dtype=object)):
        with pytest.raises(ScienceBatch3Error):
            qr.project_to_simplex(scores)
    with pytest.raises(ScienceBatch3Error, match="mass not representable"):
        qr.project_to_simplex([1., 1.], math.nextafter(0, 1))
