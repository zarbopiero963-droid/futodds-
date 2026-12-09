import contextlib
import io
import json
import sys
import unittest
from unittest.mock import patch

from release_index_contract import example, main, validate


class IndexTest(unittest.TestCase):
    def setUp(self):
        self.catalog, self.index, self.artifacts, self.counts = example()

    def check(self):
        return validate(self.catalog, self.index, self.artifacts, self.counts)

    def test_scoped_report(self):
        self.assertEqual(self.check(), {"scope": "SYNTHETIC_OFFLINE_ONLY", "indexed": 2,
                                       "counts": {"indicator": 2}, "release_ready": False})

    def test_missing_and_duplicate(self):
        saved = self.index.pop()
        with self.assertRaisesRegex(ValueError, "omits"):
            self.check()
        self.index.append(self.index[0])
        with self.assertRaisesRegex(ValueError, "repeated"):
            self.check()
        self.index[-1] = saved
        self.catalog[-1] = self.catalog[0]
        with self.assertRaisesRegex(ValueError, "duplicate catalog"):
            self.check()

    def test_restricted_does_not_export_link_or_claim(self):
        for field in ("target", "status", "formula", "evidence"):
            with self.subTest(field=field):
                self.index[1][field] = "fixture-secret"
                with self.assertRaisesRegex(ValueError, "restricted row"):
                    self.check()
                self.index[1].pop(field)

    def test_stale_and_unapproved_path(self):
        self.artifacts[self.catalog[0]["target"]] += " edited"
        with self.assertRaisesRegex(ValueError, "stale"):
            self.check()
        self.catalog[0]["target"] = "docs/scientific-manual/../private.md"
        with self.assertRaisesRegex(ValueError, "outside"):
            self.check()

    def test_claim_needs_matching_public_evidence(self):
        c = self.catalog[0]
        c["status"] = self.index[0]["status"] = "SCIENTIFICALLY_VALIDATED"
        c["evidence"] = {"kind": "SYNTHETIC", "visibility": "PUBLIC_APPROVED",
                         "card_sha256": c["card_sha256"]}
        with self.assertRaisesRegex(ValueError, "unsupported"):
            self.check()
        c["evidence"]["kind"] = "INDEPENDENT_REAL_DATA"
        c["evidence"]["visibility"] = "RESTRICTED"
        with self.assertRaisesRegex(ValueError, "unsupported"):
            self.check()
        c["evidence"]["visibility"] = "PUBLIC_APPROVED"
        self.assertFalse(self.check()["release_ready"])

    def test_cli(self):
        out = io.StringIO()
        with patch.object(sys, "argv", ["release_index_contract", "--demo"]), contextlib.redirect_stdout(out):
            main()
        self.assertEqual(json.loads(out.getvalue()), self.check())


if __name__ == "__main__":
    unittest.main()
