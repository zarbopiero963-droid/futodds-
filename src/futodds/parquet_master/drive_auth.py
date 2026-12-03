"""Explicit, noninteractive authentication for the Parquet MASTER Drive API."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Mapping

from futodds.parquet_master.errors import DriveError

CREDENTIAL_ENV_VARS = ("FUTODDS_DRIVE_CREDENTIALS_PATH", "GOOGLE_APPLICATION_CREDENTIALS")
DRIVE_SCOPE = "https://www.googleapis.com/auth/drive"
FILE_SCOPE = "https://www.googleapis.com/auth/drive.file"
TOKEN_URI = "https://oauth2.googleapis.com/token"


def credential_path(env: Mapping[str, str] | None = None) -> str:
    """Resolve explicit configuration only. No account, browser or ADC fallback."""
    env = os.environ if env is None else env
    paths = [env.get(name, "").strip() for name in CREDENTIAL_ENV_VARS]
    configured = [os.path.normcase(os.path.abspath(p)) for p in paths if p]
    if len(set(configured)) > 1:
        raise DriveError("DRIVE_AUTH_CONFLICT: configure one explicit Drive credential path")
    return next((p for p in paths if p), "")


def _nonempty(info: dict[str, Any], *keys: str) -> bool:
    return all(isinstance(info.get(key), str) and info[key].strip() for key in keys)


def build_drive_service(path: str | Path, *, verify_refresh: bool = False) -> Any:
    """Read trusted local credentials and build an official v3 client without login.

    Errors deliberately do not interpolate the credential path, identity, token or
    upstream exception details. Access tokens from disk are not trusted as proof
    that unattended refresh works.
    """
    if not path:
        raise DriveError("DRIVE_AUTH_NOT_CONFIGURED: set an explicit Drive credential path")
    try:
        # Windows PowerShell may have saved a UTF-8 BOM.
        info = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError):
        raise DriveError("DRIVE_AUTH_FILE: unreadable or invalid local credential JSON") from None
    if not isinstance(info, dict):
        raise DriveError("DRIVE_AUTH_FORMAT: expected a credential object")
    kind = info.get("type")
    token_uri = info.get("token_uri", TOKEN_URI)
    if token_uri != TOKEN_URI or info.get("universe_domain", "googleapis.com") != "googleapis.com":
        raise DriveError("DRIVE_AUTH_ENDPOINT: only the standard Google token endpoint is allowed")

    if kind == "service_account":
        if not _nonempty(info, "client_email", "private_key", "token_uri"):
            raise DriveError("DRIVE_AUTH_FORMAT: incomplete service account credential")
        scopes = (DRIVE_SCOPE,)
    elif kind == "authorized_user":
        if not _nonempty(info, "client_id", "client_secret", "refresh_token"):
            raise DriveError("DRIVE_AUTH_FORMAT: a refreshable OAuth user credential is required")
        scopes = info.get("scopes")
        if isinstance(scopes, str):
            scopes = scopes.split()
        if not isinstance(scopes, (list, tuple)) or not scopes or any(
            not isinstance(scope, str) or scope not in {DRIVE_SCOPE, FILE_SCOPE}
            for scope in scopes
        ):
            raise DriveError("DRIVE_AUTH_SCOPE: record the Drive-only scope already granted")
        scopes = tuple(scopes)
    else:
        raise DriveError("DRIVE_AUTH_FORMAT: expected service_account or authorized_user JSON")

    try:
        from google.auth.exceptions import GoogleAuthError
        from google.auth.transport.requests import Request
        from google.oauth2 import credentials, service_account
        from googleapiclient.discovery import build
    except ImportError:
        raise DriveError("DRIVE_AUTH_DEPENDENCIES: install the 'drive' extra") from None

    try:
        if kind == "service_account":
            auth = service_account.Credentials.from_service_account_info(info, scopes=scopes)
        else:
            # Load only the fields needed for offline refresh. Do not copy a cached
            # access token, account, quota project, RAPT token or endpoint overrides.
            auth = credentials.Credentials(
                token=None, refresh_token=info["refresh_token"], token_uri=TOKEN_URI,
                client_id=info["client_id"], client_secret=info["client_secret"], scopes=scopes,
            )
    except (GoogleAuthError, ValueError, TypeError):
        raise DriveError("DRIVE_AUTH_FORMAT: credential cannot be loaded") from None
    if verify_refresh:
        request = Request()

        def bounded_request(*args: Any, **kwargs: Any) -> Any:
            kwargs["timeout"] = min(kwargs.get("timeout") or 20, 20)
            return request(*args, **kwargs)

        try:
            auth.refresh(bounded_request)
        except (GoogleAuthError, ValueError):
            raise DriveError("DRIVE_AUTH_REFRESH: offline refresh rejected or unavailable") from None
        if not auth.token or (getattr(auth, "granted_scopes", None) is not None and
                              not set(scopes).intersection(auth.granted_scopes)):
            raise DriveError("DRIVE_AUTH_SCOPE: Google did not grant the required Drive capability")
    return build("drive", "v3", credentials=auth, cache_discovery=False, static_discovery=True)


def probe_isolated_access(service: Any, isolated_root: str) -> dict[str, Any]:
    """Exercise metadata permissions only; does not create, touch or fetch files."""
    from futodds.parquet_master.config import ORIGINAL_PARQUET_FOLDER_ID

    _validate_root(isolated_root)
    api = service.files()
    fields = "id,mimeType,trashed,capabilities(canAddChildren,canListChildren)"
    for file_id, destination in ((ORIGINAL_PARQUET_FOLDER_ID, False), (isolated_root, True)):
        folder = api.get(fileId=file_id, fields=fields, supportsAllDrives=True).execute()
        caps = folder.get("capabilities") or {}
        if (
            folder.get("id") != file_id
            or folder.get("mimeType") != "application/vnd.google-apps.folder"
            or folder.get("trashed") is not False
            or caps.get("canListChildren") is not True
            or (destination and caps.get("canAddChildren") is not True)
        ):
            raise DriveError("DRIVE_AUTH_PERMISSIONS: required source or isolated target permissions missing")
        api.list(
            q=f"'{file_id}' in parents and trashed=false", pageSize=1,
            fields="nextPageToken,files(id)", supportsAllDrives=True, includeItemsFromAllDrives=True,
        ).execute()
    return {
        "source_metadata_and_list": "PASS",
        "isolated_target_metadata_and_list": "PASS",
        "isolated_target_can_add_children": True,
        "write_test": "NOT_TESTED",
        "checkpoint_and_lock": "NOT_TOUCHED",
    }


def _validate_root(isolated_root: str) -> None:
    import re
    from futodds.parquet_master.config import (
        CODEX_RESERVED_FOLDER_IDS, CSV_MASTER_AUDIT_FOLDER_ID,
        OFFICIAL_MASTER_CHECKPOINT_FILE_ID, OFFICIAL_MASTER_LOCK_FILE_ID,
        ORIGINAL_PARQUET_FOLDER_ID,
    )

    blocked = CODEX_RESERVED_FOLDER_IDS | {
        CSV_MASTER_AUDIT_FOLDER_ID, OFFICIAL_MASTER_CHECKPOINT_FILE_ID,
        OFFICIAL_MASTER_LOCK_FILE_ID, ORIGINAL_PARQUET_FOLDER_ID,
    }
    if not re.fullmatch(r"[A-Za-z0-9_-]{10,}", isolated_root) or isolated_root in blocked:
        raise DriveError("DRIVE_AUTH_ROOT: a valid isolated, nonofficial folder ID is required")


def main(argv: list[str] | None = None) -> int:
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Read-only isolated Drive auth and ACL probe")
    parser.add_argument("--isolated-root-folder-id", required=True)
    args = parser.parse_args(argv)
    try:
        _validate_root(args.isolated_root_folder_id)
        if os.environ.get("FUTODDS_DRIVE_BRIDGE_DIR", "").strip() or os.environ.get(
            "FUTODDS_ISOLATED_LOCAL_STORE", ""
        ).strip():
            raise DriveError("DRIVE_AUTH_BACKEND: unset local store and bridge before probing native Drive")
        service = build_drive_service(credential_path(), verify_refresh=True)
        print(json.dumps({"oauth_refresh": "PASS", **probe_isolated_access(service, args.isolated_root_folder_id)}, sort_keys=True))
    except DriveError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except Exception as exc:
        # Never echo HTTP response bodies or tracebacks to unattended task logs.
        status = getattr(getattr(exc, "resp", None), "status", None)
        code = str(status) if isinstance(status, int) else "unknown"
        print(f"DRIVE_AUTH_PROBE: Drive metadata request failed (HTTP status {code})", file=sys.stderr)
        return 3
    return 0
