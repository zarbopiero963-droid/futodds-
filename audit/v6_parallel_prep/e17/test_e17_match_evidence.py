from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from e17_match_cards import seal, read_card
from e17_match_evidence import SCHEMA
from test_e17_match_cards import forecast


CLI = Path(__file__).with_name("e17_match_evidence.py")


class MatchEvidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "cards.sqlite"
        card = seal(self.db, forecast())
        self.key, self.pin = card["card_key"], card["forecast_sha256"]

    def receipt(self, **changes):
        return {"schema": SCHEMA, "namespace": "SYNTHETIC_LAB", "match_id": "synthetic-1",
                "market": "1X2_FT", "cutoff_utc": "2025-01-01T22:00:00Z",
                "forecast_sha256": self.pin, "model_sha256": forecast()["record"]["model_sha256"],
                "code_sha256": "c" * 64, "input_receipt_sha256": "d" * 64,
                "source_row_sha256": "e" * 64, "formula_id": "1", "formula_version": "1.0",
                "formula_sha256": "f" * 64, "run_sha256": "a" * 64,
                "oracle_sha256": "b" * 64} | changes

    def cli(self, op, *args, data=b"", rc=0):
        proc = subprocess.run([sys.executable, "-B", str(CLI), "--db", str(self.db),
                               op, self.key, *args], input=data, capture_output=True,
                              timeout=10)
        self.assertEqual(proc.returncode, rc, proc.stderr)
        return json.loads(proc.stdout) if rc == 0 else None

    def submit(self, receipt, *, rc=0, pin=None, expected=None):
        data = json.dumps(receipt).encode()
        return self.cli("append", pin or self.pin, expected or sha256(data).hexdigest(), data=data,
                        rc=rc)

    def test_round_trip_restart_reuse_and_add_version_preserve_forecast(self):
        self.assertEqual(self.cli("read")["evidence"], [])
        before = read_card(self.db, self.key)
        one = self.submit(self.receipt())
        self.assertEqual(self.submit(self.receipt()), one | {"state": "REUSED"})
        self.submit(self.receipt(oracle_sha256="7" * 64), rc=2)
        two = self.submit(self.receipt(formula_version="1.1", formula_sha256="8" * 64,
                                       run_sha256="9" * 64))
        listing = self.cli("read")
        self.assertFalse(listing["provider_pit_verified"])
        self.assertEqual({e["evidence_sha256"] for e in listing["evidence"]},
                         {one["evidence_sha256"], two["evidence_sha256"]})
        self.assertEqual(read_card(self.db, self.key), before)
        with sqlite3.connect(self.db) as db:
            for stmt in ("DELETE FROM match_evidence", "UPDATE match_evidence SET payload='bad'"):
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute(stmt)

    def test_invalid_byte_identity_source_or_oracle_never_appends(self):
        for changed in ({"namespace": "SYNTHETIC_OTHER"}, {"match_id": "another"},
                        {"schema": "AGGREGATE_ONLY"}, {"market": "BTTS"},
                        {"code_sha256": "2" * 64}, {"model_sha256": "2" * 64},
                        {"forecast_sha256": "3" * 64}, {"input_receipt_sha256": "3" * 64},
                        {"cutoff_utc": "2025-01-01T22:00:01Z"}, {"oracle_sha256": "a" * 64},
                        {"provider_pit_verified": True}, {"outcome": {"goals": 3}}):
            self.submit(self.receipt(**changed), rc=2)
        self.submit(self.receipt(), rc=2, pin="2" * 64)
        self.submit(self.receipt(), rc=2, expected="2" * 64)
        self.submit({"snapshot_rows": 99, "comparisons": 1000}, rc=2)
        self.assertEqual(self.cli("read")["evidence"], [])
