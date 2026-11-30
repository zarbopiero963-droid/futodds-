"""Production Google Drive store for the Parquet MASTER pipeline.

``LocalDirStore`` remains available for unit tests only. The production CLI
constructs a ``GoogleDriveStore`` (official Drive API v3 when credentials are
present, or the authenticated host connector bridge). It never silently falls
back to a local directory.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import threading
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from futodds.parquet_master.config import CODEX_RESERVED_FOLDER_IDS
from futodds.parquet_master.errors import DriveError, FenceError, IsolatedModeError, PreconditionFailed, RestoreMismatchError
from futodds.parquet_master.hashutil import sha256_file

def datetime_utc(ts: float) -> str:
    from datetime import datetime, timezone
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


SCOPES = ("https://www.googleapis.com/auth/drive",)
CREDENTIAL_ENV_VARS = ("GOOGLE_APPLICATION_CREDENTIALS", "FUTODDS_DRIVE_CREDENTIALS_PATH")
BRIDGE_ENV = "FUTODDS_DRIVE_BRIDGE_DIR"


def _md5_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.md5()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


@dataclass
class RemoteObject:
    file_id: str
    name: str
    size: int = 0
    md5: str | None = None
    mime_type: str = "application/octet-stream"
    parent_id: str | None = None
    trashed: bool = False
    etag: str | None = None
    created_time: str | None = None
    head_revision_id: str | None = None
    modified_time: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "file_id": self.file_id,
            "name": self.name,
            "size": self.size,
            "md5": self.md5,
            "mime_type": self.mime_type,
            "parent_id": self.parent_id,
            "trashed": self.trashed,
            "etag": self.etag,
            "created_time": self.created_time,
            "head_revision_id": self.head_revision_id,
            "modified_time": self.modified_time,
        }


class DriveBackend(Protocol):
    """Low-level Drive operations used by ``GoogleDriveStore``."""

    def list_children(self, folder_id: str) -> list[RemoteObject]: ...
    def get(self, file_id: str) -> RemoteObject: ...
    def mkdir(self, parent_id: str, name: str) -> RemoteObject: ...
    def upload(self, local: Path, parent_id: str, name: str, *, file_id: str | None = None) -> RemoteObject: ...
    def download(self, file_id: str, dest: Path) -> Path: ...
    def read_bytes(self, file_id: str) -> bytes: ...
    def create_exclusive(self, local: Path, parent_id: str, name: str) -> RemoteObject: ...
    def update_if_match(self, local: Path, file_id: str, etag: str) -> RemoteObject: ...


class InMemoryDriveBackend:
    """Simulated Drive used by unit / HARD tests (duplicate files, read-back)."""

    def __init__(self, root_id: str = "root") -> None:
        self.root_id = root_id
        self._files: dict[str, dict[str, Any]] = {}
        self._data: dict[str, bytes] = {}
        self._rev: dict[str, int] = {}
        self._created: dict[str, str] = {}
        self._modified: dict[str, str] = {}
        self._clock = 0
        self._lock = threading.Lock()
        # Optional hook to inject a race (second writer) during upload.
        self.race_hook: Any = None

    def _new_id(self) -> str:
        return "mem_" + uuid.uuid4().hex[:16]

    def _stamp(self) -> str:
        self._clock += 1
        # Monotonic fake RFC3339 so concurrent creates have a total order.
        return f"1970-01-01T00:00:00.{self._clock:09d}Z"

    def _etag(self, file_id: str) -> str:
        body = self._data.get(file_id, b"")
        return f"rev-{self._rev.get(file_id, 0)}-{hashlib.md5(body).hexdigest()[:12]}"

    def list_children(self, folder_id: str) -> list[RemoteObject]:
        out = []
        for fid, meta in self._files.items():
            if meta["parent_id"] == folder_id and not meta.get("trashed"):
                out.append(self.get(fid))
        return out

    def get(self, file_id: str) -> RemoteObject:
        if file_id not in self._files:
            raise DriveError(f"Drive file not found: {file_id}")
        m = self._files[file_id]
        return RemoteObject(
            file_id=file_id,
            name=m["name"],
            size=len(self._data.get(file_id, b"")),
            md5=hashlib.md5(self._data.get(file_id, b"")).hexdigest(),
            mime_type=m.get("mime_type", "application/octet-stream"),
            parent_id=m.get("parent_id"),
            trashed=bool(m.get("trashed")),
            etag=self._etag(file_id),
            created_time=self._created.get(file_id),
            head_revision_id=str(self._rev.get(file_id, 0)),
            modified_time=self._modified.get(file_id) or self._created.get(file_id),
        )

    def mkdir(self, parent_id: str, name: str) -> RemoteObject:
        with self._lock:
            for child in self.list_children(parent_id):
                if child.name == name and child.mime_type == "application/vnd.google-apps.folder":
                    return child
            fid = self._new_id()
            self._files[fid] = {
                "name": name,
                "parent_id": parent_id,
                "mime_type": "application/vnd.google-apps.folder",
            }
            self._data[fid] = b""
            self._rev[fid] = 1
            self._created[fid] = self._stamp()
            self._modified[fid] = self._created[fid]
            return self.get(fid)

    def upload(self, local: Path, parent_id: str, name: str, *, file_id: str | None = None) -> RemoteObject:
        data = Path(local).read_bytes()
        with self._lock:
            if self.race_hook is not None:
                self.race_hook(self, parent_id, name)
            if file_id is None:
                file_id = self._new_id()
                self._created[file_id] = self._stamp()
                self._rev[file_id] = 1
            else:
                self._rev[file_id] = self._rev.get(file_id, 0) + 1
                self._created.setdefault(file_id, self._stamp())
                self._modified[file_id] = self._stamp()
            self._files[file_id] = {
                "name": name,
                "parent_id": parent_id,
                "mime_type": "application/octet-stream",
            }
            self._data[file_id] = data
            return self.get(file_id)

    def create_exclusive(self, local: Path, parent_id: str, name: str) -> RemoteObject:
        """Create a new named object or fail if the name already exists in the folder.

        This is the linearizable primitive used for acquire tickets and for the
        first write of MASTER_LOCK.json. It never updates an existing id and
        never creates a second file with the same name.
        """
        data = Path(local).read_bytes()
        with self._lock:
            for child in self.list_children(parent_id):
                if child.name == name and not child.trashed:
                    raise DriveError(f"create_exclusive refused: {name!r} already exists as {child.file_id}")
            file_id = self._new_id()
            self._files[file_id] = {
                "name": name,
                "parent_id": parent_id,
                "mime_type": "application/octet-stream",
            }
            self._data[file_id] = data
            self._rev[file_id] = 1
            self._created[file_id] = self._stamp()
            self._modified[file_id] = self._created[file_id]
            return self.get(file_id)

    def update_if_match(self, local: Path, file_id: str, etag: str) -> RemoteObject:
        """Overwrite only when the caller's etag is still current (If-Match)."""
        data = Path(local).read_bytes()
        with self._lock:
            if file_id not in self._files:
                raise DriveError(f"Drive file not found: {file_id}")
            current = self._etag(file_id)
            if current != etag:
                raise PreconditionFailed(
                    f"If-Match failed for {file_id}: given {etag!r} current {current!r}"
                )
            meta = self._files[file_id]
            self._data[file_id] = data
            self._rev[file_id] = self._rev.get(file_id, 0) + 1
            self._modified[file_id] = self._stamp()
            self._files[file_id] = dict(meta)
            return self.get(file_id)

    def download(self, file_id: str, dest: Path) -> Path:
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(self.read_bytes(file_id))
        return dest

    def read_bytes(self, file_id: str) -> bytes:
        if file_id not in self._data:
            raise DriveError(f"Drive file not found: {file_id}")
        return self._data[file_id]


