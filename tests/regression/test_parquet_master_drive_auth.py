"""Offline Windows Drive credential and preflight regressions."""
from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from futodds.parquet_master import drive_auth as d
from futodds.parquet_master.config import ORIGINAL_PARQUET_FOLDER_ID, CODEX_MASTER_FOLDER_ID
from futodds.parquet_master.drive import GoogleDriveStore
from futodds.parquet_master.errors import DriveError

pytestmark = pytest.mark.fast
ISOLATED = "test_isolated_folder"
USER = {
    "type": "authorized_user",
    "client_id": "synthetic-client",
    "client_secret": "synthetic-secret",
    "refresh_token": "synthetic-refresh",
    "token": "synthetic-stale-token",
    "scopes": [d.FILE_SCOPE],
}


def write(tmp_path, obj):
    p = tmp_path / "synthetic path not in errors.json"
    p.write_text(json.dumps(obj), encoding="utf-8-sig")
    return p


def test_environment_conflict_fails_closed(tmp_path):
    a, b = d.CREDENTIAL_ENV_VARS
    p = str(tmp_path / "candidate.json")
    assert d.credential_path({a: "", b: p}) == p
    assert d.credential_path({a: p, b: p}) == p
    with pytest.raises(DriveError, match="DRIVE_AUTH_CONFLICT"):
        d.credential_path({a: p, b: p + "other"})


def test_native_store_rejects_conflict_before_building_service(tmp_path, monkeypatch):
    for env in ("FUTODDS_DRIVE_BRIDGE_DIR", "FUTODDS_ISOLATED_LOCAL_STORE"):
        monkeypatch.delenv(env, raising=False)
    for i, env in enumerate(d.CREDENTIAL_ENV_VARS):
        monkeypatch.setenv(env, str(tmp_path / f"{i}.json"))
    with pytest.raises(DriveError, match="DRIVE_AUTH_CONFLICT"):
        GoogleDriveStore.from_env(ISOLATED)


@pytest.mark.parametrize(("changes", "code"), [
    ({"type": "external_account"}, "DRIVE_AUTH_FORMAT"),
    ({"type": None}, "DRIVE_AUTH_FORMAT"),
    ({"client_secret": " "}, "DRIVE_AUTH_FORMAT"),
    ({"refresh_token": None}, "DRIVE_AUTH_FORMAT"),
    ({"scopes": []}, "DRIVE_AUTH_SCOPE"),
    ({"scopes": ["https://www.googleapis.com/auth/drive.readonly"]}, "DRIVE_AUTH_SCOPE"),
    ({"scopes": [d.FILE_SCOPE, "openid"]}, "DRIVE_AUTH_SCOPE"),
    ({"token_uri": "https://invalid.invalid/token"}, "DRIVE_AUTH_ENDPOINT"),
    ({"universe_domain": "invalid.invalid"}, "DRIVE_AUTH_ENDPOINT"),
])
def test_invalid_credential_fails_without_network(tmp_path, changes, code):
    with pytest.raises(DriveError, match=code) as exc:
        d.build_drive_service(write(tmp_path, {**USER, **changes}))
    for secret in (*[USER[k] for k in ("client_secret", "refresh_token", "token")], "synthetic path"):
        assert secret not in str(exc.value)


def google_libs():
    pytest.importorskip("google.oauth2.credentials")
    pytest.importorskip("googleapiclient.discovery")
    from google.auth.exceptions import RefreshError
    from google.oauth2.credentials import Credentials
    from googleapiclient import discovery
    return Credentials, discovery, RefreshError


def test_authorized_user_with_bom_refreshes_using_original_grant(tmp_path, monkeypatch):
    creds_type, discovery, _ = google_libs()
    path = write(tmp_path, USER)
    raw = path.read_bytes()
    observations = []

    def refresh(self, request):
        observations.append((self.token, self.scopes, self.token_uri))
        self.token = "new-in-memory-only"

    build = Mock(return_value=object())
    monkeypatch.setattr(creds_type, "refresh", refresh)
    monkeypatch.setattr(discovery, "build", build)
    assert d.build_drive_service(path, verify_refresh=True) is build.return_value
    assert observations == [(None, (d.FILE_SCOPE,), d.TOKEN_URI)]
    assert build.call_args.kwargs["credentials"].token == "new-in-memory-only"
    assert build.call_args.kwargs["static_discovery"] is True
    assert path.read_bytes() == raw


def test_revoked_refresh_redacts_upstream_and_does_not_build(tmp_path, monkeypatch):
    creds_type, discovery, error = google_libs()
    build = Mock()
    monkeypatch.setattr(creds_type, "refresh", Mock(side_effect=error("sensitive raw response")))
    monkeypatch.setattr(discovery, "build", build)
    with pytest.raises(DriveError, match="DRIVE_AUTH_REFRESH") as exc:
        d.build_drive_service(write(tmp_path, USER), verify_refresh=True)
    assert "sensitive raw response" not in str(exc.value)
    build.assert_not_called()


