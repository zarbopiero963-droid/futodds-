"""Independent bounded timing/competition checks; no provider data."""
from itertools import product
import unittest

from corner_card_receipts import CoverageReceipt, EventReceipt, ReceiptScope, corner_card_asof


SCOPE = ReceiptScope("fixture-feed", "test-match")


def Cover(*args, scope=SCOPE):
    return CoverageReceipt(*args, scope)


def Event(*args, scope=SCOPE):
    return EventReceipt(*args, scope)


class ReceiptContract(unittest.TestCase):
    def check(self, events=(), covers=(Cover("CORNER", (2, 60), 10),),
              *, observation=(2, 60), cutoff=10, kind="CORNER"):
        return corner_card_asof((2850, 60), kind, events, covers,
                                scope=SCOPE, observation=observation, as_of=cutoff)

    def test_bounded_first_side_matches_exhaustive_joint_clocks(self):
        for intervals in product(((0, 1), (0, 2), (1, 3), (2, 3)), repeat=3):
            sides = ("HOME", "AWAY", "AWAY")
            events = [Event(str(i), "CORNER", side, 1, lo, hi, 3)
                      for i, (side, (lo, hi)) in enumerate(zip(sides, intervals))]
            possible = {side for realization in product(*(range(lo, hi) for lo, hi in intervals))
                        for time, side in zip(realization, sides) if time == min(realization)}
            result = self.check(events)
            self.assertEqual(set(result["possible_first_sides"]), possible)
            self.assertEqual(result["counts"], {"HOME": 1, "AWAY": 2})
            self.assertEqual(result["first_side"], next(iter(possible)) if len(possible) == 1 else None)

    def test_period_boundary_stoppage_and_event_at_observation(self):
        events = (Event("late-h1", "CORNER", "AWAY", 1, 2849, 2850, 2),
                  Event("start-h2", "CORNER", "HOME", 2, 0, 1, 3))
        signal = self.check(events, observation=(2, 0))
        self.assertEqual(signal, self.check(events, observation=(1, 2850)))
        self.assertEqual(signal["counts"], {"HOME": 0, "AWAY": 1})
        self.assertEqual(self.check(events, observation=(2, 1))["first_side"], "AWAY")
        for lo, hi in ((2850, 2851), (2849, 2851)):
            with self.assertRaises(ValueError):
                self.check([Event("outside", "CORNER", "HOME", 1, lo, hi, 1)])

    def test_straddling_occurrence_interval_is_not_a_certified_count(self):
        event = Event("coarse", "CARD", "AWAY", 1, 120, 180, 10)
        cover = [Cover("CARD", (1, 180), 10)]
        self.assertEqual(self.check([event], cover, kind="CARD", observation=(1, 150))["status"],
                         "NOT_TESTED_INTERVAL_CROSSES_CUTOFF")
        self.assertEqual(self.check([event], cover, kind="CARD", observation=(1, 120))["counts"],
                         {"HOME": 0, "AWAY": 0})
        self.assertEqual(self.check([event], cover, kind="CARD", observation=(1, 180))["counts"],
                         {"HOME": 0, "AWAY": 1})

    def test_future_receipt_perturbation_and_same_family_coverage(self):
        event = Event("new", "CORNER", "AWAY", 1, 1, 2, 11)
        future = Event("new", "CORNER", "HOME", 1, 2, 3, 11)
        covers = [Cover("CARD", (2, 60), 9), Cover("CORNER", (2, 60), 11)]
        self.assertEqual(self.check([event], covers), self.check([future], covers))
        self.assertEqual(self.check([event], covers)["status"], "NOT_TESTED_INCOMPLETE_ASOF_COVERAGE")
        self.assertEqual(self.check([event], covers, cutoff=11)["first_side"], "AWAY")
        self.assertEqual(self.check([future], covers, cutoff=11)["first_side"], "HOME")
        self.assertEqual(self.check([future], covers, kind="CARD")["counts"], {"HOME": 0, "AWAY": 0})

    def test_idempotent_replays_and_conflicting_revisions(self):
        count = Event("fixed", "CORNER", "HOME", 1, 1, 2, 10)
        repeat = Event("fixed", "CORNER", "HOME", 1, 1, 2, 9)
        revision = Event("fixed", "CORNER", "AWAY", 1, 1, 2, 20)
        self.assertEqual(self.check([count, repeat, revision])["counts"], {"HOME": 1, "AWAY": 0})
        self.assertEqual(self.check([count, repeat, revision], cutoff=20)["status"],
                         "NOT_TESTED_CONFLICTING_EVENT_KEYS")

    def test_mixed_match_or_feed_cannot_supply_coverage_counts_or_revisions(self):
        for kind in ("CORNER", "CARD"):
            for foreign in (ReceiptScope(SCOPE.source_key, "other-match"),
                            ReceiptScope("other-feed", SCOPE.match_key)):
                with self.subTest(kind=kind, foreign=foreign):
                    valid_event = Event("same-key", kind, "AWAY", 1, 2, 3, 5)
                    foreign_event = Event("same-key", kind, "HOME", 1, 0, 1, 4,
                                          scope=foreign)
                    foreign_cover = Cover(kind, (2, 60), 10, scope=foreign)
                    cover = Cover(kind, (2, 60), 10)
                    self.assertEqual(self.check([valid_event], [foreign_cover], kind=kind)["status"],
                                     "NOT_TESTED_INCOMPLETE_ASOF_COVERAGE")
                    self.assertEqual(self.check([foreign_event], [cover], kind=kind)["counts"],
                                     {"HOME": 0, "AWAY": 0})
                    self.assertEqual(self.check([foreign_event, valid_event], [cover], kind=kind),
                                     self.check([valid_event], [cover], kind=kind))

    def test_visible_receipt_scope_is_required_but_future_payload_is_not_read(self):
        for bad in (None, ReceiptScope("", "match"), ReceiptScope("feed", " ")):
            with self.subTest(bad=bad):
                self.assertEqual(self.check([Event("key", "CORNER", "HOME", 1, 1, 2, 11,
                                                   scope=bad)])["counts"],
                                 {"HOME": 0, "AWAY": 0})
                with self.assertRaisesRegex(ValueError, "feed and match"):
                    self.check([Event("key", "CORNER", "HOME", 1, 1, 2, 10, scope=bad)])
                with self.assertRaisesRegex(ValueError, "feed and match"):
                    self.check(covers=[Cover("CORNER", (2, 60), 10, scope=bad)])

    def test_no_exposure_is_distinct_from_observed_absence(self):
        self.assertEqual(self.check(observation=(1, 0))["status"], "NOT_TESTED_NO_EXPOSURE")
        self.assertEqual(self.check()["status"], "NO_EVENTS_IN_COVERED_PREFIX")
        self.assertEqual(self.check(covers=())["status"], "NOT_TESTED_INCOMPLETE_ASOF_COVERAGE")


if __name__ == "__main__":
    unittest.main()