class LocalDirBackend:
    """Filesystem backend used only by unit tests (not production CLI)."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._id_path = self.root / ".ids.json"
        self._ids: dict[str, str] = {}
        if self._id_path.exists():
            self._ids = json.loads(self._id_path.read_text(encoding="utf-8"))
        if "root" not in self._ids:
            self._ids["root"] = str(self.root)
            self._persist_ids()

    def _persist_ids(self) -> None:
        self._id_path.write_text(json.dumps(self._ids), encoding="utf-8")

    def _path(self, file_id: str) -> Path:
        if file_id not in self._ids:
            raise DriveError(f"unknown file id {file_id}")
        return Path(self._ids[file_id])

    def list_children(self, folder_id: str) -> list[RemoteObject]:
        base = self._path(folder_id)
        out = []
        if not base.is_dir():
            return out
        for p in sorted(base.iterdir()):
            if p.name.startswith("."):
                continue
            fid = None
            for k, v in self._ids.items():
                if Path(v) == p:
                    fid = k
                    break
            if fid is None:
                fid = "loc_" + uuid.uuid4().hex[:12]
                self._ids[fid] = str(p)
                self._persist_ids()
            mime = "application/vnd.google-apps.folder" if p.is_dir() else "application/octet-stream"
            md5 = None if p.is_dir() else _md5_file(p)
            out.append(RemoteObject(fid, p.name, p.stat().st_size if p.is_file() else 0, md5, mime, folder_id))
        return out

    def _etag_for(self, path: Path) -> str:
        st = path.stat()
        digest = "dir" if path.is_dir() else _md5_file(path)
        return f"loc-{st.st_mtime_ns}-{st.st_size}-{digest}"

    def get(self, file_id: str) -> RemoteObject:
        pth = self._path(file_id)
        mime = "application/vnd.google-apps.folder" if pth.is_dir() else "application/octet-stream"
        parent = None
        for k, v in self._ids.items():
            if Path(v) == pth.parent:
                parent = k
                break
        created = datetime_utc(pth.stat().st_ctime) if pth.exists() else None
        return RemoteObject(
            file_id, pth.name, pth.stat().st_size if pth.is_file() else 0,
            None if pth.is_dir() else _md5_file(pth), mime, parent,
            etag=self._etag_for(pth) if pth.exists() else None,
            created_time=created,
            head_revision_id=self._etag_for(pth) if pth.exists() else None,
            modified_time=datetime_utc(pth.stat().st_mtime) if pth.exists() else None,
        )

    def mkdir(self, parent_id: str, name: str) -> RemoteObject:
        dest = self._path(parent_id) / name
        dest.mkdir(parents=True, exist_ok=True)
        fid = "loc_" + uuid.uuid4().hex[:12]
        self._ids[fid] = str(dest)
        self._persist_ids()
        return self.get(fid)

    def upload(self, local: Path, parent_id: str, name: str, *, file_id: str | None = None) -> RemoteObject:
        dest = self._path(parent_id) / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(local, dest)
        if file_id is None:
            file_id = "loc_" + uuid.uuid4().hex[:12]
        self._ids[file_id] = str(dest)
        self._persist_ids()
        return self.get(file_id)

    def create_exclusive(self, local: Path, parent_id: str, name: str) -> RemoteObject:
        dest = self._path(parent_id) / name
        if dest.exists():
            raise DriveError(f"create_exclusive refused: {name!r} already exists at {dest}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
        fd = os.open(dest, flags, 0o644)
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(Path(local).read_bytes())
        except Exception:
            dest.unlink(missing_ok=True)
            raise
        file_id = "loc_" + uuid.uuid4().hex[:12]
        self._ids[file_id] = str(dest)
        self._persist_ids()
        return self.get(file_id)

    def update_if_match(self, local: Path, file_id: str, etag: str) -> RemoteObject:
        dest = self._path(file_id)
        if not dest.exists():
            raise DriveError(f"Drive file not found: {file_id}")
        current = self._etag_for(dest)
        if current != etag:
            raise PreconditionFailed(
                f"If-Match failed for {file_id}: given {etag!r} current {current!r}"
            )
        shutil.copy2(local, dest)
        return self.get(file_id)

    def download(self, file_id: str, dest: Path) -> Path:
        src = self._path(file_id)
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        return dest

    def read_bytes(self, file_id: str) -> bytes:
        return self._path(file_id).read_bytes()


class GoogleApiBackend:
    """Official Google Drive API v3 client (resumable upload, MD5, list, mkdir).

    Credentials are loaded only from ``GOOGLE_APPLICATION_CREDENTIALS`` or
    ``FUTODDS_DRIVE_CREDENTIALS_PATH``. No secrets are hardcoded.
    """

    def __init__(self, credentials_path: str | Path, *, service: Any = None) -> None:
        self.credentials_path = Path(credentials_path)
        self._service = service
        if service is None and not self.credentials_path.is_file():
            raise DriveError(
                f"Google Drive credentials file not found at {self.credentials_path}. "
                "Set GOOGLE_APPLICATION_CREDENTIALS or FUTODDS_DRIVE_CREDENTIALS_PATH."
            )

    def _svc(self) -> Any:
        if self._service is not None:
            return self._service
        try:
            from google.oauth2 import service_account
            from googleapiclient.discovery import build
        except ImportError as exc:
            raise DriveError(
                "google-api-python-client and google-auth are required for the "
                "official Drive API backend. Install the 'drive' extra."
            ) from exc
        creds = service_account.Credentials.from_service_account_file(
            str(self.credentials_path), scopes=SCOPES
        )
        self._service = build("drive", "v3", credentials=creds, cache_discovery=False)
        return self._service

    def list_children(self, folder_id: str) -> list[RemoteObject]:
        svc = self._svc()
        out: list[RemoteObject] = []
        token = None
        q = f"'{folder_id}' in parents and trashed=false"
        while True:
            resp = svc.files().list(
                q=q,
                pageToken=token,
                pageSize=200,
                fields="nextPageToken, files(id,name,size,md5Checksum,mimeType,parents,trashed,etag,createdTime,modifiedTime,headRevisionId)",
                supportsAllDrives=True,
                includeItemsFromAllDrives=True,
            ).execute()
            for f in resp.get("files") or []:
                out.append(self._obj(f, default_parent=folder_id))
            token = resp.get("nextPageToken")
            if not token:
                break
        return out

    def get(self, file_id: str) -> RemoteObject:
        f = self._svc().files().get(
            fileId=file_id,
            fields="id,name,size,md5Checksum,mimeType,parents,trashed,etag,createdTime,modifiedTime,headRevisionId",
            supportsAllDrives=True,
        ).execute()
        return self._obj(f)

    def mkdir(self, parent_id: str, name: str) -> RemoteObject:
        for child in self.list_children(parent_id):
            if child.name == name and "folder" in (child.mime_type or ""):
                return child
        body = {
            "name": name,
            "mimeType": "application/vnd.google-apps.folder",
            "parents": [parent_id],
        }
        f = self._svc().files().create(
            body=body, fields="id,name,size,md5Checksum,mimeType,parents,trashed,etag,createdTime,modifiedTime,headRevisionId", supportsAllDrives=True
        ).execute()
        return self._obj(f, default_parent=parent_id)

    def upload(self, local: Path, parent_id: str, name: str, *, file_id: str | None = None) -> RemoteObject:
        try:
            from googleapiclient.http import MediaFileUpload
        except ImportError as exc:
            raise DriveError("google-api-python-client is required for resumable upload") from exc
        local = Path(local)
        media = MediaFileUpload(str(local), mimetype="application/octet-stream", resumable=True, chunksize=8 * 1024 * 1024)
        svc = self._svc()
        if file_id:
            request = svc.files().update(
                fileId=file_id,
                media_body=media,
                fields="id,name,size,md5Checksum,mimeType,parents,trashed,etag,createdTime,modifiedTime,headRevisionId",
                supportsAllDrives=True,
            )
        else:
            body = {"name": name, "parents": [parent_id]}
            request = svc.files().create(
                body=body,
                media_body=media,
                fields="id,name,size,md5Checksum,mimeType,parents,trashed,etag,createdTime,modifiedTime,headRevisionId",
                supportsAllDrives=True,
            )
        response = None
        while response is None:
            _, response = request.next_chunk()
        return self._obj(response, default_parent=parent_id)

    def download(self, file_id: str, dest: Path) -> Path:
        try:
            from googleapiclient.http import MediaIoBaseDownload
        except ImportError as exc:
            raise DriveError("google-api-python-client is required for Drive download") from exc
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        request = self._svc().files().get_media(fileId=file_id, supportsAllDrives=True)
        with dest.open("wb") as fh:
            downloader = MediaIoBaseDownload(fh, request, chunksize=8 * 1024 * 1024)
            done = False
            while not done:
                _, done = downloader.next_chunk()
        return dest

    def read_bytes(self, file_id: str) -> bytes:
        import io
        try:
            from googleapiclient.http import MediaIoBaseDownload
        except ImportError as exc:
            raise DriveError("google-api-python-client is required") from exc
        buf = io.BytesIO()
        request = self._svc().files().get_media(fileId=file_id, supportsAllDrives=True)
        downloader = MediaIoBaseDownload(buf, request, chunksize=8 * 1024 * 1024)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        return buf.getvalue()

    @staticmethod
    def _obj(f: dict[str, Any], default_parent: str | None = None) -> RemoteObject:
        parents = f.get("parents") or []
        return RemoteObject(
            file_id=f["id"],
            name=f.get("name") or "",
            size=int(f.get("size") or 0),
            md5=f.get("md5Checksum"),
            mime_type=f.get("mimeType") or "application/octet-stream",
            parent_id=parents[0] if parents else default_parent,
            trashed=bool(f.get("trashed")),
            etag=f.get("etag"),
            created_time=f.get("createdTime"),
            head_revision_id=f.get("headRevisionId"),
            modified_time=f.get("modifiedTime"),
        )

    def create_exclusive(self, local: Path, parent_id: str, name: str) -> RemoteObject:
        """files.create of a unique name. Fails closed if the name already exists."""
        existing = [c for c in self.list_children(parent_id) if c.name == name and not c.trashed]
        if existing:
            raise DriveError(f"create_exclusive refused: {name!r} already exists as {existing[0].file_id}")
        return self.upload(local, parent_id, name, file_id=None)

    def update_if_match(self, local: Path, file_id: str, etag: str) -> RemoteObject:
        """files.update with HTTP If-Match: 412 is PreconditionFailed."""
        try:
            from googleapiclient.http import MediaFileUpload
            from googleapiclient.errors import HttpError
        except ImportError as exc:
            raise DriveError("google-api-python-client is required for If-Match update") from exc
        local = Path(local)
        media = MediaFileUpload(str(local), mimetype="application/octet-stream", resumable=True, chunksize=8 * 1024 * 1024)
        request = self._svc().files().update(
            fileId=file_id,
            media_body=media,
            fields="id,name,size,md5Checksum,mimeType,parents,trashed,etag,createdTime,modifiedTime,headRevisionId",
            supportsAllDrives=True,
        )
        request.headers["If-Match"] = etag
        try:
            response = None
            while response is None:
                _, response = request.next_chunk()
        except HttpError as exc:
            if int(getattr(exc, "status_code", 0) or getattr(exc, "resp", {}).status or 0) == 412:
                raise PreconditionFailed(f"If-Match failed for {file_id}: {etag!r}") from exc
            # googleapiclient HttpError uses resp.status
            status = None
            try:
                status = int(exc.resp.status)
            except Exception:
                status = None
            if status == 412:
                raise PreconditionFailed(f"If-Match failed for {file_id}: {etag!r}") from exc
            raise DriveError(f"Drive update_if_match failed: {exc}") from exc
        return self._obj(response)


class ConnectorBridgeBackend:
    """Host-connector backend: the already-authenticated Cursor/Grok Drive account.

    The production process writes a JSON request into ``FUTODDS_DRIVE_BRIDGE_DIR``
    and waits for a matching response. The host agent fulfills the request with
    the same verified UploadFile / DownloadFile / list_folder / create_folder
    connector already used on this box. No credentials are stored in git.
    """

    def __init__(self, spool: str | Path, *, timeout_sec: float = 900.0) -> None:
        self.spool = Path(spool)
        (self.spool / "requests").mkdir(parents=True, exist_ok=True)
        (self.spool / "responses").mkdir(parents=True, exist_ok=True)
        self.timeout_sec = float(timeout_sec)

    def _call(self, op: str, **kwargs: Any) -> Any:
        req_id = uuid.uuid4().hex
        req_path = self.spool / "requests" / f"{req_id}.json"
        resp_path = self.spool / "responses" / f"{req_id}.json"
        payload = {"id": req_id, "op": op, "args": kwargs}
        tmp = req_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, default=str), encoding="utf-8")
        os.replace(tmp, req_path)
        deadline = time.time() + self.timeout_sec
        while time.time() < deadline:
            if resp_path.exists():
                try:
                    data = json.loads(resp_path.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    time.sleep(0.05)
                    continue
                if not data.get("ok"):
                    err = str(data.get("error") or "")
                    if data.get("error_code") == "precondition_failed" or "If-Match" in err or "412" in err:
                        raise PreconditionFailed(f"connector bridge {op} failed: {err}")
                    raise DriveError(f"connector bridge {op} failed: {err}")
                return data.get("result")
            time.sleep(0.1)
        raise DriveError(f"connector bridge timed out waiting for {op} ({req_id})")

    def list_children(self, folder_id: str) -> list[RemoteObject]:
        raw = self._call("list_children", folder_id=folder_id) or []
        return [RemoteObject(**item) if not isinstance(item, RemoteObject) else item for item in raw]

    def get(self, file_id: str) -> RemoteObject:
        raw = self._call("get", file_id=file_id)
        return raw if isinstance(raw, RemoteObject) else RemoteObject(**raw)

    def mkdir(self, parent_id: str, name: str) -> RemoteObject:
        raw = self._call("mkdir", parent_id=parent_id, name=name)
        return raw if isinstance(raw, RemoteObject) else RemoteObject(**raw)

    def upload(self, local: Path, parent_id: str, name: str, *, file_id: str | None = None) -> RemoteObject:
        raw = self._call("upload", local=str(local), parent_id=parent_id, name=name, file_id=file_id)
        return raw if isinstance(raw, RemoteObject) else RemoteObject(**raw)

    def download(self, file_id: str, dest: Path) -> Path:
        self._call("download", file_id=file_id, dest=str(dest))
        return Path(dest)

    def read_bytes(self, file_id: str) -> bytes:
        dest = self.spool / "tmp" / f"{file_id}.bin"
        self.download(file_id, dest)
        return dest.read_bytes()

    def create_exclusive(self, local: Path, parent_id: str, name: str) -> RemoteObject:
        raw = self._call("create_exclusive", local=str(local), parent_id=parent_id, name=name)
        return raw if isinstance(raw, RemoteObject) else RemoteObject(**{k: v for k, v in raw.items() if k in RemoteObject.__dataclass_fields__})

    def update_if_match(self, local: Path, file_id: str, etag: str) -> RemoteObject:
        raw = self._call("update_if_match", local=str(local), file_id=file_id, etag=etag)
        return raw if isinstance(raw, RemoteObject) else RemoteObject(**{k: v for k, v in raw.items() if k in RemoteObject.__dataclass_fields__})


class GoogleDriveStore:
    """High-level production Drive store with SHA-256 restore and fencing helpers."""

    def __init__(
        self,
        backend: DriveBackend,
        *,
        root_folder_id: str,
        isolated: bool = True,
        authorize_codex: bool = False,
    ) -> None:
        self.backend = backend
        self.root_folder_id = root_folder_id
        self.isolated = isolated
        self.authorize_codex = authorize_codex
        self._guard_root()

    def _guard_root(self) -> None:
        if self.root_folder_id in CODEX_RESERVED_FOLDER_IDS and (self.isolated or not self.authorize_codex):
            raise IsolatedModeError(
                f"refusing to use Codex MASTER folder {self.root_folder_id} as a "
                "writable root. Pass --isolated-root-folder-id for isolated E2E, "
                "or --authorize-takeover only after an explicit owner authorization."
            )

    @classmethod
    def from_env(
        cls,
        root_folder_id: str,
        *,
        isolated: bool = True,
        authorize_codex: bool = False,
        service: Any = None,
    ) -> "GoogleDriveStore":
        bridge = os.environ.get(BRIDGE_ENV, "").strip()
        if bridge:
            backend: DriveBackend = ConnectorBridgeBackend(bridge)
            return cls(backend, root_folder_id=root_folder_id, isolated=isolated, authorize_codex=authorize_codex)
        cred_path = ""
        for var in CREDENTIAL_ENV_VARS:
            cred_path = os.environ.get(var, "").strip()
            if cred_path:
                break
        if not cred_path and service is None:
            raise DriveError(
                "GoogleDriveStore requires GOOGLE_APPLICATION_CREDENTIALS / "
                "FUTODDS_DRIVE_CREDENTIALS_PATH or FUTODDS_DRIVE_BRIDGE_DIR. "
                "Production CLI will not fall back to LocalDirStore."
            )
        backend = GoogleApiBackend(cred_path or "/dev/null", service=service)
        return cls(backend, root_folder_id=root_folder_id, isolated=isolated, authorize_codex=authorize_codex)

    def list_folder(self, folder_id: str | None = None) -> list[RemoteObject]:
        return self.backend.list_children(folder_id or self.root_folder_id)

    def list_by_name(self, name: str, folder_id: str | None = None) -> list[RemoteObject]:
        return [o for o in self.list_folder(folder_id) if o.name == name]

    def require_unique(self, name: str, folder_id: str | None = None) -> RemoteObject | None:
        matches = self.list_by_name(name, folder_id)
        if len(matches) > 1:
            ids = ", ".join(m.file_id for m in matches)
            raise DriveError(
                f"duplicate Drive file {name!r} in folder {folder_id or self.root_folder_id}: {ids}. "
                "Fail-closed: refusing to guess which replica is authoritative."
            )
        return matches[0] if matches else None

    def mkdir(self, name: str, parent_id: str | None = None) -> RemoteObject:
        return self.backend.mkdir(parent_id or self.root_folder_id, name)

    def upload(
        self,
        local: Path,
        name: str | None = None,
        folder_id: str | None = None,
        *,
        overwrite: bool = True,
    ) -> RemoteObject:
        local = Path(local)
        name = name or local.name
        folder_id = folder_id or self.root_folder_id
        existing = self.require_unique(name, folder_id)
        file_id = existing.file_id if (existing and overwrite) else None
        if existing and not overwrite:
            # A second create would produce a duplicate name. Fail closed.
            raise DriveError(f"refusing to create a second Drive file named {name!r}")
        uploaded = self.backend.upload(local, folder_id, name, file_id=file_id)
        # Post-write read-back: metadata must match the local bytes.
        readback = self.backend.get(uploaded.file_id)
        if readback.size and readback.size != local.stat().st_size:
            raise DriveError(
                f"Drive read-back size mismatch for {name}: remote={readback.size} local={local.stat().st_size}"
            )
        return readback

    def download(self, file_id: str, dest: Path) -> Path:
        return self.backend.download(file_id, dest)

    def read_text(self, file_id: str) -> str:
        return self.backend.read_bytes(file_id).decode("utf-8")

    def read_json(self, file_id: str) -> Any:
        return json.loads(self.read_text(file_id))

    def upload_json(self, payload: Any, name: str, folder_id: str | None = None) -> RemoteObject:
        # Must be under /workspace so the host connector UploadFile tool can send it.
        tmp_dir = Path(os.environ.get("FUTODDS_DRIVE_BRIDGE_DIR") or "/workspace") / "drive-json-tmp"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        tmp = tmp_dir / f"{name}.{uuid.uuid4().hex}.json"
        try:
            tmp.write_text(json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")
            return self.upload(tmp, name=name, folder_id=folder_id, overwrite=True)
        finally:
            if tmp.exists():
                tmp.unlink()


    def _stage_json(self, payload: Any, name: str) -> Path:
        tmp_dir = Path(os.environ.get("FUTODDS_DRIVE_BRIDGE_DIR") or "/workspace") / "drive-json-tmp"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        tmp = tmp_dir / f"{name}.{uuid.uuid4().hex}.json"
        tmp.write_text(json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")
        return tmp

    def create_exclusive_json(self, payload: Any, name: str, folder_id: str | None = None) -> RemoteObject:
        """Create-only write of a first-time named JSON object."""
        folder_id = folder_id or self.root_folder_id
        tmp = self._stage_json(payload, name)
        try:
            return self.backend.create_exclusive(tmp, folder_id, name)
        finally:
            if tmp.exists():
                tmp.unlink()

    def update_json_if_match(
        self, payload: Any, name: str, *, file_id: str, etag: str, folder_id: str | None = None
    ) -> RemoteObject:
        """Conditional overwrite: If-Match / etag must still be current."""
        tmp = self._stage_json(payload, name)
        try:
            return self.backend.update_if_match(tmp, file_id, etag)
        finally:
            if tmp.exists():
                tmp.unlink()

    def create_exclusive_file(self, local: Path, name: str, folder_id: str | None = None) -> RemoteObject:
        return self.backend.create_exclusive(Path(local), folder_id or self.root_folder_id, name)

    def commit_product_fence(self, folder_id: str, *, fencing_token: int, run_id: str) -> RemoteObject:
        """CAS a COMMIT_FENCE.json in the product folder so a stale owner cannot certify."""
        from datetime import datetime, timezone
        name = "COMMIT_FENCE.json"
        payload = {
            "fencing_token": int(fencing_token),
            "run_id": run_id,
            "committed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        existing = self.require_unique(name, folder_id)
        if existing:
            remote = self.read_json(existing.file_id)
            stored = remote.get("fencing_token")
            if stored is not None and int(stored) > int(fencing_token):
                raise FenceError(
                    f"stale owner cannot commit products: stored fencing_token {stored} > writer {fencing_token}"
                )
            if not existing.etag:
                raise FenceError("COMMIT_FENCE.json persist requires etag for If-Match CAS")
            return self.update_json_if_match(
                payload, name, file_id=existing.file_id, etag=existing.etag, folder_id=folder_id
            )
        return self.create_exclusive_json(payload, name, folder_id=folder_id)


    def upload_and_verify(self, local: Path, name: str | None = None, folder_id: str | None = None, restore_dir: Path | None = None) -> dict[str, Any]:
        local = Path(local)
        name = name or local.name
        uploaded = self.upload(local, name=name, folder_id=folder_id, overwrite=True)
        restore_dir = Path(restore_dir or (local.parent / "_restore"))
        restored = restore_dir / f"restore__{name}"
        self.download(uploaded.file_id, restored)
        expected = sha256_file(local)
        actual = sha256_file(restored)
        md5_local = _md5_file(local)
        ok = expected == actual
        evidence = {
            "name": name,
            "file_id": uploaded.file_id,
            "bytes": local.stat().st_size,
            "local_sha256": expected,
            "remote_sha256": actual,
            "local_md5": md5_local,
            "remote_md5": uploaded.md5,
            "DRIVE_RESTORE_PASS": ok,
            "pass": ok,
        }
        if not ok:
            raise RestoreMismatchError(
                f"SHA-256 restore mismatch for {name}: expected {expected}, got {actual}"
            )
        if uploaded.md5 and uploaded.md5 != md5_local:
            raise RestoreMismatchError(
                f"Drive md5Checksum mismatch for {name}: expected {md5_local}, got {uploaded.md5}"
            )
        return evidence

    def upload_and_verify_products(
        self,
        products: list[Path],
        folder_id: str | None = None,
        restore_dir: Path | None = None,
    ) -> dict[str, Any]:
        if not products:
            raise RestoreMismatchError("DRIVE_RESTORE_PASS requires at least one uploaded product")
        restore_dir = Path(restore_dir or Path("restore-products"))
        restore_dir.mkdir(parents=True, exist_ok=True)
        folder_id = folder_id or self.root_folder_id
        # One bridge request for the whole product set so a host agent can
        # upload and re-download in a single fulfillment turn.
        if isinstance(self.backend, ConnectorBridgeBackend):
            raw = self.backend._call(
                "upload_and_verify_products",
                products=[{"local": str(Path(p).resolve()), "name": Path(p).name} for p in products],
                folder_id=folder_id,
                restore_dir=str(restore_dir.resolve()),
            ) or []
            by_name = {item.get("name"): item for item in raw if isinstance(item, dict)}
            items = []
            for path in products:
                path = Path(path)
                name = path.name
                meta = by_name.get(name) or {}
                restored = restore_dir / f"restore__{name}"
                if not restored.exists():
                    raise RestoreMismatchError(
                        f"SHA-256 restore missing local download for {name} at {restored}"
                    )
                expected = sha256_file(path)
                actual = sha256_file(restored)
                ok = expected == actual
                evidence = {
                    "name": name,
                    "file_id": meta.get("file_id"),
                    "bytes": path.stat().st_size,
                    "local_sha256": expected,
                    "remote_sha256": actual,
                    "local_md5": _md5_file(path),
                    "remote_md5": meta.get("md5"),
                    "DRIVE_RESTORE_PASS": ok,
                    "pass": ok,
                }
                if not ok:
                    raise RestoreMismatchError(
                        f"SHA-256 restore mismatch for {name}: expected {expected}, got {actual}"
                    )
                items.append(evidence)
            return {
                "DRIVE_RESTORE_PASS": all(i["DRIVE_RESTORE_PASS"] for i in items),
                "products": items,
                "n_products": len(items),
            }
        items = []
        for path in products:
            items.append(self.upload_and_verify(path, folder_id=folder_id, restore_dir=restore_dir))
        return {
            "DRIVE_RESTORE_PASS": all(i["DRIVE_RESTORE_PASS"] for i in items),
            "products": items,
            "n_products": len(items),
        }
