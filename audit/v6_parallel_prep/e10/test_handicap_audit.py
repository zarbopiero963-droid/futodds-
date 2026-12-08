from fractions import Fraction as F
import random
import unittest

from handicap_audit import audit_score_grid


class HandicapTest(unittest.TestCase):
    def test_draw_whole_half_quarter(self):
        for line, outcome in [(0,"push"),(2,"win"),(-2,"loss"),
                              (1,"half_win"),(-1,"half_loss")]:
            result = audit_score_grid([[1]],line)
            self.assertEqual(result["true_outcomes"][outcome],(1,1))
            self.assertEqual(result["observed_semantic_gap"],line in (1,-1))
        plus = audit_score_grid([[1]],1)
        self.assertEqual(plus["conditional_leg_mass"],{"win": F(1,2), "push":F(1,2), "loss":0})

    def test_away_flip(self):
        grid = [[F(1,4),F(1,4)],[F(1,2),0]]
        for k in range(-9,10):
            home = audit_score_grid(grid,k,side="home")
            away = audit_score_grid(grid,-k,side="away")
            for x,y in (("win","loss"),("half_win","half_loss"),("push","push")):
                self.assertEqual(home["true_outcomes"][x],away["true_outcomes"][y])

    def test_mass_bounds(self):
        result = audit_score_grid([[F(1,4)]], 1)
        self.assertEqual(result["unknown"],F(3,4))
        self.assertEqual(result["true_outcomes"]["half_win"],(F(1,4),1))
        self.assertEqual(result["true_outcomes"]["half_loss"],(0,0))
        self.assertEqual(result["true_outcomes"]["push"],(0,0))
        self.assertEqual(result["conditional_leg_mass"]["push"],F(1,2))

    def test_independent_quarter_split_oracle(self):
        rng = random.Random(4747)
        for k in range(-9,10):
            rows = [[rng.randrange(1,15) for _ in range(3)] for _ in range(3)]
            n = sum(map(sum,rows))
            grid = [[F(raw,n) for raw in row] for row in rows]
            expected = {}
            names = {-2:"loss",-1:"half_loss",0:"push",1:"half_win",2:"win"}
            for h,row in enumerate(grid):
                for a,p in enumerate(row):
                    a_line = F(k,4)
                    after = [F(h-a)+a_line] * 2
                    if k % 2:
                        after = [after[0]-F(1,4),after[1]+F(1,4)]
                    name = names[sum((v>0)-(v<0) for v in after)]
                    expected[name] = expected.get(name,0) + p
            r = audit_score_grid(grid,k)
            for key, actual in r["true_outcomes"].items():
                self.assertEqual(actual,(expected.get(key,0),)*2)

    def test_conditional_cross_markets(self):
        r = audit_score_grid([[F(1,8),0,0],[0,F(1,8),0],[0,F(2,8),0]],0)
        self.assertEqual(r["conditional_markets"], {"home": F(1,2), "draw": F(1,2),
                                                   "away": 0, "btts_yes": F(3,4), "over_25": F(1,2)})
        self.assertEqual(r["retained"],F(1,2))

    def test_reject_bad_inputs(self):
        for grid,k in (([[1.0]],0),([[True]],0),([[0]],0),([[1]],F(1,2)),
                       ([[1]],100),([[1,0],[0,1]],0),([[1],[0,1]],0)):
            with self.subTest(grid=grid,k=k), self.assertRaises(ValueError):
                audit_score_grid(grid,k)


if __name__ == "__main__":
    unittest.main()
