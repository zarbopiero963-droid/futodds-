import contextlib
import io
import json
import sys
import unittest
from unittest.mock import patch

from schedule_receipt import ZERO, audit, demo_fixture, digest, main


class JournalTest(unittest.TestCase):
    def setUp(self):
        self.schedule, self.records = demo_fixture()
        self.pin = digest(self.schedule)
        self.tip = digest(self.records[-1])

    def check(self, records=None, tip=None):
        return audit(self.schedule, self.records if records is None else records,
                     expected_schedule_sha=self.pin, expected_tip_sha=tip or self.tip)

    def resign(self):
        for i, event in enumerate(self.records):
            event["previous"] = ZERO if not i else digest(self.records[i - 1])
        return digest(self.records[-1])

    def test_retry_replay_and_missed(self):
        report = self.check()
        self.assertEqual(report["jobs"], {"fixture-1": "COMMITTED_PREMATCH",
                                          "fixture-2": "MISSED_BACKFILL_ONLY"})
        self.assertFalse(report["operational_h24"])

    def test_pinned_prefix_is_not_continuity_pass(self):
        prefix = self.records[:2]
        report = self.check(prefix, digest(prefix[-1]))
        self.assertEqual(report["jobs"], {"fixture-1": "IN_PROGRESS", "fixture-2": "PENDING"})
        with self.assertRaisesRegex(ValueError, "tip mismatch"):
            self.check(prefix)

    def test_changed_schedule_and_broken_link(self):
        self.records[1]["previous"] = ZERO
        with self.assertRaisesRegex(ValueError, "journal link"):
            self.check()
        self.schedule["fixture-1"][0] = "2026-01-01T07:00:00Z"
        with self.assertRaisesRegex(ValueError, "schedule digest"):
            self.check()

    def test_duplicate_write_and_altered_replay(self):
        self.records[-1]["kind"] = "commit"
        with self.assertRaisesRegex(ValueError, "invalid transition"):
            self.check(tip=self.resign())
        self.records[-1]["kind"] = "replay"
        self.records[-1]["payload"] = digest("different")
        with self.assertRaisesRegex(ValueError, "altered replay"):
            self.check(tip=self.resign())

    def test_kickoff_boundary_even_with_valid_hashes(self):
        self.records = self.records[:3]
        self.records[-1]["at"] = "2026-01-01T12:00:00Z"
        with self.assertRaisesRegex(ValueError, "missed cutoff"):
            self.check(tip=self.resign())

    def test_cli(self):
        out = io.StringIO()
        with patch.object(sys, "argv", ["schedule_receipt", "--demo"]), contextlib.redirect_stdout(out):
            main()
        self.assertEqual(json.loads(out.getvalue()), self.check())


if __name__ == "__main__":
    unittest.main()
