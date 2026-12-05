"""One-time owner consent for the desktop Linux worker, using loopback only."""
import argparse
import json
import os
from pathlib import Path
import sys

DRIVE = "https://www.googleapis.com/auth/"
AUTH_URI = "https://accounts.google.com/o/oauth2/auth"
TOKEN_URI = "https://oauth2.googleapis.com/token"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", type=Path, required=True, help="Desktop OAuth client JSON from Google")
    parser.add_argument("--out", type=Path, required=True, help="New owner-only OAuth grant file")
    parser.add_argument("--qa-write", action="store_true", help="Add per-file writes, never full Drive scope")
    args = parser.parse_args()
    if args.client.is_symlink() or args.out.exists() or args.out.is_symlink() or not args.out.parent.is_dir():
        parser.error("Use a local client file and a new grant path.")
    os.umask(0o077)
    try:
        with args.client.open("rb") as f:
            raw = f.read(65537)
        if len(raw) > 65536:
            raise ValueError("Too large")
        client = json.loads(raw)["installed"]
        if (client.get("token_uri") != TOKEN_URI or client.get("auth_uri") not in
                {AUTH_URI, "https://accounts.google.com/o/oauth2/v2/auth"}
                or not client["client_id"].endswith(".apps.googleusercontent.com")):
            raise ValueError("Not a Google desktop client")
        from google_auth_oauthlib.flow import InstalledAppFlow
        scopes = [DRIVE + "drive.readonly"]
        if args.qa_write:
            scopes.append(DRIVE + "drive.file")
        flow = InstalledAppFlow.from_client_config({"installed": client}, scopes,
                                                   autogenerate_code_verifier=True)
        credential = flow.run_local_server(host="127.0.0.1", port=8765, open_browser=False,
                                           timeout_seconds=300, prompt="consent")
        granted = credential.granted_scopes or credential.scopes or []
        if not (credential.refresh_token and set(granted) == set(scopes)):
            raise ValueError("No matching refresh grant")
        grant = {"type": "authorized_user", "client_id": credential.client_id,
                 "client_secret": credential.client_secret, "refresh_token": credential.refresh_token,
                 "token_uri": TOKEN_URI}
        with args.out.open("x", encoding="utf-8") as f:
            json.dump(grant, f, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
    except KeyboardInterrupt:
        return 2
    except Exception as exc:
        # Never render an exception that could contain a callback URL or token.
        print(f"OAuth non completato: {type(exc).__name__}.", file=sys.stderr)
        return 2
    print("Grant OAuth salvato localmente. Nessun accesso ai file o upload eseguito.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
