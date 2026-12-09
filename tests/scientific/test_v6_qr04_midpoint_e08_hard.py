"""Independent high-precision checks of QR04's small nonzero multipliers."""
import math
from decimal import Decimal, localcontext

import numpy as np
import pytest

from futodds.science.quant_research import max_entropy_count_distribution


def _decimal_theta(mean, n):
    """Solve the original moment equation, without centered floating arithmetic."""
    with localcontext() as ctx:
        ctx.prec = 85
        m = Decimal.from_float(mean)
        if n == 2:
            q = m - 1
            r = (q + (q * q + 4 * m * (2 - m)).sqrt()) / (2 * (2 - m))
            return float(-r.ln())
        low, high = Decimal(-1), Decimal(1)
        for _ in range(225):
            theta = (low + high) / 2
            weights = [(-theta * k).exp() for k in range(n + 1)]
            if sum(k * w for k, w in enumerate(weights)) > m * sum(weights):
                low = theta
            else:
                high = theta
        return float((low + high) / 2)


@pytest.mark.hard
@pytest.mark.parametrize("n", [2, 3, 16])
@pytest.mark.parametrize("direction", [-math.inf, math.inf])
def test_e08_qr04_nonzero_tilt_at_adjacent_midpoint(n, direction):
    mean = math.nextafter(n / 2, direction)
    result = max_entropy_count_distribution(mean, support_max=n)
    expected = _decimal_theta(mean, n)
    assert math.copysign(1, result["theta"]) == math.copysign(1, expected)
    assert result["theta"] == pytest.approx(expected, rel=5e-14, abs=0)
    assert np.all(result["pmf"] > 0)
    assert math.fsum(result["pmf"]) == pytest.approx(1.0, rel=2e-15)


@pytest.mark.hard
@pytest.mark.parametrize("n", [2, 9])
@pytest.mark.parametrize("side", [-1, 1])
def test_e08_qr04_accurate_at_scaled_solver_branch_limit(n, side):
    midpoint = n / 2
    mean = midpoint + side * midpoint / 128
    actual = max_entropy_count_distribution(mean, support_max=n)["theta"]
    assert actual == pytest.approx(_decimal_theta(mean, n), rel=5e-14, abs=0)

