"""Synthetic edge oracles for the QR06–QR08 laboratory routines."""
from fractions import Fraction
from itertools import product
import math
import unittest
from unittest.mock import patch

import numpy as np

from futodds.science import quant_research as qr
from futodds.science.b3_common import ScienceBatch3Error

_CHECK = unittest.TestCase()


def test_qr06_equal_rate_and_exposure_even_when_sum_overflows():
    # A sum of two independent Geometric(1/2) counts has PMF (k+1)/2**(k+2).
    k = np.arange(21)
    expected = [float(Fraction(int(i) + 1, 2 ** (int(i) + 2))) for i in k]
    for rate in (1e-300, 1.0, 1e308):
        np.testing.assert_allclose(qr.cox_gamma_poisson_pmf(k, 2.0, rate, rate),
                                   expected, rtol=2e-13, atol=0)


def test_qr06_unequal_extreme_ratio_keeps_representable_tail():
    # Geometric continuation odds 1e-300; the k=1 mass is approximately 1e-300.
    got = qr.cox_gamma_poisson_pmf([0, 1, 2], 1, 1e150, 1e-150)
    _CHECK.assertAlmostEqual(got[1] / 1e-300, 1.0, places=12)
    _CHECK.assertEqual(list(got[::2]), [1.0, 0.0])


def test_qr06_nonfinite_or_nonintegral_counts_and_parameters():
    for count in (float("inf"), float("nan"), 1.25, -1):
        with _CHECK.subTest(count=count), _CHECK.assertRaises(ScienceBatch3Error):
            qr.cox_gamma_poisson_pmf([count], 2, 1, 1)
    for args in ((math.inf, 1, 1), (2, math.inf, 1), (2, 1, math.nan)):
        with _CHECK.subTest(args=args), _CHECK.assertRaises(ScienceBatch3Error):
            qr.cox_gamma_poisson_pmf([1], *args)


def test_qr06_complex_shapes_rates_and_counts_are_never_real_projected():
    for params in ((np.complex128(2 + 0j), 1, 1),
                   (2, np.complex128(1 + 1j), 1),
                   (2, 1, np.array(np.complex128(1 + 1j), dtype=object))):
        with _CHECK.subTest(params=params), _CHECK.assertRaisesRegex(ScienceBatch3Error, "must be real"):
            qr.cox_gamma_poisson_pmf([1], *params)
    with _CHECK.assertRaisesRegex(ScienceBatch3Error, "must be real"):
        qr.cox_gamma_poisson_pmf(np.array([1 + 1j], dtype=object), 2, 1, 1)


def test_qr07_rounded_stochastic_input_remains_a_distribution():
    pi = [.5, .5 + 2e-10]
    # All states emit symbol zero with exact probability one after normalization.
    A, B = [[1, 8e-10], [0, 1]], [[1 - 4e-10], [1]]
    reviewer_case = qr.hmm_forward_backward([.5, .5], A, [[1], [1]], [0] * 30)
    _CHECK.assertAlmostEqual(reviewer_case["loglik"], 0, places=13)
    actual = qr.hmm_forward_backward(pi, A, B, [0] * 30)
    _CHECK.assertAlmostEqual(actual["loglik"], 0, places=13)
    expected_initial = np.array(pi) / sum(pi)
    np.testing.assert_allclose(actual["posterior"][0], expected_initial, atol=1e-14)
    expected_end_a = expected_initial[0] * (1 / (1 + 8e-10)) ** 29
    np.testing.assert_allclose(actual["posterior"][-1], [expected_end_a, 1 - expected_end_a], atol=1e-14)
    _CHECK.assertLessEqual(qr.hmm_viterbi(pi, A, B, [0] * 30)["log_prob"], 0)
    with _CHECK.assertRaises(ScienceBatch3Error):
        qr.hmm_forward_backward(pi, [[1, 2e-9], [0, 1]], B, [0])


def test_qr07_reject_complex_dtype_and_complex_objects_before_cast():
    base = [[1, 0], [[1, 0], [0, 1]], [[1, 0], [0, 1]], [0]]
    for runner in (qr.hmm_forward_backward, qr.hmm_viterbi):
        for index in range(len(base)):
            for dtype in (np.complex128, object):
                inputs = base.copy()
                invalid = np.array(base[index], dtype=dtype)
                invalid.flat[0] = np.complex128(1 + 2j)
                inputs[index] = invalid
                with (_CHECK.subTest(runner=runner.__name__, index=index, dtype=dtype),
                      _CHECK.assertRaisesRegex(ScienceBatch3Error, "must be real")):
                    runner(*inputs)


def test_qr07_exact_rational_path_oracle_with_structural_zero():
    F = Fraction
    pi = [F(3, 5), F(2, 5)]
    trans = [[F(3, 4), F(1, 4)], [F(1, 3), F(2, 3)]]
    emit = [[F(4, 5), F(1, 5)], [F(0), F(1)]]
    obs = [1, 0, 1, 1]
    masses = {}
    for path in product(range(2), repeat=len(obs)):
        emission = math.prod(emit[s][o] for s, o in zip(path, obs))
        transition = math.prod(trans[i][j] for i, j in zip(path[:-1], path[1:]))
        masses[path] = pi[path[0]] * emission * transition
    norm = sum(masses.values())
    expected_states = [[float(sum(p for path, p in masses.items() if path[t] == k) / norm)
                        for k in range(2)] for t in range(len(obs))]
    smoothed = qr.hmm_forward_backward(pi, trans, emit, obs)
    np.testing.assert_allclose(smoothed["posterior"], expected_states, atol=1e-13)
    _CHECK.assertAlmostEqual(smoothed["loglik"], math.log(float(norm)), places=13)
    best = max(masses, key=masses.__getitem__)
    decoded = qr.hmm_viterbi(pi, trans, emit, obs)
    _CHECK.assertEqual(tuple(decoded["path"]), best)
    _CHECK.assertAlmostEqual(decoded["log_prob"], math.log(float(masses[best])), places=13)


