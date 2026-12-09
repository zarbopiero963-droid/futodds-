"""Independent bounded SD04/05 scientific fixtures: no provider or match data."""
import math
import unittest
from unittest.mock import patch

import numpy as np
from futodds.science.b3_common import ScienceBatch3Error
from futodds.science.scientific_discovery import local_elasticities, run_experiment_grid


class DiscoveryGridTests(unittest.TestCase):
    __test__ = False  # Pytest registers module-level exact JUnit nodes below.

    def test_external_golden_hash_and_seed_for_key_permutation(self):
        expected = [
            ("181ccf245ed903edbd8f768f98d7e39c1bc42878a5231ce0f987a351369bb228", 404541220),
            ("8588cc2da9a0f21e0a85eec7281c503807df28165a88cb5883202434531db9c9", 2240334893),
            ("05d1e3b000066bace05e5b61ed480cc86eb09bd46177760f2ce33d03aa3dca3d", 97641392),
            ("b13cc183ccd7316b28aaa4aa62771643d22ada236774724dd950ec2375cd1a2f", 2973548931),
        ]
        for grid in ({"alpha": [.1, .3], "beta": [2, 4]}, {"beta": [2, 4], "alpha": [.1, .3]}):
            out = run_experiment_grid(lambda alpha, beta, seed: seed, grid, seed=17)
            self.assertEqual([(r["config_sha256"], r["result"]) for r in out], expected)

    def test_literal_seed_collision_and_duplicate_configs_never_run(self):
        # Distinct SHA-256 digests share first eight hex digits 1d027130.
        # Generated independently from json.dumps sort_keys default encoding.
        def forbidden(**kw):
            self.fail("callback ran before grid preflight completed")
        for values in ([9, 5850, 17628], [0, {"b": 2, "a": 1}, {"a": 1, "b": 2}]):
            with self.subTest(values=values), self.assertRaisesRegex(ScienceBatch3Error, "collision"):
                run_experiment_grid(forbidden, {"value": values})

    def test_rejects_noncanonical_values_reserved_keys_and_surrogates(self):
        for grid in ({"seed": [1]}, {"x": [float("inf")]}, {"x": [float("nan")]},
                     {"x": [{1: "not-string"}]}, {"x": [(1, 2)]}, {"x": [{1, 2}]},
                     {"x": ["\ud83d\ude00", "😀"]}, {"x": [object()]}):
            with self.subTest(grid=grid), self.assertRaises(ScienceBatch3Error):
                run_experiment_grid(lambda **args: self.fail("must reject before dispatch"), grid)

    def test_shared_json_dag_is_bounded_before_encoding(self):
        node = [1]
        for _ in range(24):
            node = [node, node]
        with patch("futodds.science.scientific_discovery.json.dumps",
                   side_effect=AssertionError("serializer ran before the budget check")):
            with self.assertRaisesRegex(ScienceBatch3Error, "before encoding"):
                run_experiment_grid(lambda **args: self.fail("must not dispatch"), {"x": [node]})
        leaf = [1, 2]
        f = lambda **args: args["seed"]
        self.assertEqual(run_experiment_grid(f, {"x": [[leaf, leaf]]}),
                         run_experiment_grid(f, {"x": [[[1, 2], [1, 2]]]}))

    def test_callback_mutation_does_not_change_config_or_input(self):
        menu = {"config": [{"items": [1, 2]}]}
        def rewrite(config, seed):
            config["items"].append(3)
            return config
        row, = run_experiment_grid(rewrite, menu)
        self.assertEqual(menu["config"][0], row["config"]["config"])
        self.assertEqual(row["config"]["config"]["items"], [1, 2])
        self.assertEqual(row["result"]["items"], [1, 2, 3])


