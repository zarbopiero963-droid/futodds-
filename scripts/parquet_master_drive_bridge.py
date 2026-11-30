#!/usr/bin/env python3
"""Versioned Drive connector-bridge fulfiller (protocol parquet-master-drive-bridge/2.0.0).

Reproducible from GitHub + Google Drive alone. See
docs/PARQUET_MASTER_DRIVE_BRIDGE.md.

Modes:
  connector  – print / queue pending ops for a host agent that already has
               an authenticated Drive connector. Never stores credentials.
  google-api – fulfill with the official Drive API v3 when
               GOOGLE_APPLICATION_CREDENTIALS or FUTODDS_DRIVE_CREDENTIALS_PATH
               is set (real If-Match).

Refuses writes into official Codex reserved folders unless
--allow-codex-writes is passed (default: deny).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

PROTOCOL_VERSION = "parquet-master-drive-bridge/2.0.0"

# Mirrored from futodds.parquet_master.config so this script can be copied
# on its own; keep in sync.
CODEX_RESERVED_FOLDER_IDS = frozenset(
    {
        "1YY48NyTQhXCWFpwNHZ8U3VsDfCzNvFKV",
        "19iKUW-bLjDar09JNoyhOht0BS_mzcx2X",
        "1NTC4t1tBHVl7zju91gj5fSCB9ZLM6PiF",
        "1hGLDz7Fd7oF7CGq9Cti3lyKb_3A-HZjH",
        "1oqSRTlfdgwfTgi-VYN7DaeJcNoerN3Ic",
        "10fUWKHboTXdYJHFYo9Hi3skF8tbtNXY3",
    }
)
WRITE_OPS = frozenset({"mkdir", "upload", "create_exclusive", "update_if_match"})


def weak_etag(meta: dict) -> str:
    mtime = meta.get("modifiedTime") or meta.get("modified_time") or ""
    size = meta.get("size") or 0
    md5 = meta.get("md5Checksum") or meta.get("md5") or ""
    official = meta.get("etag") or meta.get("headRevisionId")
    if official:
        return str(official)
    return f"mtime:{mtime}:size:{size}:md5:{md5}"


def remote_from_meta(meta: dict, *, parent_id: str | None = None) -> dict:
    parents = meta.get("parents") or []
    return {
        "file_id": meta.get("id") or meta.get("file_id"),
        "name": meta.get("name") or meta.get("title"),
        "size": int(meta.get("size") or meta.get("fileSize") or 0),
        "md5": meta.get("md5Checksum") or meta.get("md5"),
        "mime_type": meta.get("mimeType") or meta.get("mime_type") or "application/octet-stream",
        "parent_id": parent_id or (parents[0] if parents else None),
        "trashed": bool(meta.get("trashed") or False),
        "etag": weak_etag(meta),
        "created_time": meta.get("createdTime") or meta.get("created_time"),
        "head_revision_id": meta.get("headRevisionId") or meta.get("head_revision_id"),
        "modified_time": meta.get("modifiedTime") or meta.get("modified_time"),
    }


def write_response(spool: Path, req_id: str, result=None, *, ok: bool = True, error=None, error_code=None) -> None:
    path = spool / "responses" / f"{req_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"id": req_id, "ok": ok, "result": result, "error": error}
    if error_code:
        payload["error_code"] = error_code
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, default=str), encoding="utf-8")
    tmp.replace(path)


def pending_requests(spool: Path) -> list[Path]:
    resps = {p.stem for p in (spool / "responses").glob("*.json")}
    reqs = sorted((spool / "requests").glob("*.json"), key=lambda p: p.stat().st_mtime)
    return [p for p in reqs if p.stem not in resps]


def is_codex_write(op: str, args: dict, parent_of: dict | None = None) -> bool:
    if op not in WRITE_OPS:
        return False
    candidates = [args.get("parent_id"), args.get("folder_id")]
    if parent_of:
        candidates.append(parent_of.get("parent_id"))
        parents = parent_of.get("parents") or []
        candidates.extend(parents)
    return any(c in CODEX_RESERVED_FOLDER_IDS for c in candidates if c)


class GoogleApiFulfiller:
    """Official Drive API v3 fulfiller with real If-Match."""

    def __init__(self) -> None:
        creds_path = os.environ.get("FUTODDS_DRIVE_CREDENTIALS_PATH") or os.environ.get(
            "GOOGLE_APPLICATION_CREDENTIALS"
        )
        if not creds_path or not Path(creds_path).is_file():
            raise SystemExit("google-api mode requires GOOGLE_APPLICATION_CREDENTIALS or FUTODDS_DRIVE_CREDENTIALS_PATH")
        from google.oauth2 import service_account
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
        import google.oauth2.credentials

        self._MediaFileUpload = MediaFileUpload
        self._MediaIoBaseDownload = MediaIoBaseDownload
        data = json.loads(Path(creds_path).read_text(encoding="utf-8"))
        scopes = ["https://www.googleapis.com/auth/drive"]
        if data.get("type") == "service_account":
            creds = service_account.Credentials.from_service_account_file(creds_path, scopes=scopes)
        else:
            creds = google.oauth2.credentials.Credentials.from_authorized_user_file(creds_path, scopes=scopes)
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
        self.svc = build("drive", "v3", credentials=creds, cache_discovery=False)
        self.fields = "id,name,size,md5Checksum,mimeType,parents,trashed,etag,createdTime,modifiedTime,headRevisionId"

    def list_children(self, folder_id: str) -> list[dict]:
        out, token = [], None
        q = f"'{folder_id}' in parents and trashed=false"
        while True:
            resp = self.svc.files().list(
                q=q, pageToken=token, pageSize=200,
                fields=f"nextPageToken, files({self.fields})",
                supportsAllDrives=True, includeItemsFromAllDrives=True,
            ).execute()
            out.extend(remote_from_meta(f, parent_id=folder_id) for f in resp.get("files") or [])
            token = resp.get("nextPageToken")
            if not token:
                break
        return out

    def get(self, file_id: str) -> dict:
        meta = self.svc.files().get(fileId=file_id, fields=self.fields, supportsAllDrives=True).execute()
        return remote_from_meta(meta)

    def mkdir(self, parent_id: str, name: str) -> dict:
        existing = [c for c in self.list_children(parent_id) if c["name"] == name and "folder" in (c["mime_type"] or "")]
        if existing:
            return existing[0]
        meta = self.svc.files().create(
            body={"name": name, "mimeType": "application/vnd.google-apps.folder", "parents": [parent_id]},
            fields=self.fields, supportsAllDrives=True,
        ).execute()
        return remote_from_meta(meta, parent_id=parent_id)

    def upload(self, local: str, parent_id: str, name: str, file_id: str | None = None) -> dict:
        media = self._MediaFileUpload(local, mimetype="application/octet-stream", resumable=True)
        if file_id:
            meta = self.svc.files().update(fileId=file_id, media_body=media, fields=self.fields, supportsAllDrives=True).execute()
            return remote_from_meta(meta, parent_id=parent_id)
        meta = self.svc.files().create(
            body={"name": name, "parents": [parent_id]}, media_body=media,
            fields=self.fields, supportsAllDrives=True,
        ).execute()
        return remote_from_meta(meta, parent_id=parent_id)

    def download(self, file_id: str, dest: str) -> str:
        Path(dest).parent.mkdir(parents=True, exist_ok=True)
        request = self.svc.files().get_media(fileId=file_id, supportsAllDrives=True)
        with open(dest, "wb") as fh:
            downloader = self._MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()
        return dest

    def create_exclusive(self, local: str, parent_id: str, name: str) -> dict:
        existing = [c for c in self.list_children(parent_id) if c["name"] == name]
        if existing:
            raise FileExistsError(f"{name} already exists as {existing[0]['file_id']}")
        return self.upload(local, parent_id, name)

    def update_if_match(self, local: str, file_id: str, etag: str) -> dict:
        media = self._MediaFileUpload(local, mimetype="application/octet-stream", resumable=True)
        request = self.svc.files().update(fileId=file_id, media_body=media, fields=self.fields, supportsAllDrives=True)
        request.headers["If-Match"] = etag
        try:
            meta = request.execute()
        except Exception as exc:  # HttpError 412
            if "412" in str(exc) or "Precondition" in str(exc) or "conditionNotMet" in str(exc):
                raise Precondition(str(exc)) from exc
            raise
        return remote_from_meta(meta)


class Precondition(Exception):
    pass


def fulfill_google_api(fulfiller: GoogleApiFulfiller, op: str, args: dict):
    if op == "list_children":
        return fulfiller.list_children(args["folder_id"])
    if op == "get":
        return fulfiller.get(args["file_id"])
    if op == "mkdir":
        return fulfiller.mkdir(args["parent_id"], args["name"])
    if op == "upload":
        return fulfiller.upload(args["local"], args["parent_id"], args["name"], args.get("file_id"))
    if op == "download":
        return fulfiller.download(args["file_id"], args["dest"])
    if op == "create_exclusive":
        return fulfiller.create_exclusive(args["local"], args["parent_id"], args["name"])
    if op == "update_if_match":
        return fulfiller.update_if_match(args["local"], args["file_id"], args["etag"])
    raise ValueError(f"unknown op {op}")


def connector_manual_record(spool: Path, data: dict) -> Path:
    """Write a needs-manual record the host agent can execute via Drive MCP."""
    flag = spool / "needs-manual.json"
    flag.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
    pending_dir = spool / "pending_manual"
    pending_dir.mkdir(parents=True, exist_ok=True)
    rec = pending_dir / f"{data['id']}.json"
    rec.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
    return rec


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=f"Drive bridge fulfiller ({PROTOCOL_VERSION})")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("fulfill", help="Watch the spool and fulfill requests")
    s.add_argument("--spool", default=os.environ.get("FUTODDS_DRIVE_BRIDGE_DIR") or "./bridge-spool")
    s.add_argument("--mode", choices=("connector", "google-api"), default="connector")
    s.add_argument("--allow-codex-writes", action="store_true", default=False)
    s.add_argument("--once", action="store_true", help="Process currently pending requests and exit")
    s.add_argument("--poll", type=float, default=0.2)
    args = p.parse_args(argv)

    spool = Path(args.spool)
    (spool / "requests").mkdir(parents=True, exist_ok=True)
    (spool / "responses").mkdir(parents=True, exist_ok=True)
    (spool / "tmp").mkdir(parents=True, exist_ok=True)
    log = spool / "bridge.log"
    fulfiller = GoogleApiFulfiller() if args.mode == "google-api" else None

    def handle(data: dict) -> bool:
        op, a, rid = data.get("op"), data.get("args") or {}, data["id"]
        if is_codex_write(op, a) and not args.allow_codex_writes:
            write_response(spool, rid, ok=False, error=f"refusing write op {op} into a reserved Codex folder")
            return True
        if args.mode == "google-api":
            try:
                result = fulfill_google_api(fulfiller, op, a)
                write_response(spool, rid, result)
                return True
            except FileExistsError as exc:
                write_response(spool, rid, ok=False, error=str(exc))
                return True
            except Precondition as exc:
                write_response(spool, rid, ok=False, error=str(exc), error_code="precondition_failed")
                return True
            except Exception as exc:
                write_response(spool, rid, ok=False, error=str(exc))
                return True
        # connector mode: leave a machine-readable manual record
        connector_manual_record(spool, data)
        return False

    processed = 0
    while True:
        for path in pending_requests(spool):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            ok = handle(data)
            line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {'OK' if ok else 'MANUAL'} {data.get('op')} {data.get('id')}\n"
            with log.open("a", encoding="utf-8") as fh:
                fh.write(line)
            sys.stdout.write(line)
            sys.stdout.flush()
            processed += 1
        if args.once:
            break
        time.sleep(args.poll)
    return 0


if __name__ == "__main__":
    sys.exit(main())
