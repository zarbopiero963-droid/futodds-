from __future__ import annotations

from pathlib import Path
import runpy
import sys
from unittest.mock import patch
import unittest
from urllib.parse import urlencode

NS = runpy.run_path(str(Path(__file__).resolve().parents[2] / "packaging" / "google_drive_picker_grant.py"))
PARAMS = NS["authorize_params"]
CALLBACK = NS["parse_callback"]
SCOPE = NS["SCOPE"]
FILES = ["alpha_master_123", "bravo_master_234"]
CLIENT = {"auth_uri": NS["AUTH_URI"], "token_uri": NS["TOKEN_URI"],
          "client_id": "desktop.apps.googleusercontent.com"}


def callback(**changes):
    values = {"state": "check", "code": "fake-code", "scope": SCOPE,
              "picked_file_ids": ",".join(reversed(FILES))}
    values.update(changes)
    return NS["CALLBACK_PATH"] + "?" + urlencode(values, doseq=True)


class TestGooglePickerGrant(unittest.TestCase):
    def test_exact_scope_and_pkce(self):
        params = PARAMS(CLIENT, FILES, "http://127.0.0.1:8765/oauth2callback", "check", "verifier")
        self.assertEqual(params["scope"], SCOPE)
        self.assertEqual(params["file_ids"], ",".join(FILES))
        self.assertEqual(params["trigger_onepick"], "true")
        self.assertEqual(params["include_granted_scopes"], "false")
        self.assertEqual(params["code_challenge_method"], "S256")
        self.assertNotEqual(params["code_challenge"], "verifier")

    def test_rejects_duplicate_or_unknown_selection(self):
        for picked in (["only_one_123"], FILES + ["other_file_123"], FILES * 2):
            with self.subTest(picked=picked), self.assertRaises(ValueError):
                CALLBACK(callback(picked_file_ids=",".join(picked)), "check", FILES)
        with self.assertRaises(ValueError):
            PARAMS(CLIENT, FILES * 2, "loopback", "check", "verifier")

    def test_accepts_exact_set_and_rejects_ambiguous_callback(self):
        self.assertEqual(CALLBACK(callback(), "check", FILES), "fake-code")
        for change in (dict(state="wrong"), dict(scope=SCOPE+" https://example.com"),
                       dict(error="denied"), dict(code=["first", "second"])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                CALLBACK(callback(**change), "check", FILES)

    def test_rejects_client_redirecting_refresh_grant(self):
        for field in ("auth_uri", "token_uri"):
            client = CLIENT | {field: "https://example.com/"}
            with self.subTest(field=field), self.assertRaises(ValueError):
                PARAMS(client, FILES, "loopback", "check", "verifier")


    def test_folder_requires_two_controls_and_one_distinct_id(self):
        selector = NS["authorized_selection"]
        chosen, folder = selector({"file_ids": FILES, "folder_id":"dedicated_output_123"})
        query = PARAMS(CLIENT, chosen, "loopback", "check", "verifier", allow_folder=folder)
        self.assertEqual(query["allow_folder_selection"], "true")
        self.assertEqual(query["file_ids"].split(","), chosen)
        self.assertNotIn("allow_folder_selection", PARAMS(CLIENT, FILES, "loopback", "check", "verifier"))
        for bad in ({"file_ids":FILES,"folder_id":FILES[0]},
                    {"file_ids":[FILES[0]],"folder_id":"dedicated_output_123"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                selector(bad)


class TestProductionConsentStages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[2] / "packaging"
        with patch.object(sys, "path", [str(path), *sys.path]):
            cls.stage_query = staticmethod(runpy.run_path(
                str(path / "google_drive_production_consent.py"))["stage_query"])

    def test_writer_requests_match_the_only_callback_selection(self):
        targets = FILES + ["dedicated_output_123"]
        for step, target in enumerate(targets, 1):
            query = self.stage_query(CLIENT, targets, step, "loopback", "check", "verifier")
            with self.subTest(step=step):
                self.assertEqual(query["file_ids"], target)
                self.assertNotIn("allow_multiple", query)
                self.assertEqual("allow_folder_selection" in query, step == 3)
                self.assertEqual(query["scope"], SCOPE)
                self.assertEqual(query["code_challenge_method"], "S256")
                self.assertEqual(CALLBACK(callback(picked_file_ids=target), "check", [target]), "fake-code")
                with self.assertRaisesRegex(ValueError, "^SELECTION_MISMATCH$"):
                    CALLBACK(callback(picked_file_ids=",".join(targets)), "check", [target])
        reader = self.stage_query(CLIENT, targets, 0, "loopback", "check", "verifier")
        self.assertEqual(reader["scope"], "https://www.googleapis.com/auth/drive.readonly")
        for field in ("trigger_onepick", "file_ids", "allow_multiple", "allow_folder_selection"):
            self.assertNotIn(field, reader)

    def test_callback_failure_categories_never_expose_parameter_values(self):
        for change, reason in (
            ({"state": "sensitivé"}, "STATE_MISMATCH"),
            ({"state": ["one", "two"]}, "MISSING_STATE"),
            ({"error": "sensitive-provider-error"}, "PROVIDER_DECLINED"),
            ({"picked_file_ids": ""}, "SELECTION_NOT_CONFIRMED"),
            ({"picked_file_ids": "other_sensitive_123"}, "SELECTION_MISMATCH"),
            ({"scope": "sensitive-scope-extra"}, "SCOPE_MISMATCH"),
            ({"scope": ""}, "SCOPE_NOT_CONFIRMED"),
            ({"code": ["sensitive-1", "sensitive-2"]}, "CODE_NOT_CONFIRMED"),
        ):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, "^" + reason + "$"):
                CALLBACK(callback(**change), "check", FILES)
