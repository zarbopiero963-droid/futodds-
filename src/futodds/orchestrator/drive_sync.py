"""Pluggable Drive transport layer and new-file detection via manifest diff.

Two production modes plus a test/offline mode:

- ``local-mirror`` — a directory on disk stands in for Google Drive (CI, tests,
  air-gapped agents).
- ``google-drive`` — official Google Drive API, credentials loaded only from
  the environment (``GOOGLE_APPLICATION_CREDENTIALS`` or
  ``FUTODDS_DRIVE_CREDENTIALS_PATH``). No secrets are hardcoded.
- ``mcp`` — optional bridge: the host agent injects a callable that talks to
  an already-authenticated Drive MCP connector. Still no credentials in git.

Every authorised agent can therefore sync from GitHub + Drive without a
personal VPS login.
"""

from __future__ import annotations

import os
import shutil
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Protocol

from futodds.orchestrator.atomic import atomic_write_json, read_json
from futodds.orchestrator.errors import DriveSyncError, IntegrityError
from futodds.orchestrator.fingerprints import sha256_file

CREDENTIAL_ENV_VARS = (
    "GOOGLE_APPLICATION_CREDENTIALS",
    "FUTODDS_DRIVE_CREDENTIALS_PATH",
)

# Publish destination; never treated as a new source file.
DEFAULT_SYNC_EXCLUDES = ("orchestrator_products/",)


@dataclass(frozen=True)
class RemoteFile:
    """A file visible on the remote (Drive or local mirror)."""

    path: str
    size: int
    sha256: str | None = None
    file_id: str | None = None
    modified: str | None = None


class DriveTransport(Protocol):
    """Minimal contract every Drive adapter must implement."""

    mode: str

    def list_files(self, folder: str = "") -> list[RemoteFile]:
        ...

    def download(self, remote: RemoteFile | str, dest: Path) -> Path:
        ...

    def upload(self, local: Path, dest_folder: str = "", *, dest_name: str | None = None) -> RemoteFile:
        ...


