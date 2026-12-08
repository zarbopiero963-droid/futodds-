from fractions import Fraction as F
import random
import unittest

from first_goal_contract import first_goal, classify_record


class FirstGoalTest(unittest.TestCase):
    def setUp(self):
        self.p = first_goal([[(2702, F(1, 4), F(1, 4))], [(2808, F(1, 4), F(1, 2))]])

    def test_exact_oracle_with_stoppage(self):
        self.assertEqual(self.p["bins"], ((1, 0, 2702, F(1, 4), F(1, 4)),
                                          (2, 0, 2808, F(1, 8), F(1, 4))))
        self.assertEqual(self.p["no_goal_by_horizon"], F(1, 8))
        self.assertEqual(self.p["corner"], "NOT_TESTED")
        self.assertEqual(self.p["cards"], "NOT_TESTED")

    def test_censoring_not_negative_label(self):
        labels = {(1, 0): "NOT_TESTED_NO_EXPOSURE", (1, 2702): "RIGHT_CENSORED",
                  (2, 0): "RIGHT_CENSORED", (2, 2808): "NO_GOAL_BY_HORIZON"}
        for boundary, label in labels.items():
            self.assertEqual(classify_record(self.p, followup_until=boundary,
                                             complete_goal_feed=True), label)

    def test_missing_data(self):
        self.assertEqual(classify_record(self.p), "NOT_TESTED_MISSING_FOLLOWUP")
        self.assertEqual(classify_record(self.p, followup_until=(2, 2808)),
                         "NOT_TESTED_INCOMPLETE_GOAL_FEED")
        self.assertEqual(classify_record(self.p, event_label="HOME"),
                         "NOT_TESTED_MISSING_EVENT_TIME")
        self.assertEqual(classify_record(self.p, event_clock=(1, 4)),
                         "NOT_TESTED_MISSING_EVENT_LABEL")

    def test_boundaries(self):
        self.assertEqual(classify_record(self.p, event_label="AWAY", event_clock=(2, 0),
                                         followup_until=(2, 1), complete_goal_feed=True),
                         "OBSERVED_FIRST_GOAL")
        for clock in ((1, 2702), (2, 1), (2, 2), (0, 0), (1, -1), (1, True)):
            with self.subTest(clock=clock), self.assertRaises(ValueError):
                classify_record(self.p, event_label="HOME", event_clock=clock,
                                followup_until=(2, 1), complete_goal_feed=True)

    def test_exact_enumeration(self):
        rng = random.Random(11)
        for _ in range(32):
            # Enumerate 4^3 equally likely paths through a three-bin experiment.
            from itertools import product
            bins = []
            for n in range(3):
                home = rng.randrange(5)
                away = rng.randrange(5 - home)
                bins.append((n + 1, F(home, 4), F(away, 4)))
            expected = [[0, 0] for _ in bins]
            unresolved = 0
            for path in product(range(4), repeat=3):
                for i, draw in enumerate(path):
                    _, h, a = bins[i]
                    if draw < h * 4:
                        expected[i][0] += 1
                        break
                    if draw < (h + a) * 4:
                        expected[i][1] += 1
                        break
                else:
                    unresolved += 1
            q = first_goal([bins[:2], [(1, *bins[2][1:])]])
            self.assertEqual([x[-2:] for x in q["bins"]],
                             [tuple(F(n, 64) for n in row) for row in expected])
            self.assertEqual(q["no_goal_by_horizon"], F(unresolved, 64))

    def test_reject_invalid_hazards(self):
        for rows in ([], [[]], [[(1, 1, F(1, 4))]], [[(1, 0.1, 0)]],
                     [[(1, F(-1, 2), 0)]], [[(2, 0, 0), (1, 0, 0)]],
                     [[(True, 0, 0)]], [[(5401, 0, 0)]], [[(1, 0, 0)]] * 3):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                first_goal(rows)


if __name__ == "__main__":
    unittest.main()
