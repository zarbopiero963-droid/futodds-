"""Chronology fixtures contain no provider or match data."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from e20_archive_chronology import chronology


LIVE = "LIVE_NORMALIZED_FIXTURES"
PRE = "PREMATCH_CSV_DERIVED_PL10"
CLI = Path(__file__).with_name("e20_archive_chronology.py")


class ChronologyTests(unittest.TestCase):
    def fixture(self, path, *, source, clocks, unit="us", tz=None):
        key, labels = (("first_captured_at", ("home_name", "away_name", "league_name"))
                       if source == LIVE else ("kickoff", ("home", "away", "competition")))
        n = len(clocks)
        values = {key: pa.array(clocks, type=pa.timestamp(unit, tz=tz))}
        values.update({col: [f"SYN-{col}-{i}" for i in range(n)] for col in labels})
        pq.write_table(pa.table(values), path)
        return sha256(path.read_bytes()).hexdigest()

    def test_prematch_is_derived_and_ties_follow_pinned_row_order(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"pl10.parquet"
            h = self.fixture(path, source=PRE, clocks=[12, 9, None, 9, 12], unit="ns", tz="UTC")
            x = chronology(path, source=PRE, expected_sha256=h, include_labels=True)
            self.assertEqual((x["rows_scanned"], x["rows_timestamped"], x["rows_orderable"]), (5,4,4))
            self.assertEqual((x["first_ties"],x["last_ties"]), (2,2))
            self.assertEqual((x["first"]["row_ordinal"], x["last"]["row_ordinal"]), (1,0))
            self.assertEqual(x["first"]["timestamp"], "1970-01-01T00:00:00.000000009Z")
            self.assertEqual(x["archived_clock"], "DERIVED_SCHEDULED_KICKOFF_NOT_PUBLICATION")
            self.assertFalse(x["predictive_availability_attested"])
            self.assertFalse(x["timezone_authenticated"])

    def test_no_assumed_utc_for_naive_either_source(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            for source, expected in ((PRE, "UNATTESTED_NAIVE_KICKOFF"),
                                     (LIVE, "ARCHIVED_CHRONOLOGY_AVAILABLE")):
                path = root/(source+".parquet")
                h = self.fixture(path, source=source, clocks=[12,9])
                x = chronology(path, source=source, expected_sha256=h, include_labels=True)
                self.assertEqual(x["status"], expected)
                if source == PRE:
                    self.assertIsNone(x["first"])
                    self.assertEqual(x["rows_orderable"], 0)
                else:
                    self.assertEqual(x["first"]["timestamp"], "1970-01-01T00:00:00.000009")
                    self.assertEqual(x["archived_clock"], "FIRST_CAPTURE_IN_THIS_ARCHIVE_NOT_KICKOFF")
                self.assertFalse(x["canonical_fixture_join"])

    def test_cli_default_redacts_and_requires_pin(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"live.parquet"
            h = self.fixture(path, source=LIVE, clocks=[12,9])
            cmd = [sys.executable, "-B", str(CLI), "--source", LIVE, "--file", str(path),
                   "--expected-sha256"]
            redacted = subprocess.run(cmd+[h], capture_output=True, text=True, timeout=10)
            self.assertEqual(redacted.returncode, 0, redacted.stderr)
            data = json.loads(redacted.stdout)
            self.assertNotIn("SYN", redacted.stdout)
            self.assertNotIn("first", data)
            self.assertNotIn("last", data)
            self.assertFalse(data["private_labels_included"])
            forbidden = subprocess.run(cmd+["0"*64], capture_output=True, text=True, timeout=10)
            self.assertEqual(forbidden.returncode, 2)
            self.assertEqual(forbidden.stdout, "")


if __name__ == "__main__":
    unittest.main()
