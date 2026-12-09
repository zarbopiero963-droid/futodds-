"""Synthetic tests for the local persistent E16 label release seam."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from e16_holdout_admission import AdmissionError, registration_digest
from e16_paired_freeze import _bytes
from e16_persistent_custody import enroll, score_once_from_custody
from test_e16_paired_freeze import independent_fixture_pins, sample


def evidence(r):
    return dict(expected_freeze_sha256=registration_digest(r),
                expected_registration_sha256=registration_digest(r["comparison"]["registration"]),
                expected_custody_sha256=registration_digest(r["custody"]),
                expected_forecast_commitments=independent_fixture_pins(r))


def fixture():
    receipt, release = sample()
    raw = _bytes(release)
    return _bytes(receipt), raw, evidence(receipt) | {
        "expected_release_sha256": sha256(raw).hexdigest(),
    }


CID = "custodian-fixture-01"
ENTRY = """
from pathlib import Path
import os, sys
from e16_holdout_admission import AdmissionError
from e16_persistent_custody import score_once_from_custody
from test_e16_persistent_custody import CID, fixture
r, label, pins = fixture()
def opener():
    with Path(sys.argv[2]).open("ab") as f:
        f.write(b"open\\n")
    if sys.argv[3] == "crash":
        os._exit(23)
    return label
try:
    score_once_from_custody(Path(sys.argv[1]), CID, r, open_labels=opener, **pins)
except AdmissionError as exc:
    if "already consumed" not in str(exc):
        raise
    raise SystemExit(4)
"""


class PersistentCustodyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "registry.sqlite"
        self.marker = Path(self.temp.name) / "opened"
        self.receipt, self.release, self.pins = fixture()
        self.calls = 0

    def opener(self):
        self.calls += 1
        return self.release

    def enroll_once(self):
        enroll(self.db, CID, self.receipt, **self.pins)

    def score(self, *, custody_id=CID, **kwargs):
        return score_once_from_custody(self.db, custody_id, self.receipt,
            **({"open_labels": self.opener} | self.pins | kwargs))

    def test_missing_and_wrong_bindings_do_not_consume_or_open(self):
        with self.assertRaisesRegex(AdmissionError, "claim unavailable"):
            self.score()
        self.assertFalse(self.db.exists())
        self.enroll_once()
        with self.assertRaisesRegex(AdmissionError, "binding mismatch"):
            self.score(custody_id="unknown")
        with self.assertRaisesRegex(AdmissionError, "binding mismatch"):
            self.score(expected_release_sha256="e" * 64)
        with self.assertRaisesRegex(AdmissionError, "boundary"):
            self.score(clock=lambda: datetime(2025, 1, 4, tzinfo=timezone.utc))
        # A newly valid wrapper (and independently reconciled pinned bytes)
        # cannot spend enrollment for the original authorized exact packet.
        alternate, _ = sample()
        alternate["predictions_sealed_utc"] = "2025-01-04T15:00:01Z"
        with self.assertRaisesRegex(AdmissionError, "binding mismatch"):
            score_once_from_custody(self.db, CID, _bytes(alternate),
                open_labels=self.opener, **(self.pins | evidence(alternate)))
        self.assertEqual(self.calls, 0)
        result = self.score()
        self.assertEqual(self.calls, 1)
        self.assertEqual(result["release_proof"], "ONE_ATTEMPT_PER_ENROLLED_COHORT_LOCAL_SQLITE")
        self.assertEqual(result["matched_pairs"], 2)
        self.assertFalse(result["oos_certified"])
        with self.assertRaisesRegex(AdmissionError, "already consumed"):
            self.score()
        self.assertEqual(self.calls, 1)

    def test_cannot_reenroll_same_id_or_same_cohort_under_fresh_wrapper(self):
        self.enroll_once()
        self.score()
        with self.assertRaisesRegex(AdmissionError, "already enrolled"):
            self.enroll_once()
        alternate, _ = sample()
        alternate["predictions_sealed_utc"] = "2025-01-04T15:00:01Z"
        with self.assertRaisesRegex(AdmissionError, "already enrolled"):
            enroll(self.db, "alternative-id", _bytes(alternate), **(self.pins | evidence(alternate)))
        with self.assertRaisesRegex(AdmissionError, "already consumed"):
            self.score()

    def test_missing_io_or_incorrect_bytes_spend_claim(self):
        def failed():
            raise OSError("synthetic read failure")

        for mode, opener in (("bad", lambda: b"bad"), ("failed", failed)):
            with self.subTest(mode=mode):
                self.db = Path(self.temp.name) / (mode + ".sqlite")
                self.enroll_once()
                with self.assertRaises(OSError if mode == "failed" else AdmissionError):
                    self.score(open_labels=opener)
                with self.assertRaisesRegex(AdmissionError, "already consumed"):
                    self.score()
                self.assertEqual(self.calls, 0)

    def worker(self, mode="normal"):
        return subprocess.Popen(
            [sys.executable, "-B", "-c", ENTRY, str(self.db), str(self.marker), mode],
            cwd=Path(__file__).parent, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def wait_worker(self, proc):
        with proc:
            try:
                _, stderr = proc.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
                raise
            self.assertEqual(stderr, b"")
            return proc.returncode

    def test_two_processes_only_one_opener(self):
        self.enroll_once()
        first, second = self.worker(), self.worker()
        self.assertEqual(sorted([self.wait_worker(first), self.wait_worker(second)]), [0, 4])
        self.assertEqual(self.marker.read_bytes(), b"open\n")

    def test_hard_exit_in_opener_remains_consumed_after_restart(self):
        self.enroll_once()
        self.assertEqual(self.wait_worker(self.worker("crash")), 23)
        self.assertEqual(self.wait_worker(self.worker()), 4)
        self.assertEqual(self.marker.read_bytes(), b"open\n")
