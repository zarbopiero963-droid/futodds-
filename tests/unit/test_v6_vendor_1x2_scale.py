"""Regression cases for the units of Batch 3B's real-data calibration inputs."""

import numpy as np
import pytest

from tests.real_data.batch3_real import vendor_1x2_probability_triplets


@pytest.mark.fast
@pytest.mark.parametrize("scale", [1, 100])
def test_vendor_1x2_preserves_probability_units(scale):
    probabilities = np.array([[0.55, 0.13, 0.32], [0.2, 0.5, 0.3]])
    actual = vendor_1x2_probability_triplets(probabilities * scale)
    assert np.allclose(actual, probabilities, rtol=0, atol=1e-15)


@pytest.mark.hard
@pytest.mark.parametrize("values", [
    [[0.55, 0.13, 0.32], [20.0, 50.0, 30.0]],
    [[25.0, 25.0, 30.0]],
    [[float("nan"), 0.3, 0.7]],
])
def test_vendor_1x2_refuses_incoherent_scales(values):
    with pytest.raises(ValueError):
        vendor_1x2_probability_triplets(np.array(values))
