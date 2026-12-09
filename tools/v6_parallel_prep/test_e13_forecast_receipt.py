from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

import e13_forecast_receipt as receipt
from e13_training_receipt import digest


def fixture():
    rows = (("m-1", "2026-01-01T00:00:00+00:00", "1/3"),)
    return dict(model_sha256="a"*64, donor_sha256="b"*64, target_sha256="c"*64,
                forecast_sha256=digest(rows), scope="CALLER_ATTESTED_FORECAST_ONLY",
                promotion=False, forecasts=rows, excluded_insufficient_history=0)


class ForecastReceiptTest(unittest.TestCase):
    def verify(self, path, pin):
        return receipt.reopen(path, expected_receipt_sha256=pin,
                              expected_donor_sha256="b"*64, expected_target_sha256="c"*64)

    def test_exact_shape_rejects_scores_and_bad_internal_digest(self):
        for changed in (dict(scores=[0]), dict(forecasts=[("m", "clock", "1/3", 1)]),
                        dict(forecast_sha256="0"*64)):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                receipt._envelope(dict(fixture(), **changed))

    def test_roundtrip_no_overwrite_and_canonical_validation(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/receipt.NAME
            pin = receipt.publish(d, fixture())
            raw = f.read_bytes()
            self.assertEqual(sha256(raw).hexdigest(), pin)
            self.assertEqual(f.stat().st_mode & 0o777, 0o600)
            self.assertEqual(self.verify(d, pin)["forecasts"], [list(fixture()["forecasts"][0])])
            with self.assertRaises(FileExistsError):
                receipt.publish(d, fixture())
            self.assertEqual(list(Path(d).iterdir()), [f])
            self.assertEqual(f.read_bytes(), raw)
            f.write_bytes(raw + b"\n")
            with self.assertRaisesRegex(ValueError, "noncanonical"):
                self.verify(d, sha256(f.read_bytes()).hexdigest())

    def test_credentials_for_reopen_come_from_outside_the_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/receipt.NAME
            original = receipt.publish(d, fixture())
            raw = f.read_bytes()
            f.write_bytes(raw.replace(b"1/3", b"2/3"))
            with self.assertRaisesRegex(ValueError, "external receipt digest"):
                self.verify(d, original)
            stale = json.loads(raw)
            stale["forecasts"][0][2] = "2/3"
            stale["forecast_sha256"] = digest(stale["forecasts"])
            stale["target_sha256"] = "d"*64
            repack = receipt._canonical(stale)
            f.write_bytes(repack)
            with self.assertRaisesRegex(ValueError, "external receipt digest"):
                self.verify(d, original)
            with self.assertRaisesRegex(ValueError, "external split digest"):
                self.verify(d, sha256(repack).hexdigest())

    def test_refuses_unisolated_directory_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)
            path.chmod(0o755)
            with self.assertRaisesRegex(ValueError, "owner-only"):
                receipt.publish(d, fixture())
            path.chmod(0o700)
            target = path/"not-receipt"
            target.write_bytes(b"untouched")
            (path/receipt.NAME).symlink_to(target)
            with self.assertRaises(FileExistsError):
                receipt.publish(d, fixture())
            self.assertEqual(target.read_bytes(), b"untouched")
            with self.assertRaises(OSError):
                self.verify(d, "0"*64)