def _iter_regular_files(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(p for p in root.rglob("*") if p.is_file() and not p.name.endswith(".tmp"))


class LocalMirrorTransport:
    """Treat a local directory as a Drive root. Used for tests and offline CI."""

    mode = "local-mirror"

    def __init__(self, root: str | Path):
        if root is None:
            raise DriveSyncError("local-mirror mode requires --mirror-root / FUTODDS_ORCH_MIRROR_ROOT.")
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _resolve(self, folder: str = "") -> Path:
        dest = self.root / folder if folder else self.root
        return dest

    def list_files(self, folder: str = "") -> list[RemoteFile]:
        base = self._resolve(folder)
        files: list[RemoteFile] = []
        for path in _iter_regular_files(base):
            rel = path.relative_to(self.root).as_posix()
            files.append(
                RemoteFile(
                    path=rel,
                    size=path.stat().st_size,
                    sha256=sha256_file(path),
                    file_id=rel,
                )
            )
        return files

    def download(self, remote: RemoteFile | str, dest: Path) -> Path:
        rel = remote.path if isinstance(remote, RemoteFile) else remote
        src = self.root / rel
        if not src.is_file():
            raise DriveSyncError(f"Mirror file not found: {src}")
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        return dest

    def upload(self, local: Path, dest_folder: str = "", *, dest_name: str | None = None) -> RemoteFile:
        local = Path(local)
        if not local.is_file():
            raise DriveSyncError(f"Local file not found for upload: {local}")
        name = dest_name or local.name
        dest = self._resolve(dest_folder) / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(local, dest)
        return RemoteFile(
            path=dest.relative_to(self.root).as_posix(),
            size=dest.stat().st_size,
            sha256=sha256_file(dest),
            file_id=dest.relative_to(self.root).as_posix(),
        )


class GoogleDriveTransport:
    """Google Drive API adapter. Credentials come exclusively from the environment."""

    mode = "google-drive"

    def __init__(self, credentials_path: str | Path, *, client: Any | None = None):
        self.credentials_path = Path(credentials_path)
        if not self.credentials_path.is_file():
            raise DriveSyncError(
                f"Google Drive credentials file not found at {self.credentials_path}. "
                "Set GOOGLE_APPLICATION_CREDENTIALS or FUTODDS_DRIVE_CREDENTIALS_PATH. "
                "The orchestrator never embeds credentials."
            )
        self._client = client

    @classmethod
    def from_env(cls, *, client: Any | None = None) -> "GoogleDriveTransport":
        for var in CREDENTIAL_ENV_VARS:
            value = os.environ.get(var, "").strip()
            if value:
                return cls(value, client=client)
        raise DriveSyncError(
            "google-drive mode is not configured. Set GOOGLE_APPLICATION_CREDENTIALS "
            "or FUTODDS_DRIVE_CREDENTIALS_PATH to a service-account / OAuth client "
            "file that lives outside git. Alternatively use --drive-mode local-mirror "
            "or --drive-mode mcp."
        )

    def list_files(self, folder: str = "") -> list[RemoteFile]:
        if self._client is not None:
            return list(self._client.list_files(folder))
        raise DriveSyncError(
            "Google Drive API client is not bound. Inject a client for the official "
            "API or use the MCP / local-mirror adapter. No credentials were logged."
        )

    def download(self, remote: RemoteFile | str, dest: Path) -> Path:
        if self._client is not None:
            return Path(self._client.download(remote, dest))
        raise DriveSyncError("Google Drive API client is not bound.")

    def upload(self, local: Path, dest_folder: str = "", *, dest_name: str | None = None) -> RemoteFile:
        if self._client is not None:
            return self._client.upload(local, dest_folder, dest_name=dest_name)
        raise DriveSyncError("Google Drive API client is not bound.")


class McpDriveTransport:
    """Bridge to an already-authenticated Drive MCP / host-agent callable.

    The callable signature is ``mcp_call(operation, **kwargs)`` where
    *operation* is ``list_files``, ``download`` or ``upload``. The
    orchestrator never opens a VPS session and never reads a credential
    file unless the host chooses to.
    """

    mode = "mcp"

    def __init__(self, mcp_call: Callable[..., Any] | None = None):
        self._mcp_call = mcp_call

    @classmethod
    def from_env(cls, mcp_call: Callable[..., Any] | None = None) -> "McpDriveTransport":
        return cls(mcp_call=mcp_call)

    def _call(self, operation: str, **kwargs: Any) -> Any:
        if self._mcp_call is None:
            raise DriveSyncError(
                "mcp drive mode requires the host agent to inject an authenticated "
                "MCP callable (mcp_call). No VPS login is used."
            )
        return self._mcp_call(operation, **kwargs)

    def list_files(self, folder: str = "") -> list[RemoteFile]:
        raw = self._call("list_files", folder=folder) or []
        out: list[RemoteFile] = []
        for item in raw:
            if isinstance(item, RemoteFile):
                out.append(item)
            else:
                out.append(RemoteFile(**item))
        return out

    def download(self, remote: RemoteFile | str, dest: Path) -> Path:
        return Path(self._call("download", remote=remote, dest=str(dest)))

    def upload(self, local: Path, dest_folder: str = "", *, dest_name: str | None = None) -> RemoteFile:
        raw = self._call("upload", local=str(local), dest_folder=dest_folder, dest_name=dest_name)
        return raw if isinstance(raw, RemoteFile) else RemoteFile(**raw)


def make_transport(
    mode: str,
    *,
    mirror_root: str | Path | None = None,
    mcp_call: Callable[..., Any] | None = None,
    google_client: Any | None = None,
) -> DriveTransport:
    normalized = (mode or "local-mirror").strip().lower()
    if normalized == "local-mirror":
        if mirror_root is None:
            raise DriveSyncError("local-mirror mode requires a mirror root directory.")
        return LocalMirrorTransport(mirror_root)
    if normalized == "google-drive":
        return GoogleDriveTransport.from_env(client=google_client)
    if normalized == "mcp":
        return McpDriveTransport.from_env(mcp_call=mcp_call)
    raise DriveSyncError(f"Unknown drive mode {mode!r}.")


def manifest_from_listing(files: list[RemoteFile]) -> dict[str, Any]:
    entries = {}
    for item in sorted(files, key=lambda x: x.path):
        parts = item.path.split("/")
        if any(part in {"", ".", ".."} for part in parts) or any(
            char in item.path for char in ("\\", "\x00", ":")
        ):
            raise IntegrityError("Invalid relative path in Drive listing.")
        if item.path in entries:
            raise IntegrityError("Duplicate path in Drive listing.")
        if type(item.size) is not int or item.size < 0:
            raise IntegrityError("Missing or invalid size in Drive listing.")
        if not isinstance(item.sha256, str) or re.fullmatch(r"[a-fA-F0-9]{64}", item.sha256) is None:
            raise IntegrityError("Missing or invalid SHA-256 in Drive listing.")
        entries[item.path] = {
            "sha256": item.sha256.lower(), "size": item.size, "file_id": item.file_id
        }
    return {"schema": "futodds.orchestrator.drive_manifest.v1", "files": entries, "n_files": len(entries)}


def restore_verified_source(transport: DriveTransport, remote: RemoteFile, root: Path) -> bool:
    """Materialize one pinned source without publishing unverified bytes."""
    entry = manifest_from_listing([remote])["files"][remote.path]
    root = root.resolve()
    dest = root / remote.path
    # Incoming is private runner state. Do not follow pre-existing aliases.
    if dest.resolve() != dest or dest.is_symlink():
        raise IntegrityError("Drive source destination is a symbolic link.")
    if dest.exists() and not dest.is_file():
        raise IntegrityError("Drive source destination is not a regular file.")
    if (dest.is_file() and dest.stat().st_size == entry["size"]
            and sha256_file(dest) == entry["sha256"]):
        return False

    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".futodds-restore-", dir=dest.parent) as temp:
        candidate = Path(temp) / "download.tmp"
        returned = Path(transport.download(remote, candidate))
        if (returned != candidate or candidate.is_symlink() or not candidate.is_file()
                or candidate.stat().st_size != entry["size"]):
            raise IntegrityError("Restored file path or size does not match the Drive listing.")
        verify_restore(candidate, entry["sha256"])
        with candidate.open("rb") as stream:
            os.fsync(stream.fileno())
        os.replace(candidate, dest)
        if os.name == "posix":
            fd = os.open(dest.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    return True


def diff_manifest(previous: dict[str, Any] | None, current: dict[str, Any]) -> dict[str, list[str]]:
    """Classify paths as added, removed, changed or unchanged."""
    prev_files = (previous or {}).get("files") or {}
    curr_files = (current or {}).get("files") or {}
    prev_keys = set(prev_files)
    curr_keys = set(curr_files)
    added = sorted(curr_keys - prev_keys)
    removed = sorted(prev_keys - curr_keys)
    changed: list[str] = []
    unchanged: list[str] = []
    for key in sorted(prev_keys & curr_keys):
        prev_sha = (prev_files[key] or {}).get("sha256")
        curr_sha = (curr_files[key] or {}).get("sha256")
        if prev_sha and curr_sha and prev_sha != curr_sha:
            changed.append(key)
        elif (prev_files[key] or {}).get("size") != (curr_files[key] or {}).get("size") and not (prev_sha and curr_sha):
            changed.append(key)
        else:
            unchanged.append(key)
    return {"added": added, "removed": removed, "changed": changed, "unchanged": unchanged}


def load_manifest(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    return read_json(path)


def save_manifest(path: Path, manifest: dict[str, Any]) -> Path:
    return atomic_write_json(path, manifest)


def verify_restore(local: Path, expected_sha256: str) -> str:
    """Fail-closed bit-exact SHA-256 check of a restored artefact."""
    if not Path(local).is_file():
        raise IntegrityError(f"Restore verification failed: {local} is missing.")
    actual = sha256_file(local)
    if actual.lower() != expected_sha256.lower():
        raise IntegrityError(
            f"SHA-256 restore mismatch for {local}: expected {expected_sha256}, got {actual}."
        )
    return actual


def list_source_files(
    transport: DriveTransport,
    folder: str = "",
    *,
    exclude_prefixes: tuple[str, ...] = DEFAULT_SYNC_EXCLUDES,
) -> list[RemoteFile]:
    """List remote files, ignoring orchestrator publish destinations."""
    files = []
    for item in transport.list_files(folder):
        rel = item.path.replace("\\", "/")
        if any(rel == pref.rstrip("/") or rel.startswith(pref) for pref in exclude_prefixes):
            continue
        files.append(item)
    return files
