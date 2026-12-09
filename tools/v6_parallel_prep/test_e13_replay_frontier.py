"""Adversarial clock and publication tests for the synthetic E13 frontier."""
from dataclasses import replace
from itertools import permutations
import unittest

from e13_replay_frontier import Fixture, Release, replay


DAY = "2026-01-01T"


class ReplayFrontierTests(unittest.TestCase):
    def setUp(self):
        self.fixtures = [
            Fixture("old", "A", DAY+"08:00:00Z", DAY+"07:59:00Z"),
            Fixture("peer-a", "A", DAY+"10:00:00Z", DAY+"09:45:00Z"),
            Fixture("peer-b", "A", DAY+"11:00:00+01:00", DAY+"10:45:00+01:00"),
            Fixture("late", "A", DAY+"13:00:00Z", DAY+"12:59:00Z"),
        ]
        self.releases = [
            Release("old", DAY+"09:45:00Z", 1),
            Release("peer-a", DAY+"11:59:00Z", 0),
            Release("peer-b", DAY+"12:59:00Z", 1),
        ]

    def test_strict_release_and_simultaneous_peers(self):
        report = replay(self.fixtures, self.releases)
        self.assertFalse(report["pit_certified"])
        self.assertFalse(report["promotion"])
        self.assertEqual([x["history_count"] for x in report["receipts"]], [0, 0, 0, 2])
        self.assertEqual([x["status"] for x in report["receipts"]],
                         ["INSUFFICIENT_HISTORY"]*3+["HISTORY_READY"])
        self.assertEqual(report["receipts"][1]["history_sha256"],
                         report["receipts"][2]["history_sha256"])

    def test_order_and_equivalent_clock_offsets(self):
        expected = replay(self.fixtures, self.releases)
        for f in permutations(self.fixtures):
            for r in permutations(self.releases):
                self.assertEqual(replay(f, r), expected)
        fixtures = list(self.fixtures)
        fixtures[2] = replace(fixtures[2], cutoff=DAY+"09:45:00Z", kickoff=DAY+"10:00:00Z")
        self.assertEqual(replay(fixtures, self.releases), expected)

    def test_hidden_label_mutation_changes_only_later_receipts(self):
        before = replay(self.fixtures, self.releases)["receipts"]
        mutated = [replace(self.releases[0], label=0), *self.releases[1:]]
        after = replay(self.fixtures, mutated)["receipts"]
        self.assertEqual(before[:3], after[:3])
        self.assertNotEqual(before[3]["history_sha256"], after[3]["history_sha256"])
        mutated = [*self.releases[:2], replace(self.releases[2], label=0)]
        self.assertEqual(replay(self.fixtures, mutated)["receipts"], before)

    def test_same_kickoff_with_staggered_cutoffs(self):
        fixtures = list(self.fixtures)
        fixtures[2] = replace(fixtures[2], cutoff=DAY+"09:46:00Z")
        receipts = replay(fixtures, self.releases)["receipts"]
        self.assertEqual((receipts[1]["history_count"], receipts[2]["history_count"]), (0, 1))
        self.assertEqual(replay(fixtures, self.releases[::2])["receipts"][2], receipts[2])

    def test_missing_and_cross_league_outcomes_do_not_count(self):
        fixtures = [replace(self.fixtures[0], league="B"), *self.fixtures[1:]]
        report = replay(fixtures, self.releases[:1])
        self.assertEqual([x["history_count"] for x in report["receipts"]], [0]*4)

    def test_fail_closed_on_invalid_or_uncertain_inputs(self):
        for fixtures, releases in (
            ([*self.fixtures, self.fixtures[0]], self.releases),
            (self.fixtures, [*self.releases, self.releases[0]]),
            (self.fixtures, [Release("unknown", DAY+"09:45:00Z", 0)]),
            (self.fixtures, [replace(self.releases[0], available=DAY+"08:00:00Z")]),
            (self.fixtures, [replace(self.releases[0], available=DAY+"09:45:00")]),
            (self.fixtures, [replace(self.releases[0], available=DAY+"09:45:00.0000001Z")]),
            (self.fixtures, [replace(self.releases[0], label=True)]),
            ([replace(self.fixtures[0], cutoff=DAY+"08:00:00Z"), *self.fixtures[1:]], []),
        ):
            with self.subTest(fixtures=fixtures, releases=releases), self.assertRaises(ValueError):
                replay(fixtures, releases)


if __name__ == "__main__":
    unittest.main()
