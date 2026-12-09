"""E08 slots 74/75: explicit parameter domain and Weibull shape-one limit."""
from decimal import Decimal, localcontext
import math

import numpy as np
import pytest

from futodds.science.batch2_common import ScienceBatch2Error
from futodds.science.survival import exponential_hazard_model, weibull_hazard_model


@pytest.mark.hard
@pytest.mark.parametrize("rate", [-1.0, -math.inf, math.inf, math.nan])
def test_e08_74_rejects_nonfinite_or_negative_rate(rate):
    with pytest.raises(ScienceBatch2Error):
        exponential_hazard_model([0.0, 1.0], rate)


@pytest.mark.hard
@pytest.mark.parametrize("field", ["shape", "scale"])
@pytest.mark.parametrize("value", [0.0, -1.0, math.nan, math.inf, -math.inf])
def test_e08_75_rejects_nonpositive_or_nonfinite_parameter(field, value):
    values = {"shape": 1.5, "scale": 2.0}
    values[field] = value
    with pytest.raises(ScienceBatch2Error):
        weibull_hazard_model([0.0, 1.0], **values)


@pytest.mark.hard
@pytest.mark.parametrize("scale", [0.125, 3.0, 1e-250, 1e250])
def test_e08_74_75_unit_shape_matches_independent_exponential_fields(scale):
    # Independent rate from the exact submitted binary64 scale.
    times = [0.0, scale * 1e-25, scale * 0.125, scale, scale * 64.0]
    with localcontext() as ctx:
        ctx.prec = 100
        lam = Decimal(1) / Decimal.from_float(scale)
        cum = [Decimal.from_float(t) * lam for t in times]
        surv = [(-h).exp() for h in cum]
        wanted = {
            "hazard": [lam] * len(times),
            "cumulative_hazard": cum,
            "survival": surv,
            "cdf": [Decimal(1) - x for x in surv],
            "pdf": [lam * x for x in surv],
        }
    for result in (exponential_hazard_model(times, 1.0 / scale),
                   weibull_hazard_model(times, shape=1.0, scale=scale)):
        assert set(result) == set(wanted)
        for key, values in wanted.items():
            np.testing.assert_allclose(result[key], [float(v) for v in values], rtol=6e-13, atol=0)


@pytest.mark.hard
@pytest.mark.parametrize("scale", [1.5, math.ldexp(1.5, -500), math.ldexp(1.5, 500)])
def test_e08_75_large_shape_resolves_adjacent_floats_at_scale(scale):
    # The exact submitted binary64 ages straddle scale by one ULP. Dividing
    # in binary64 before taking the log erases precision that shape amplifies.
    shape = 1e16
    ages = [math.nextafter(scale, 0.0), scale, math.nextafter(scale, math.inf)]
    with localcontext() as ctx:
        ctx.prec = 100
        k = Decimal.from_float(shape)
        lam = Decimal.from_float(scale)
        logs = [(Decimal.from_float(age) / lam).ln() for age in ages]
        cum = [(k * l).exp() for l in logs]
        haz = [(k - Decimal(1)) * l for l in logs]
        haz = [k / lam * h.exp() for h in haz]
        surv = [(-h).exp() for h in cum]
        wanted = {
            "hazard": haz,
            "cumulative_hazard": cum,
            "survival": surv,
            "cdf": [Decimal(1) - p for p in surv],
            "pdf": [h * p for h, p in zip(haz, surv)],
        }
    actual = weibull_hazard_model(ages, shape=shape, scale=scale)
    for key, values in wanted.items():
        np.testing.assert_allclose(actual[key], [float(v) for v in values], rtol=6e-13, atol=0)
