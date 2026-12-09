"""Bounded tests; consume the standalone fixture via standard import."""
from fractions import Fraction as F
import random
import unittest

from projection_contract import project


class ProjectionTest(unittest.TestCase):
    def test_exact_hand_oracle(self):
        fixture = project([[F(1, 10), F(2, 10)], [F(3, 10), F(4, 10)]])
        self.assertEqual(fixture["1x2"], {
            "home": (F(3, 10),) * 2, "draw": (F(5, 10),) * 2,
            "away": (F(2, 10),) * 2})
        self.assertEqual(fixture["btts"]["yes"], (F(4, 10),) * 2)
        self.assertEqual(fixture["totals"][1], (F(5, 10),) * 2)
        self.assertEqual(fixture["over"][1], (F(4, 10),) * 2)
        self.assertEqual(fixture["under"][1], (F(6, 10),) * 2)

    def test_explicit_tail_changes_markets(self):
        fixture = project([[F(1, 2)]], {(0, 2): F(1, 5), (3, 1): F(3, 10)})
        self.assertTrue(fixture["closed_tail"])
        self.assertEqual(fixture["retained"], F(1, 2))
        self.assertEqual(fixture["1x2"]["away"], (F(1, 5),) * 2)
        self.assertEqual(fixture["over"][2], (F(3, 10),) * 2)
        self.assertEqual(fixture["btts"]["yes"], (F(3, 10),) * 2)

    def test_unknown_tail_never_renormalized(self):
        fixture = project([[F(1, 2)]])
        self.assertFalse(fixture["closed_tail"])
        self.assertEqual(fixture["unknown"], F(1, 2))
        self.assertEqual(fixture["1x2"]["draw"], (F(1, 2), 1))
        self.assertEqual(fixture["totals"][0], (F(1, 2),) * 2)
        self.assertEqual(fixture["over"][0], (F(1, 2),) * 2)
        self.assertEqual(fixture["over"][62], (0, F(1, 2)))
        self.assertEqual(fixture["under"][0], (F(1, 2),) * 2)

    def test_bounded_oracles_and_containment(self):
        rng = random.Random(28)
        for _ in range(24):
            table = [[rng.randrange(1, 20) for _ in range(4)] for _ in range(5)]
            denom = sum(map(sum, table))
            # Construct a finite 5x4 exact partition, retain only 2x3.
            p = [[F(x, denom) for x in row] for row in table]
            grid = [row[:3] for row in p[:2]]
            exterior = {(i, j): p[i][j] for i in range(5) for j in range(4)
                        if i >= 2 or j >= 3}
            exact, partial = project(grid, exterior), project(grid)
            for tag in ("1x2", "btts", "totals", "over", "under"):
                for key, (a, b) in exact[tag].items():
                    lo, hi = partial[tag][key]
                    self.assertTrue(lo <= a == b <= hi)
            cumulative = 0
            for k, part in enumerate(exact["totals"].values()):
                cumulative += part[0]
                self.assertEqual(exact["under"][k], (cumulative,) * 2)
                self.assertEqual(exact["over"][k], (1 - cumulative,) * 2)
            self.assertEqual(cumulative, 1)
            for axis in (0, 1):
                self.assertEqual(sum(pair[axis] for pair in exact["1x2"].values()), 1)
                self.assertEqual(sum(pair[axis] for pair in exact["btts"].values()), 1)
                for k in range(62):
                    self.assertGreaterEqual(partial["over"][k][axis],
                                            partial["over"][k + 1][axis])

    def test_reject_invalid(self):
        for grid, exterior in (
            ([[1], []], None), ([[0.5]], None), ([[True]], None),
            ([[F(-1, 2)]], None), ([[1, 1]], None),
            ([[F(1, 2)]], {}), ([[1]], {(0, 0): 0}),
            ([[0]], {(32, 0): 1}), ([[0]], {(1, 0): F(1, 2)}),
        ):
            with self.subTest(grid=grid, exterior=exterior), self.assertRaises(ValueError):
                project(grid, exterior)


if __name__ == "__main__":
    unittest.main()
