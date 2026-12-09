import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

SCRIPT = Path(__file__).with_name("e20_pl10_intake.py")


class Intake(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        key = self.directory / "fixture.key"
        key.touch(mode=0o600)
        key.write_bytes(os.urandom(32))
        self.parquet = self.directory / "intake.parquet"
        clocks = [1733011200123456789, 1730419200000000000, 1730419200000000000, None]
        pq.write_table(pa.table({
            "kickoff": pa.array(clocks, type=pa.timestamp("ns", tz="UTC")),
            "match_entity_id": ["private-fixture-a", "private-fixture-a", None, "private-fixture-c"],
            "source_zip": ["private-zip"] * 4,
            "source_member": ["private-member"] * 4,
            "source_row_num": [1, 2, 2, 4],
            "actual_results": ["never-read"] * 4,
        }), self.parquet)

    def cli(self, *args, lookup=False, digest=None, fail=False):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--directory", str(self.directory),
                                 "--expected-sha256", digest or hashlib.sha256(self.parquet.read_bytes()).hexdigest(),
                                 *([] if lookup else ["--parquet", str(self.parquet)]), *args],
                                text=True, capture_output=True)
        self.assertNotIn("private-fixture", result.stdout + result.stderr)
        self.assertNotIn("never-read", result.stdout + result.stderr)
        if fail:
            self.assertEqual(result.returncode, 2)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_partial_restart_exact_clock_ties_and_lookup(self):
        first = self.cli("--max-new-blocks", "1")
        self.assertEqual((first["inserted_rows"], first["warmup"], first["identity_ambiguous"]), (2, 2, 2))
        self.assertIsNone(self.cli("--lookup-ordinal", "0", lookup=True))
        self.assertEqual(self.cli("--lookup-ordinal", "1", lookup=True)["flags"], 42)
        done = self.cli()
        self.assertEqual((done["completed_rows"], done["inserted_rows"], done["total_blocks"]), (4, 2, 3))
        self.assertEqual(self.cli("--lookup-ordinal", "0", lookup=True)["scheduled_utc"],
                         "2024-12-01T00:00:00.123456789Z")
        self.assertEqual(self.cli("--lookup-ordinal", "3", lookup=True)["flags"], 16)
        db_path = self.directory / "intake.sqlite"
        before = db_path.read_bytes()
        again = self.cli()
        self.assertEqual((again["inserted_rows"], again["reused_blocks"]), (0, 3))
        self.cli(digest="0" * 64, fail=True)
        self.assertEqual(db_path.read_bytes(), before)
        with sqlite3.connect(db_path) as db:
            for stmt in ("DELETE FROM blocks", "UPDATE cards SET clock=NULL"):
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute(stmt)


if __name__ == "__main__":
    unittest.main()