def test_qr07_representable_logmass_of_tiny_path():
    # Initial probability and same-state emission are 1e-250; path mass is
    # 1e-500, subnormal/impossible in linear space but finite logarithm.
    pi, trans, emit = [1e-250, 1.0], [[1, 0], [0, 1]], [[1e-250, 1.0], [0, 1]]
    actual = qr.hmm_forward_backward(pi, trans, emit, [0])
    _CHECK.assertAlmostEqual(actual["loglik"], -500 * math.log(10), places=11)
    np.testing.assert_array_equal(actual["posterior"], [[1.0, 0.0]])


def test_qr07_invalid_simplex_fraction_symbol_and_impossible_path():
    for runner in (qr.hmm_forward_backward, qr.hmm_viterbi):
        for args in (([-0.1, 1.1], [[1, 0], [0, 1]], [[1, 0], [0, 1]], [1]),
                     ([1, 0], [[1.01, -0.01], [0, 1]], [[1, 0], [0, 1]], [0]),
                     ([1, 0], [[1, 0], [0, 1]], [[1.01, -0.01], [0, 1]], [0]),
                     ([1, 0], [[1, 0], [0, 1]], [[1, 0], [0, 1]], [0.5]),
                     ([1, 0], [[1, 0], [0, 1]], [[1, 0], [0, 1]], [math.inf])):
            with _CHECK.subTest(runner=runner.__name__, args=args), _CHECK.assertRaises(ScienceBatch3Error):
                runner(*args)
        with _CHECK.assertRaisesRegex(ScienceBatch3Error, "impossible"):
            runner([1, 0], [[1, 0], [0, 1]], [[1, 0], [0, 1]], [0, 1])


def test_qr07_full_sequence_smoothing_depends_on_future_symbols():
    # State persists; the second symbol completely identifies the state only
    # in case 0 (the first symbol is shared, so the prefix is not decisive).
    pi, trans, emit = [0.5, 0.5], [[1, 0], [0, 1]], [[0.5, 0.5], [0, 1]]
    a = qr.hmm_forward_backward(pi, trans, emit, [1, 0])["posterior"][0]
    b = qr.hmm_forward_backward(pi, trans, emit, [1, 1])["posterior"][0]
    np.testing.assert_array_equal(a, [1.0, 0.0])
    np.testing.assert_allclose(b, [0.2, 0.8], atol=1e-15)


def test_qr08_fixed_proposals_closed_form_weighted_moments():
    # Inject known proposals; solve the two-point weighted posterior and
    # predictive density independently. This isolates weight/summary math.
    class FixtureRandom:
        def __init__(self):
            self.samples = iter((np.zeros(2), np.array([-1.0, 1.0])))

        def normal(self, *args):
            return next(self.samples)

        def choice(self, *args, **kwargs):
            return np.array([0, 1])

    with patch.object(qr.np.random, "default_rng", return_value=FixtureRandom()):
        got = qr.bootstrap_particle_filter([1.0], a=.5, q=1, r=1, m0=0, p0=1, n_particles=2)
    expected_mean = math.tanh(1.0)
    np.testing.assert_allclose(got["mean"], [expected_mean], atol=2e-15)
    np.testing.assert_allclose(got["var"], [1 - expected_mean ** 2], atol=2e-15)
    _CHECK.assertAlmostEqual(got["loglik"], math.log((1 + math.exp(-2)) / (2 * math.sqrt(2 * math.pi))), places=15)


def test_qr08_extreme_finite_variance_does_not_overflow_normalizer():
    got = qr.bootstrap_particle_filter([0], a=0, q=1, r=1e308, m0=0, p0=1, n_particles=16)
    expected = -0.5 * (math.log(2 * math.pi) + math.log(1e308))
    _CHECK.assertAlmostEqual(got["loglik"], expected, places=12)


def test_qr08_reject_complex_observations_and_parameters():
    base = dict(a=0, q=1, r=1, m0=0, p0=1, n_particles=16)
    for key in ("a", "m0", "q", "r", "p0", "n_particles", "seed"):
        with _CHECK.subTest(key=key), _CHECK.assertRaisesRegex(ScienceBatch3Error, "must be real"):
            qr.bootstrap_particle_filter([0], **(base | {key: np.complex128(1 + 2j)}))
    for dtype in (np.complex128, object):
        with _CHECK.subTest(dtype=dtype), _CHECK.assertRaisesRegex(ScienceBatch3Error, "must be real"):
            qr.bootstrap_particle_filter(np.array([np.complex128(1 + 2j)], dtype=dtype), **base)


def test_qr08_invalid_a_m0_and_all_likelihood_collapse():
    base = dict(a=0, q=1, r=1, m0=0, p0=1, n_particles=16)
    for invalid in ({"a": math.inf}, {"m0": math.nan}):
        with _CHECK.subTest(invalid=invalid), _CHECK.assertRaises(ScienceBatch3Error):
            qr.bootstrap_particle_filter([0], **(base | invalid))
    with _CHECK.assertRaisesRegex(ScienceBatch3Error, "likelihood collapsed"):
        qr.bootstrap_particle_filter([1e308], **base)


if __name__ == "__main__":
    tests = [fn for name, fn in globals().items() if name.startswith("test_") and callable(fn)]
    suite = unittest.TestSuite(unittest.FunctionTestCase(fn) for fn in tests)
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
