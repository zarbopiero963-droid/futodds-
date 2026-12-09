import hashlib
from pathlib import Path
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

from e20_archive_xg import evaluate_member, pin_member


class ArchiveXgTest(unittest.TestCase):
    def make(self, rows):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        member = Path(folder.name) / "normalized.parquet"
        pq.write_table(pa.Table.from_pylist([
            dict(source_row_index=i, event_id=e, stat_key=s, value_raw=v)
            for i, e, s, v in rows
        ]), member)
        return member, hashlib.sha256(member.read_bytes()).hexdigest()

    def test_latest_valid_pair_decimal_and_no_xga_substitution(self):
        path, pin = self.make([
            (0, "a", "xg", '["2.1","0.25"]'),
            (1, "a", "xg", '[0, 0]'),
            (2, "a", "xg", '[null,"0"]'),
            (0, "b", "xg", '[2, 1]'),
            (1, "b", "xga", '[4, 9]'),
        ])
        result = evaluate_member(path, pin)
        self.assertEqual((result["xg_rows"], result["invalid_pairs"], result["matches"]), (4, 1, 2))
        self.assertEqual((result["comparisons"], result["failed"]), (288, 0))
        self.assertEqual(result["state"], "VERIFIED_REAL_ARITHMETIC")
        self.assertFalse(result["xga_substitution_performed"])
        self.assertEqual(result["certified"], 0)

    def test_conflicting_last_index_is_not_admitted(self):
        path, pin = self.make([
            (1, "a", "xg", '[1, 2]'), (1, "a", "xg", '[2, 1]'),
            (0, "b", "xg", '[true, 0]'), (1, "b", "xg", '[1e400, 0]'),
            (2, "b", "xg", '[101, 0]'), (3, "b", "xga", '[1, 0]'),
        ])
        result = evaluate_member(path, pin)
        self.assertEqual((result["comparisons"], result["invalid_pairs"], result["latest_conflicts"]), (0, 3, 1))
        self.assertEqual(result["state"], "INPUT_MISSING")

    def test_expected_pin_rejects_tampered_file_and_symlink(self):
        path, pin = self.make([(0, "a", "xg", '[1, 2]')])
        self.assertEqual(pin_member(path, pin), pin)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            pin_member(path, "0" * 64)
        other = path.with_suffix(".link")
        other.symlink_to(path)
        with self.assertRaises(OSError):
            pin_member(other, pin)


if __name__ == "__main__":
    unittest.main()