def folder(id_, *, write=False):
    return {"id": id_, "mimeType": "application/vnd.google-apps.folder", "trashed": False,
            "capabilities": {"canListChildren": True, "canAddChildren": write}}


def test_readonly_probe_never_attempts_write():
    backend = Mock()
    api = backend.files.return_value
    api.get.return_value.execute.side_effect = [folder(ORIGINAL_PARQUET_FOLDER_ID), folder(ISOLATED, write=True)]
    result = d.probe_isolated_access(backend, ISOLATED)
    assert result["write_test"] == "NOT_TESTED"
    assert result["checkpoint_and_lock"] == "NOT_TOUCHED"
    calls = [c[0] for c in api.mock_calls]
    assert calls == ["get", "get().execute", "list", "list().execute"] * 2


def test_missing_target_permission_and_official_root_fail_closed():
    backend = Mock()
    api = backend.files.return_value
    with pytest.raises(DriveError, match="DRIVE_AUTH_ROOT"):
        d.probe_isolated_access(backend, CODEX_MASTER_FOLDER_ID)
    backend.files.assert_not_called()
    api.get.return_value.execute.side_effect = [folder(ORIGINAL_PARQUET_FOLDER_ID), folder(ISOLATED)]
    with pytest.raises(DriveError, match="DRIVE_AUTH_PERMISSIONS"):
        d.probe_isolated_access(backend, ISOLATED)


def test_probe_masks_raw_http_error(monkeypatch, capsys, tmp_path):
    for env in ("FUTODDS_DRIVE_BRIDGE_DIR", "FUTODDS_ISOLATED_LOCAL_STORE", *d.CREDENTIAL_ENV_VARS):
        monkeypatch.delenv(env, raising=False)
    monkeypatch.setenv(d.CREDENTIAL_ENV_VARS[0], str(tmp_path / "ignored.json"))
    error = RuntimeError("unredacted body")
    error.resp = SimpleNamespace(status=403)
    monkeypatch.setattr(d, "build_drive_service", Mock(side_effect=error))
    assert d.main(["--isolated-root-folder-id", ISOLATED]) == 3
    assert capsys.readouterr().err.strip() == "DRIVE_AUTH_PROBE: Drive metadata request failed (HTTP status 403)"


def test_service_account_keeps_existing_scope_and_forces_refresh(tmp_path, monkeypatch):
    _, discovery, _ = google_libs()
    from google.oauth2.service_account import Credentials
    info = {"type": "service_account", "client_email": "synthetic@example.invalid", "private_key": "fake",
            "token_uri": d.TOKEN_URI}
    account = SimpleNamespace(token="synthetic-fresh", refresh=Mock())
    create = Mock(return_value=account)
    build = Mock()
    monkeypatch.setattr(Credentials, "from_service_account_info", create)
    monkeypatch.setattr(discovery, "build", build)
    d.build_drive_service(write(tmp_path, info), verify_refresh=True)
    create.assert_called_once_with(info, scopes=(d.DRIVE_SCOPE,))
    account.refresh.assert_called_once()
    assert build.call_args.kwargs["credentials"] is account


def test_probe_refuses_backend_override_before_auth(monkeypatch, capsys):
    monkeypatch.setenv("FUTODDS_ISOLATED_LOCAL_STORE", "ignored")
    build = Mock()
    monkeypatch.setattr(d, "build_drive_service", build)
    assert d.main(["--isolated-root-folder-id", ISOLATED]) == 2
    assert "DRIVE_AUTH_BACKEND" in capsys.readouterr().err
    build.assert_not_called()


def test_native_field_mask_matches_official_drive_v3_discovery():
    pytest.importorskip("googleapiclient.discovery_cache")
    from googleapiclient.discovery_cache import get_static_doc
    from futodds.parquet_master.drive import GoogleApiBackend

    spec = json.loads(get_static_doc("drive", "v3"))
    known_fields = spec["schemas"]["File"]["properties"]
    assert set(GoogleApiBackend._FILE_FIELDS.split(",")) <= known_fields.keys()
    assert "etag" not in known_fields


def test_native_compare_and_swap_and_production_fail_before_network(tmp_path):
    from futodds.parquet_master.drive import GoogleApiBackend
    from futodds.parquet_master.errors import IsolatedModeError

    service = Mock()
    backend = GoogleApiBackend("unused", service=service)
    with pytest.raises(DriveError, match="DRIVE_CAS_UNQUALIFIED"):
        backend.update_if_match(tmp_path / "candidate.json", "ignored-id", '"valid-looking-tag"')
    service.files.assert_not_called()
    with pytest.raises(IsolatedModeError, match="DRIVE_CAS_UNQUALIFIED"):
        GoogleDriveStore(backend, root_folder_id=ISOLATED, isolated=False)
    service.files.assert_not_called()
