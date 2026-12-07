"""Per-slot independent evidence for cancellation at survival distribution tails."""
import numpy as np
import pytest
from scipy.integrate import quad
from scipy.stats import expon, weibull_min

from futodds.science import survival


pytestmark = pytest.mark.hard


def test_slot_74_exponential_preserves_early_event_mass():
    t = np.array([0.0, 1e-20, 1e-12, 0.1, 3.0, 100.0])
    oracle = expon(scale=2.0)
    actual = survival.exponential_hazard_model(t, 0.5)
    np.testing.assert_allclose(actual["cdf"], oracle.cdf(t), rtol=2e-14, atol=0)
    np.testing.assert_allclose(actual["survival"], oracle.sf(t), rtol=2e-14, atol=0)
    assert np.all(np.diff(actual["cdf"]) >= 0)


def test_slot_75_weibull_preserves_early_event_mass():
    t = np.array([0.0, 1e-16, 1e-9, 0.5, 2.0, 10.0])
    oracle = weibull_min(c=1.5, scale=2.0)
    actual = survival.weibull_hazard_model(t, shape=1.5, scale=2.0)
    np.testing.assert_allclose(actual["cdf"], oracle.cdf(t), rtol=3e-14, atol=0)
    np.testing.assert_allclose(actual["survival"], oracle.sf(t), rtol=3e-14, atol=0)
    assert np.all(np.diff(actual["cdf"]) >= 0)


def test_slot_77_competing_risks_matches_density_integration_and_survival():
    rates = (0.25, 0.75, 0.0)
    t = np.array([0.0, 1e-20, 1e-9, 0.5, 10.0, 80.0])
    event_time = expon(scale=1.0)
    # Integrate each cause's density; do not generate expectations using the
    # production closed form (share multiplied by 1 - exp(-total * t)).
    incidence = [[quad(lambda u: rate * event_time.sf(u), 0.0, end,
                       epsabs=0, epsrel=1e-12)[0] for end in t] for rate in rates]
    observed = survival.competing_risks_cif(t, rates)
    np.testing.assert_allclose(observed["cif"], incidence, rtol=2e-13, atol=0)
    np.testing.assert_allclose(observed["survival"], event_time.sf(t), rtol=2e-14, atol=0)
    np.testing.assert_allclose(observed["cif"].sum(axis=0), observed["event_cdf"], rtol=2e-14, atol=0)