class LocalElasticityTests(unittest.TestCase):
    __test__ = False  # Pytest registers module-level exact JUnit nodes below.

    def test_analytic_monomial_and_linear(self):
        x = [1.25, 2.]
        got = local_elasticities(lambda z: 3*z[0]**2*z[1], x, rel_step=2**-13)
        np.testing.assert_allclose(got["gradient"], [15., 4.6875], rtol=0, atol=1e-10)
        np.testing.assert_allclose(got["elasticity"], [2., 1.], rtol=0, atol=1e-11)
        zero = local_elasticities(lambda z: 3*z[0]-2*z[1], [2, 3])
        np.testing.assert_allclose(zero["gradient"], [3, -2], rtol=0, atol=1e-10)
        self.assertTrue(np.isnan(zero["elasticity"]).all())

    def test_actual_asymmetric_floats_not_requested_step(self):
        # At x=1 paired ULP neighbours have displacements 2**-53 and 2**-52.
        seen = []
        def linear(z):
            seen.append(float(z[0]))
            return z[0]
        got = local_elasticities(linear, [1.], rel_step=2**-54)
        self.assertEqual(seen, [1., math.nextafter(1., -math.inf), math.nextafter(1., math.inf)])
        self.assertEqual(got["gradient"].tolist(), [1.])
        self.assertEqual(got["elasticity"].tolist(), [1.])
        # The neighbouring quadratic values are 1/4 and 1 while
        # their actual distances are unequal. A simple secant is nonzero.
        quadratic = lambda z: ((z[0] - 1.) * 2**52)**2
        got = local_elasticities(quadratic, [1.], rel_step=2**-54)
        self.assertEqual(got["gradient"].tolist(), [0.])
        # Numerator and requested central denominator both exceed float max.
        got = local_elasticities(lambda z: z[0], [0], rel_step=1e308)
        self.assertEqual(got["gradient"].tolist(), [1.])

    def test_callback_must_be_finite_scalar_at_baseline_and_both_sides(self):
        for bad in [math.inf, math.nan, np.array([3]), 1+3j, "3"]:
            with self.subTest(bad=bad), self.assertRaisesRegex(ScienceBatch3Error, "finite real scalar"):
                local_elasticities(lambda z: 1. if z[0] == 0 else bad, [0.])
        with self.assertRaisesRegex(ScienceBatch3Error, "finite real scalar"):
            local_elasticities(lambda z: math.nan, [0.])
        with self.assertRaisesRegex(ScienceBatch3Error, "finite perturbations"):
            local_elasticities(lambda z: z[0], [math.nextafter(math.inf, 0.)])
        with self.assertRaisesRegex(ScienceBatch3Error, "gradient not representable"):
            local_elasticities(lambda z: float(np.sign(z[0])), [0.], rel_step=5e-324)

    def test_callback_cannot_modify_baseline_or_other_axis(self):
        source = np.array([3., 1.])
        def changes_input(z):
            out = z[0] - z[1]
            z[:] = 0.
            return out
        got = local_elasticities(changes_input, source)
        np.testing.assert_array_equal(source, [3, 1])
        np.testing.assert_allclose(got["gradient"], [1, -1], rtol=0, atol=1e-11)


def test_external_golden_hash_and_seed_for_key_permutation():
    DiscoveryGridTests('test_external_golden_hash_and_seed_for_key_permutation').debug()


def test_literal_seed_collision_and_duplicate_configs_never_run():
    DiscoveryGridTests('test_literal_seed_collision_and_duplicate_configs_never_run').debug()


def test_rejects_noncanonical_values_reserved_keys_and_surrogates():
    DiscoveryGridTests('test_rejects_noncanonical_values_reserved_keys_and_surrogates').debug()


def test_shared_json_dag_is_bounded_before_encoding():
    DiscoveryGridTests('test_shared_json_dag_is_bounded_before_encoding').debug()


def test_callback_mutation_does_not_change_config_or_input():
    DiscoveryGridTests('test_callback_mutation_does_not_change_config_or_input').debug()


def test_analytic_monomial_and_linear():
    LocalElasticityTests('test_analytic_monomial_and_linear').debug()


def test_actual_asymmetric_floats_not_requested_step():
    LocalElasticityTests('test_actual_asymmetric_floats_not_requested_step').debug()


def test_callback_must_be_finite_scalar_at_baseline_and_both_sides():
    LocalElasticityTests('test_callback_must_be_finite_scalar_at_baseline_and_both_sides').debug()


def test_callback_cannot_modify_baseline_or_other_axis():
    LocalElasticityTests('test_callback_cannot_modify_baseline_or_other_axis').debug()

if __name__ == "__main__":
    unittest.main()
