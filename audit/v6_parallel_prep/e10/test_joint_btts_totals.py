"""Independent exact-oracle fixtures, no real data or qualification claims."""
from fractions import Fraction as F
import unittest

from joint_btts_totals import ATOMS, joint_admissible, joint_btts_totals


class JointBttsTotalsTest(unittest.TestCase):
    def test_exact_atoms_and_marginals(self):
        grid = [[F(1, 8), F(2, 8)], [F(1, 8), F(1, 8)]]
        tail = {(2, 0): F(1, 8), (2, 1): F(2, 8)}
        r = joint_btts_totals(grid, 2, tail=tail)
        p = dict(zip(ATOMS, (F(2, 8), F(1, 8), 0, F(5, 8))))
        self.assertEqual(r["atom_bounds"], {k: (v, v) for k, v in p.items()})
        self.assertTrue(joint_admissible(r, p))
        self.assertEqual(p["yes", "over"] + p["no", "over"], F(2, 8))

    def test_independent_rectangular_exterior_oracle(self):
        for n,m in ((1,1),(2,5),(5,2)):
            grid = [[0] * m for _ in range(n)]
            grid[0][0] = F(1, 4)
            for k in range(7):
                # Enumeration past every threshold represented here witnesses
                # all feasible atom categories, independent of production bounds.
                feasible = {
                    ("yes" if h > 0 and a > 0 else "no", "over" if h+a > k else "under")
                    for h in range(10) for a in range(10) if h >= n or a >= m
                }
                r = joint_btts_totals(grid, k)
                for key in ATOMS:
                    base = F(1,4) if key == ("no", "under") else 0
                    self.assertEqual(r["atom_bounds"][key],
                                     (base, base + (F(3,4) if key in feasible else 0)))

    def test_proposed_masses_cannot_spend_tail_twice(self):
        r = joint_btts_totals([[F(1,2)]], 0)
        self.assertTrue(joint_admissible(r, dict(zip(ATOMS, (F(1,2), 0, 0, F(1,2))))))
        self.assertFalse(joint_admissible(r, dict(zip(ATOMS, (F(1,2), 0, F(1,2), F(1,2))))))
        self.assertFalse(joint_admissible(r, dict(zip(ATOMS, (F(1,2), 0, 0, .5)))))
        with self.assertRaises(ValueError):
            joint_btts_totals([[1]], True)
