import json
import math
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from test_e17_contract import fixture

CLI = Path(__file__).with_name("e17_match_cards.py")


def forecast(**changes):
    return {"namespace": "SYNTHETIC_LAB", "code_sha256": "c" * 64,
            "input_receipt_sha256": "d" * 64,
            "record": fixture(latest_feature_available_utc="2025-01-01T21:59:59Z", **changes)}


def outcome(**changes):
    return {"namespace": "SYNTHETIC_LAB", "match_id": "synthetic-1", "market": "1X2_FT",
            "kickoff_utc": "2025-01-02T00:00:00Z", "observed_utc": "2025-01-02T02:00:00Z",
            "source_receipt_sha256": "e" * 64, "status": "FINAL_REGULATION_FIXTURE",
            "home_goals": 2, "away_goals": 0} | changes


class MatchCards(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.db = Path(temp.name) / "cards.sqlite"

    def run_cli(self, command, *args, data=None, expected=0):
        proc = subprocess.run([sys.executable, "-B", str(CLI), "--db", str(self.db),
                               command, *args], input=json.dumps(data).encode(), capture_output=True,
                              timeout=10)
        self.assertEqual(proc.returncode, expected, proc.stderr)
        return json.loads(proc.stdout) if expected == 0 else None

    def test_restart_reuses_exact_forecast_and_outcome_separately(self):
        f = forecast()
        first = self.run_cli("seal", data=f)
        key, pin = first["card_key"], first["forecast_sha256"]
        self.assertEqual(self.run_cli("read", key)["metrics"]["reason"], "AWAITING_OUTCOME")
        second = self.run_cli("seal", data=f)
        self.assertEqual(second, first | {"state": "REUSED"})
        third = self.run_cli("append", key, pin, data=outcome())
        self.assertEqual(self.run_cli("append", key, pin, data=outcome()),
                         third | {"state": "REUSED"})
        card = self.run_cli("read", key)
        self.assertEqual(card["forecast_sha256"], pin)
        self.assertEqual(card["metrics"]["brier"], 0.375)
        self.assertAlmostEqual(card["metrics"]["log_loss"], math.log(2))
        self.assertIs(card["metrics"]["correct_top_pick"], True)
        self.assertIs(card["provider_pit_verified"], False)

    def test_refuses_cross_namespace_early_unbound_or_replacement_label(self):
        with sqlite3.connect(self.db) as rogue:
            rogue.execute("SELECT 1")
        self.run_cli("append", "f"*64, "b"*64, data=outcome(), expected=2)
        f = self.run_cli("seal", data=forecast())
        key, pin = f["card_key"], f["forecast_sha256"]
        for bad in (outcome(namespace="SYNTHETIC_OTHER"),
                    outcome(match_id="other"), outcome(market="BTTS"),
                    outcome(observed_utc="2025-01-02T00:00:00.0Z"),
                    outcome(source_receipt_sha256="d"*64)):
            self.run_cli("append", key, pin, data=bad, expected=2)
        self.run_cli("append", key, "f"*64, data=outcome(), expected=2)
        self.assertIsNone(self.run_cli("read", key)["outcome"])
        self.run_cli("append", key, pin, data=outcome())
        self.run_cli("append", key, pin, data=outcome(home_goals=3), expected=2)
        self.run_cli("seal", data=forecast(probabilities=dict(home=.6, draw=.2, away=.2)),
                     expected=2)
        with sqlite3.connect(self.db) as conn:
            for stmt in ("DELETE FROM forecasts", "UPDATE outcomes SET payload='invalid'"):
                with self.assertRaises(sqlite3.IntegrityError):
                    conn.execute(stmt)

    def test_no_outcome_input_and_zero_mass_is_not_capped(self):
        self.run_cli("seal", data=forecast() | {"outcome": outcome()}, expected=2)
        f = self.run_cli("seal", data=forecast(probabilities=dict(home=0, draw=.5, away=.5)))
        self.run_cli("append", f["card_key"], f["forecast_sha256"], data=outcome())
        m = self.run_cli("read", f["card_key"])["metrics"]
        self.assertEqual(m["brier"], 1.5)
        self.assertIsNone(m["correct_top_pick"])
        self.assertIsNone(m["log_loss"])
        self.assertEqual(m["log_loss_status"], "INFINITE_ZERO_MASS")

    def test_void_and_missing_forecasts_are_not_scored(self):
        for result, expectation in ((outcome(), "NOT_EVALUABLE"),
                                   (outcome(status="VOID", home_goals=None, away_goals=None), "VOID")):
            f = forecast(status="MISSING", reason="MISSING_MODEL", probabilities=None,
                         model_sha256=None)
            f["input_receipt_sha256"] = ("d" if expectation == "VOID" else "1") * 64
            receipt = self.run_cli("seal", data=f)
            self.run_cli("append", receipt["card_key"], receipt["forecast_sha256"], data=result)
            self.assertEqual(self.run_cli("read", receipt["card_key"])["metrics"]["status"],
                             expectation)

    def test_cutoff_equality_is_not_strictly_prior(self):
        envelope = forecast()
        envelope["record"]["latest_feature_available_utc"] = "2025-01-01T22:00:00.0Z"
        self.run_cli("seal", data=envelope, expected=2)
        self.assertFalse(self.db.exists())
