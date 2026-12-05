"""One pre-reserved Composio action per HTTP execution, with no automatic retry."""
import logging
import os
import re
from urllib.parse import urlsplit

import httpx

from .state import BLOCK, Stop, atomic_file, budget, guard, require

IDENTIFIER = re.compile(r"[A-Za-z0-9_-]{1,200}")


def identifier(value):
    require(isinstance(value, str) and IDENTIFIER.fullmatch(value), "INVALID_REMOTE_ID")
    return value


def classified(status, origin):
    if status == 413:
        return Stop(origin + "_SIZE_LIMIT")
    if status in {401, 403}:
        return Stop(origin + "_AUTH_OR_ACCESS")
    if status == 429:
        return Stop(origin + "_RATE_LIMIT", True)
    if status in {408, 504}:
        return Stop(origin + "_TIMEOUT", True)
    if status >= 500:
        return Stop(origin + "_HTTP_" + str(status), True)
    return Stop(origin + "_HTTP_" + str(status))


def https(url):
    require(isinstance(url, str), "URL_UNAVAILABLE")
    parts = urlsplit(url)
    require(parts.scheme == "https" and parts.hostname and not parts.username and not parts.password,
            "INVALID_HTTPS_URL")
    return url


class Remote:
    def __init__(self, root, config):
        for logger in ("httpx", "httpcore"):
            logging.getLogger(logger).disabled = True
        self.root = root
        self.config = config
        self.folder = identifier(config.get("drive_folder"))
        self.account = identifier(config.get("connected_account_id"))
        require(config.get("billing_reviewed") is True
                and type(config.get("max_micros_per_execute")) is int
                and config["max_micros_per_execute"] >= 114, "BILLING_UNCONFIRMED")
        self.base = https(config.get("composio_base")).rstrip("/")
        require(urlsplit(self.base).hostname in {"backend.composio.dev", "backend.composio.com"}
                and urlsplit(self.base).path == "", "UNAPPROVED_COMPOSIO_HOST")
        self.key = os.environ.get("COMPOSIO_API_KEY")
        require(self.key, "COMPOSIO_CREDENTIAL_MISSING")
        self.client = httpx.Client(timeout=httpx.Timeout(90, connect=15), follow_redirects=False)
        self.box_token = None

    def close(self):
        self.client.close()

    def request(self, method, url, origin, allowed=(200,), **kwargs):
        try:
            result = self.client.request(method, url, **kwargs)
        except httpx.TimeoutException:
            raise Stop(origin + "_TIMEOUT", True) from None
        except httpx.HTTPError:
            raise Stop(origin + "_TRANSPORT", True) from None
        if result.status_code not in allowed:
            raise classified(result.status_code, origin)
        return result

    def action(self, tool, args):
        budget(self.root / "call_counter.json", self.config["max_micros_per_execute"])
        response = self.request("POST", f"{self.base}/api/v3/tools/execute/{tool}", "MCP",
                                headers={"x-api-key": self.key},
                                json={"connected_account_id": self.account, "arguments": args})
        return self.parse_action(response.json())

    @staticmethod
    def parse_action(envelope):
        require(isinstance(envelope, dict), "CONNECTOR_RESPONSE_SCHEMA")
        if envelope.get("successful") is not True:
            # Do not log provider-controlled messages, which may contain signed URLs.
            error = envelope.get("error")
            code = error.get("status_code") if isinstance(error, dict) else None
            error_type = error.get("code") if isinstance(error, dict) else None
            if isinstance(error_type, str) and error_type.upper() in {"URL_EXPIRED", "SOURCE_URL_EXPIRED"}:
                raise Stop("CONNECTOR_SOURCE_URL_EXPIRED")
            if type(code) is int:
                raise classified(code, "CONNECTOR")
            raise Stop("CONNECTOR_UNCLASSIFIED_FAILURE")
        data = envelope.get("data")
        require(isinstance(data, dict), "CONNECTOR_RESPONSE_SCHEMA")
        return data

    def find_drive(self, name, folder=None):
        folder = identifier(folder or self.folder)
        identifier(name.replace(".", "_"))
        ids, seen = [], set()
        args = {"q": f"'{folder}' in parents and name = '{name}' and trashed = false",
                "fields": "nextPageToken,files(id,name,parents,trashed)", "pageSize": 100,
                "supportsAllDrives": True, "includeItemsFromAllDrives": True}
        for _ in range(20):
            data = self.action("GOOGLEDRIVE_LIST_FILES", args)
            files = data.get("files")
            require(isinstance(files, list), "CONNECTOR_LIST_SCHEMA")
            for file in files:
                require(file.get("name") == name and folder in file.get("parents", [])
                        and file.get("trashed") is False, "DRIVE_LIST_SCOPE_MISMATCH")
                ids.append(identifier(file.get("id")))
            token = data.get("nextPageToken")
            if not token:
                return ids
            require(isinstance(token, str) and token not in seen, "DRIVE_PAGINATION_INVALID")
            seen.add(token)
            args["pageToken"] = token
        raise Stop("DRIVE_PAGINATION_LIMIT")

    def box_headers(self, refresh=False):
        if self.box_token is None or refresh:
            values = {key: os.environ.get(f"BOX_{key.upper()}") for key in
                      ("client_id", "client_secret", "subject_id")}
            require(all(values.values()), "BOX_CREDENTIAL_MISSING")
            values.update(grant_type="client_credentials",
                          box_subject_type=self.config.get("box_subject_type", "enterprise"),
                          box_subject_id=values.pop("subject_id"))
            result = self.request("POST", "https://api.box.com/oauth2/token", "BOX_TOKEN", data=values).json()
            self.box_token = result.get("access_token")
            require(self.box_token, "BOX_TOKEN_SCHEMA")
        return {"Authorization": f"Bearer {self.box_token}"}

    def box(self, method, url, allowed, **kwargs):
        try:
            return self.request(method, url, "BOX", allowed, headers=self.box_headers(), **kwargs)
        except Stop as exc:
            if method != "GET" or exc.code != "BOX_AUTH_OR_ACCESS":
                raise
            return self.request(method, url, "BOX", allowed, headers=self.box_headers(refresh=True), **kwargs)

    def stage(self, path, name, size, sha1):
        import json
        folder = identifier(self.config.get("box_folder"))
        attributes = json.dumps({"name": name, "parent": {"id": folder}})
        with path.open("rb") as stream:
            result = self.box("POST", "https://upload.box.com/api/2.0/files/content", (201, 409),
                              data={"attributes": attributes}, files={"file": (name, stream, "application/octet-stream")})
        data = result.json()
        if result.status_code == 409:
            require(data.get("code") == "item_name_in_use", "BOX_CONFLICT")
            entries = data.get("context_info", {}).get("conflicts")
            if isinstance(entries, dict):
                entries = [entries]
        else:
            entries = data.get("entries")
        require(isinstance(entries, list) and len(entries) == 1, "BOX_CONFLICT_OR_SCHEMA")
        remote_id = identifier(entries[0].get("id"))
        metadata = self.box("GET", f"https://api.box.com/2.0/files/{remote_id}", (200,),
                            params={"fields": "id,name,parent,size,sha1"}).json()
        require(metadata.get("sha1") == sha1 and metadata.get("size") == size
                and metadata.get("name") == name and metadata.get("parent", {}).get("id") == folder,
                "BOX_OBJECT_MISMATCH")
        return remote_id

    def signed_url(self, box_id):
        response = self.box("GET", f"https://api.box.com/2.0/files/{identifier(box_id)}/content", (302,))
        return https(response.headers.get("location"))

    def transfer(self, signed, name):
        data = self.action("GOOGLEDRIVE_UPLOAD_FROM_URL", {"source_url": signed, "name": name,
                           "parent_folder_id": self.folder, "mime_type": "application/octet-stream",
                           "supports_all_drives": True})
        for candidate in (data, data.get("file"), data.get("uploaded_file")):
            if isinstance(candidate, dict) and (value := candidate.get("id") or candidate.get("file_id")):
                return identifier(value)
        raise Stop("DRIVE_UPLOAD_ID_MISSING")

    def download(self, remote_id, destination, maximum):
        data = self.action("GOOGLEDRIVE_DOWNLOAD_FILE", {"fileId": identifier(remote_id)})
        content = data.get("downloaded_file_content")
        url = https((content.get("s3url") if isinstance(content, dict) else None) or data.get("s3url"))
        size = 0
        try:
            with self.client.stream("GET", url) as response:
                if response.status_code in {401, 403}:
                    raise Stop("DOWNLOAD_URL_EXPIRED_OR_ACCESS")
                if response.status_code != 200:
                    raise classified(response.status_code, "DOWNLOAD_URL")
                with atomic_file(destination) as output:
                    for part in response.iter_bytes(BLOCK):
                        size += len(part)
                        require(size <= maximum, "DOWNLOAD_LARGER_THAN_EXPECTED")
                        guard(destination.parent)
                        output.write(part)
        except httpx.TimeoutException:
            raise Stop("DOWNLOAD_URL_TIMEOUT", True) from None
        except httpx.HTTPError:
            raise Stop("DOWNLOAD_URL_TRANSPORT", True) from None
