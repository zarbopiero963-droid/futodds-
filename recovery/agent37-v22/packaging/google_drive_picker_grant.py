"""Create a dedicated Google Drive per-file grant via the Desktop Picker."""
from __future__ import annotations

import argparse
import base64
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys
import time
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

SCOPE = "https://www.googleapis.com/auth/drive.file"
AUTH_URI = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URI = "https://oauth2.googleapis.com/token"
CALLBACK_PATH = "/oauth2callback"
MAX_RESPONSE = 65536


def read_private(path: Path) -> dict:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as file:
        meta = os.fstat(file.fileno())
        if not stat.S_ISREG(meta.st_mode) or meta.st_uid != os.getuid() or meta.st_mode & 0o077:
            raise ValueError("private file required")
        data = file.read(MAX_RESPONSE + 1)
    if len(data) > MAX_RESPONSE:
        raise ValueError("oversized input")
    return json.loads(data)


def authorized_selection(profile):
    if type(profile) is not dict or set(profile) not in ({"file_ids"}, {"file_ids", "folder_id"}):
        raise ValueError("exact selection required")
    files = profile["file_ids"]
    if type(files) is not list:
        raise ValueError("exact selection required")
    folder = profile.get("folder_id")
    if "folder_id" in profile:
        if type(folder) is not str or len(files) != 2 or folder in files:
            raise ValueError("folder must be distinct from both control records")
        return files + [folder], True
    return files, False


def authorize_params(client, subject_files, redirect, state, verifier, *, allow_folder=False):
    if (client.get("token_uri") != TOKEN_URI or
            client.get("auth_uri") not in {AUTH_URI, "https://accounts.google.com/o/oauth2/auth"} or
            not re.fullmatch(r"[A-Za-z0-9._-]+\.apps\.googleusercontent\.com", client["client_id"])):
        raise ValueError("not a Google Desktop client")
    if (not isinstance(subject_files, list) or not 1 <= len(subject_files) <= 3 or
            any(not isinstance(item, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{10,128}", item)
                for item in subject_files) or len(set(subject_files)) != len(subject_files)):
        raise ValueError("exact file identifiers required")
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).decode().rstrip("=")
    params = dict(client_id=client["client_id"], response_type="code", scope=SCOPE,
                redirect_uri=redirect, access_type="offline", prompt="consent",
                trigger_onepick="true", allow_multiple="true", file_ids=",".join(subject_files),
                include_granted_scopes="false", state=state,
                code_challenge=challenge, code_challenge_method="S256")
    if allow_folder:
        if len(subject_files) != 3:
            raise ValueError("two exact control files and one exact folder required")
        params["allow_folder_selection"] = "true"
    return params


class PickerCallbackRejected(ValueError):
    """Fixed reason code only; never includes callback parameters."""

    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


def parse_callback(url, state, subject_files):
    try:
        parsed = urlsplit(url)
        if parsed.path != CALLBACK_PATH or parsed.netloc:
            raise PickerCallbackRejected("WRONG_PATH")
        args = parse_qs(parsed.query, max_num_fields=16, keep_blank_values=True)
    except PickerCallbackRejected:
        raise
    except ValueError:
        raise PickerCallbackRejected("INVALID_QUERY") from None
    if len(args.get("state", [])) != 1 or not args["state"][0]:
        raise PickerCallbackRejected("MISSING_STATE")
    if not secrets.compare_digest(args["state"][0].encode("utf-8"), state.encode("ascii")):
        raise PickerCallbackRejected("STATE_MISMATCH")
    if "error" in args:
        raise PickerCallbackRejected("PROVIDER_DECLINED")
    for field, reason in (("code", "CODE_NOT_CONFIRMED"),
                          ("picked_file_ids", "SELECTION_NOT_CONFIRMED"),
                          ("scope", "SCOPE_NOT_CONFIRMED")):
        if len(args.get(field, [])) != 1 or not args[field][0]:
            raise PickerCallbackRejected(reason)
    if args["scope"][0].split() != [SCOPE]:
        raise PickerCallbackRejected("SCOPE_MISMATCH")
    actual = args["picked_file_ids"][0].split(",")
    if len(actual) != len(subject_files) or set(actual) != set(subject_files):
        raise PickerCallbackRejected("SELECTION_MISMATCH")
    return args["code"][0]

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--selection", type=Path, required=True, help="Local private JSON containing file_ids")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        if not 1024 <= args.port <= 65535 or not 30 <= args.timeout <= 1800:
            raise ValueError("invalid listener settings")
        if args.out.exists() or args.out.is_symlink() or args.out.parent != args.out.parent.resolve():
            raise ValueError("use a new absolute destination")
        meta = args.out.parent.stat()
        if meta.st_uid != os.getuid() or meta.st_mode & 0o077:
            raise ValueError("private output directory required")
        loc = f"http://127.0.0.1:{args.port}"
        redirect = loc + CALLBACK_PATH
        state = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(64)
        client = read_private(args.client)["installed"]
        files, allow_folder = authorized_selection(read_private(args.selection))
        query = authorize_params(client, files, redirect, state, verifier, allow_folder=allow_folder)
        accepted = []

        class Callback(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                good = False
                try:
                    if self.headers.get("Host") != f"127.0.0.1:{args.port}":
                        raise ValueError("wrong host")
                    accepted.append(parse_callback(self.path, state, files))
                    good = True
                except (ValueError, TypeError):
                    pass
                self.send_response(200 if good else 400)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Referrer-Policy", "no-referrer")
                self.end_headers()
                self.wfile.write(b"Consent received. Return to ChatGPT." if good else b"Selection not accepted.")
        with HTTPServer(("127.0.0.1", args.port), Callback) as server:
            server.timeout = 1
            deadline = time.monotonic() + args.timeout
            print(AUTH_URI + "?" + urlencode(query), flush=True)
            while not accepted and time.monotonic() < deadline:
                server.handle_request()
        if len(accepted) != 1:
            raise ValueError("no valid callback")
        req = Request(TOKEN_URI, data=urlencode(dict(client_id=client["client_id"],
            client_secret=client["client_secret"], code=accepted[0], code_verifier=verifier,
            redirect_uri=redirect, grant_type="authorization_code")).encode())
        with build_opener(NoRedirect()).open(req, timeout=15) as result:
            data = result.read(MAX_RESPONSE + 1)
        if len(data) > MAX_RESPONSE:
            raise ValueError("oversized token response")
        token = json.loads(data)
        if token.get("scope", "").split() != [SCOPE] or not token.get("refresh_token"):
            raise ValueError("exact refresh grant not returned")
        grant = dict(type="authorized_user", client_id=client["client_id"],
                     client_secret=client["client_secret"], refresh_token=token["refresh_token"],
                     token_uri=TOKEN_URI)
        fd = os.open(args.out, os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(grant, file)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        print("PICKER_GRANT_SAVED_NO_DRIVE_WRITES")
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"PICKER_GRANT_NOT_SAVED: {type(exc).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
