"""Synthetic fixtures with manually specified mass; no runtime-expected bug."""
from fractions import Fraction as F
import unittest

from raw_score_projection import raw_score_projection


GRID = [[F(1, 4), F(1, 8)], [F(1, 8), 0]]


class RawFixture:
    renormalized = False
    tail_mass = .5

    def correct_score(self, home=None, away=None):
        scores = {"0-0": .25, "0-1": .125, "1-0": .125, "1-1": 0.}
        if home is None:
            return dict(scores, other=.5)
        key = f"{home}-{away}"
        return {"in_grid": key in scores, "probability": scores.get(key, 0.)}

    def goal_count_distribution(self):
        return {0: .25, 1: .25, 2: 0.}


class LegacyFixture(RawFixture):
    def correct_score(self, home=None, away=None):
        if home is None:
            return {"0-0": .5, "0-1": .25, "1-0": .25, "1-1": 0., "other": .5}
        return super().correct_score(home, away)


class RawScoreProjectionTest(unittest.TestCase):
    def test_exact_and_unknown_point(self):
        self.assertEqual(raw_score_projection(RawFixture(), GRID, 1, 0)["point_bounds"],
                         (F(1, 8), F(1, 8)))
        receipt = raw_score_projection(RawFixture(), GRID, 2, 0)
        self.assertEqual(receipt["point_basis"], "UNKNOWN_WITHIN_TAIL")
        self.assertEqual(receipt["point_bounds"], (0, F(1, 2)))
        self.assertEqual(receipt["retained_totals"], {0: F(1, 4), 1: F(1, 4), 2: 0})
        self.assertEqual(receipt["total_bounds"][2], (0, F(1, 2)))

    def test_known_exterior_points_close(self):
        tail = {(2, 0): F(3, 8), (0, 3): F(1, 8)}
        self.assertEqual(raw_score_projection(RawFixture(), GRID, 2, 0, tail=tail)["point_bounds"],
                         (F(3, 8), F(3, 8)))
        self.assertEqual(raw_score_projection(RawFixture(), GRID, 3, 0, tail=tail)["point_bounds"],
                         (0, 0))
        with self.assertRaisesRegex(ValueError, "does not close"):
            raw_score_projection(RawFixture(), GRID, 2, 0, tail={(2, 0): F(3, 8)})

    def test_fail_closed_legacy_and_false_scope(self):
        with self.assertRaisesRegex(ValueError, "unconditional raw score closure"):
            raw_score_projection(LegacyFixture(), GRID, 2, 0)

        class WrongScope(RawFixture):
            def correct_score(self, home=None, away=None):
                out = super().correct_score(home, away)
                if home is not None:
                    out["in_grid"] = True
                return out
        with self.assertRaisesRegex(ValueError, "scope disagrees"):
            raw_score_projection(WrongScope(), GRID, 2, 0)

    def test_bad_retained_totals_and_points(self):
        class WrongTotals(RawFixture):
            def goal_count_distribution(self):
                return {0: .5, 1: .5, 2: 0.}
        with self.assertRaisesRegex(ValueError, "retained-only"):
            raw_score_projection(WrongTotals(), GRID, 0, 0)
        with self.assertRaisesRegex(ValueError, "nonnegative integers"):
            raw_score_projection(RawFixture(), GRID, True, 0)


    def test_strict_raw_mode_even_when_conditional_reports_look_closed(self):
        class ClosedRaw:
            renormalized = False
            tail_mass = 0.0

            def correct_score(self, home=None, away=None):
                if home is None:
                    return {"0-0": 1.0, "other": 0.0}
                return {"in_grid": home == away == 0,
                        "probability": float(home == away == 0)}

            def goal_count_distribution(self):
                return {0: 1.0}

        class ClosedLookingConditional(ClosedRaw):
            renormalized = True
            tail_mass = .25

        class UndeclaredBasis(ClosedRaw):
            renormalized = None

        for engine in (ClosedLookingConditional(), UndeclaredBasis()):
            with self.subTest(engine=type(engine).__name__), self.assertRaisesRegex(ValueError, "raw mode"):
                raw_score_projection(engine, [[1]], 1, 0)
        receipt = raw_score_projection(ClosedRaw(), [[1]], 1, 0)
        self.assertEqual(receipt["point_basis"], "EXACT_CLOSED_EXTERIOR")

    def test_declared_raw_tail_must_agree_with_score_reports(self):
        class WrongTail(RawFixture):
            tail_mass = .25

        class UnknownTail(RawFixture):
            tail_mass = None

        for engine in (WrongTail(), UnknownTail()):
            with self.subTest(engine=type(engine).__name__), self.assertRaisesRegex(ValueError, "tail metadata"):
                raw_score_projection(engine, GRID, 1, 0)

    def test_subulp_positive_tail_is_not_replaced_by_a_closed_exterior(self):
        tiny = F(1, 2**60)

        class TinyTail:
            renormalized = False
            tail_mass = float(tiny)

            def correct_score(self, home=None, away=None):
                if home is None:
                    return {"0-0": 1.0, "other": self.tail_mass}
                return {"in_grid": home == away == 0,
                        "probability": float(home == away == 0)}

            def goal_count_distribution(self):
                return {0: 1.0}

        engine = TinyTail()
        receipt = raw_score_projection(engine, [[1 - tiny]], 1, 0)
        self.assertEqual(receipt["point_bounds"], (0, tiny))
        with self.assertRaisesRegex(ValueError, "tail metadata"):
            raw_score_projection(engine, [[1]], 1, 0)
