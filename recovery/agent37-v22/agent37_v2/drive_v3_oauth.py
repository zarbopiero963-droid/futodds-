"""Refresh a provisioned Google user OAuth grant without browser or ambient credentials."""
import json
import os
from pathlib import Path
from threading import Lock
from time import monotonic

import httpx

from .state import Stop, require

_TOKEN_URI="https://oauth2.googleapis.com/token"


class GoogleOAuth:
    def __init__(self, path, *, transport=None, clock=monotonic, required_scopes=None):
        path=Path(path)
        require(not path.is_symlink() and path.is_file(),"DRIVE_OAUTH_FILE_INVALID")
        mode=path.stat()
        if os.name!="nt":
            require(mode.st_uid==os.geteuid() and not mode.st_mode&0o077,
                    "DRIVE_OAUTH_FILE_PERMISSIONS")
        require(0<mode.st_size<=65536,"DRIVE_OAUTH_FILE_INVALID")
        try:
            with path.open("rb") as source:
                raw=source.read(65537)
            require(len(raw)<=65536,"DRIVE_OAUTH_FILE_INVALID")
            credentials=json.loads(raw)
        except (OSError,ValueError):
            raise Stop("DRIVE_OAUTH_FILE_INVALID") from None
        require(type(credentials) is dict and credentials.get("type")=="authorized_user"
                and credentials.get("token_uri",_TOKEN_URI)==_TOKEN_URI,"DRIVE_OAUTH_TYPE_OR_ENDPOINT")
        fields=("client_id","client_secret","refresh_token")
        values={k:credentials.get(k) for k in fields}
        require(all(type(v) is str and 0<len(v)<=4096 and v.isascii()
                    and all(32<ord(s)<127 for s in v) for v in values.values()),"DRIVE_OAUTH_GRANT_INCOMPLETE")
        require(required_scopes is None or
                (type(required_scopes) in (set, frozenset) and bool(required_scopes)
                 and all(type(v) is str and v.startswith("https://www.googleapis.com/auth/")
                         and len(v)<=200 and not any(c.isspace() for c in v)
                         for v in required_scopes)), "DRIVE_OAUTH_SCOPE_CONFIG")
        self._required_scopes=None if required_scopes is None else frozenset(required_scopes)
        self._grant={**values,"grant_type":"refresh_token"}
        self._access=None
        self._refresh_at=0
        self._clock=clock
        self._lock=Lock()
        self._client=httpx.Client(transport=transport,trust_env=False,follow_redirects=False,timeout=20)

    def close(self):
        self._client.close()

    def __call__(self):
        with self._lock:
            now=self._clock()
            if self._access and now<self._refresh_at:
                return self._access
            try:
                # The fixed token endpoint is the only destination of client secrets.
                response=self._client.post(_TOKEN_URI,data=self._grant)
                if response.status_code in {408,429} or 500<=response.status_code<=599:
                    raise Stop("DRIVE_OAUTH_RETRYABLE_STATUS",True)
                require(response.status_code==200,"DRIVE_OAUTH_GRANT_REFUSED")
                require(len(response.content)<=65536,"DRIVE_OAUTH_REPLY_INVALID")
                payload=response.json()
            except httpx.TransportError:
                raise Stop("DRIVE_OAUTH_TRANSPORT",True) from None
            except ValueError:
                raise Stop("DRIVE_OAUTH_REPLY_INVALID") from None
            require(type(payload) is dict,"DRIVE_OAUTH_REPLY_INVALID")
            token=payload.get("access_token")
            expires=payload.get("expires_in")
            require(payload.get("token_type") in {"Bearer","bearer"} and type(token) is str and 0<len(token)<=4096
                    and token.isascii() and all(32<ord(s)<127 for s in token)
                    and type(expires) is int and 2<=expires<=86400,"DRIVE_OAUTH_REPLY_INVALID")
            # Deliberately never rewrite the credential file. A replacement grant needs
            # secure reprovisioning instead of silently breaking renewal after reboot.
            require("refresh_token" not in payload or payload["refresh_token"]==self._grant["refresh_token"],
                    "DRIVE_OAUTH_REFRESH_GRANT_CHANGED")
            if self._required_scopes is not None:
                # The local file is not proof of granted scopes. Fail closed if
                # Google's actual token response omits scope or broadens it.
                scopes=payload.get("scope")
                require(type(scopes) is str and 0<len(scopes)<=8192
                        and frozenset(scopes.split())==self._required_scopes,
                        "DRIVE_OAUTH_SCOPES_UNATTESTED")
            self._access=token
            self._refresh_at=now+expires-min(60,expires//2)
            return token
