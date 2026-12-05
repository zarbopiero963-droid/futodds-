"""Reuse the two runtime classes imported by FUTODDS V1."""
import importlib
import inspect
import logging
import os
import sys
import sysconfig
from pathlib import Path

import httpx

from .state import Stop, budget, require
from .transport import Remote, identifier

PACKAGE = "futodds.parquet_master"


def runtime_classes(config):
    package = importlib.import_module(PACKAGE)
    roots = [Path(sysconfig.get_path("purelib")) / "futodds/parquet_master"]
    roots.extend(Path(item) / "futodds/parquet_master" for item in
                 [*sys.path, *os.environ.get("FUTODDS_LEGACY_PYTHONPATH", "").split(os.pathsep)] if item)
    if path := config.get("legacy_module_dir") or os.environ.get("FUTODDS_LEGACY_MODULE_DIR"):
        roots.insert(0, Path(path).resolve(strict=True))
    for root in roots:
        if root.is_dir() and str(root) not in package.__path__:
            package.__path__.append(str(root))
    try:
        mcp = importlib.import_module(PACKAGE + ".mcp_drive").ManagedMcpTransport
        box = importlib.import_module(PACKAGE + ".box_staging").BoxStagingClient
    except (ImportError, AttributeError):
        raise Stop("AGENT37_V1_MODULES_UNAVAILABLE") from None
    require(all(callable(getattr(cls, method, None)) for cls, methods in
                ((mcp, ("call", "close")), (box, ("upload_file", "get_signed_download_url", "delete_and_purge")))
                for method in methods), "AGENT37_V1_CONTRACT_UNAVAILABLE")
    return mcp, box


def invoke(method, category, *args, **kwargs):
    try:
        return method(*args, **kwargs)
    except Stop:
        raise
    except Exception as exc:
        from .transport import classified
        code = getattr(getattr(exc, "response", None), "status_code", None)
        if type(code) is int:
            raise classified(code, category) from None
        transient = isinstance(exc, (TimeoutError, httpx.TransportError))
        raise Stop(category + ("_TRANSPORT" if transient else "_NATIVE_ERROR"), transient) from None


class NativeRemote(Remote):
    def __init__(self, root, config):
        self.root, self.config = root, config
        self.folder = identifier(config.get("drive_folder"))
        self.box_folder = identifier(config.get("box_folder"))
        unit = config.get("max_micros_per_execute")
        require(config.get("billing_reviewed") is True and type(unit) is int and unit >= 114,
                "AGENT37_NATIVE_BILLING_UNCONFIRMED")
        # No direct API key. The deployed V1 transport owns the managed session.
        mcp, box = runtime_classes(config)
        for logger in ("httpx", "httpcore", PACKAGE + ".mcp_drive", PACKAGE + ".box_staging"):
            logging.getLogger(logger).disabled = True
        self.mcp_type, self.box_type = mcp, box
        self.mcp = self.box_client = None
        self.client = httpx.Client(timeout=httpx.Timeout(90, connect=15), follow_redirects=False)
        self.box_token = None

    def close(self):
        try:
            if self.mcp is not None:
                invoke(self.mcp.close, "MCP_CLOSE")
        finally:
            self.client.close()

    def action(self, tool, args):
        budget(self.root / "call_counter.json", self.config["max_micros_per_execute"])
        if self.mcp is None:
            self.mcp = invoke(self.mcp_type, "MCP_INIT")
        return self.parse_action(invoke(self.mcp.call, "MCP", tool, args))

    def native_box(self):
        if self.box_client is None:
            self.box_client = invoke(self.box_type, "BOX_INIT")
        return self.box_client

    def box_headers(self, refresh=False):
        native = self.native_box()
        token_method = getattr(native, "get_token", None)
        if callable(token_method):
            token = invoke(token_method, "BOX_TOKEN", force_refresh=refresh)
            require(isinstance(token, str) and token, "BOX_TOKEN_SCHEMA")
            return {"Authorization": f"Bearer {token}"}
        token_method = getattr(native, "get_access_token", None)
        if callable(token_method):
            parameters = inspect.signature(token_method).parameters
            kwargs = {"refresh": refresh} if "refresh" in parameters else {}
            token = invoke(token_method, "BOX_TOKEN", **kwargs)
            require(isinstance(token, str) and token, "BOX_TOKEN_SCHEMA")
            return {"Authorization": f"Bearer {token}"}
        return super().box_headers(refresh)

    def box_metadata(self, file_id):
        # Prefer metadata authenticated by the existing CCG client when exposed.
        native = self.native_box()
        method = getattr(native, "get_file_info", None) or getattr(native, "get_file_metadata", None)
        data = invoke(method, "BOX_METADATA", identifier(file_id)) if callable(method) else None
        if not isinstance(data, dict) or not {"id", "name", "parent", "size", "sha1"}.issubset(data):
            data = self.box("GET", f"https://api.box.com/2.0/files/{identifier(file_id)}", (200,),
                            params={"fields": "id,name,parent,size,sha1"}).json()
        require(isinstance(data, dict), "BOX_METADATA_SCHEMA")
        return data

    def verify_box(self, file_id, name, size, sha1):
        data = self.box_metadata(file_id)
        require(data.get("id") == file_id and data.get("name") == name
                and str((data.get("parent") or {}).get("id")) == self.box_folder
                and data.get("size") == size and data.get("sha1") == sha1, "BOX_OBJECT_MISMATCH")

    def stage(self, path, name, size, sha1):
        # The explicit-folder V2 implementation handles 409 and lost responses.
        # Use it when the existing CCG environment can authenticate metadata as well.
        native = self.native_box()
        # The installed Agent37 upload_file has no destination parameter. Use
        # its CCG token and send the folder explicitly, then verify the result.
        if callable(getattr(native, "get_token", None)):
            require(self.box_folder != "0", "BOX_STAGING_REQUIRES_DEDICATED_FOLDER")
            file_id = super().stage(path, name, size, sha1)
            self.verify_box(file_id, name, size, sha1)
            return file_id
        lookup = getattr(native, "find_file", None)
        if not callable(lookup):
            return super().stage(path, name, size, sha1)
        found = invoke(lookup, "BOX_LOOKUP", name, self.box_folder)
        if found is None:
            parameters = inspect.signature(native.upload_file).parameters
            kwargs = {"remote_name": name}
            if "folder_id" in parameters:
                kwargs["folder_id"] = self.box_folder
            else:
                require(str(getattr(native, "folder_id", "")) == self.box_folder, "NATIVE_BOX_SCOPE_UNCONFIRMED")
            uploaded = invoke(native.upload_file, "BOX_UPLOAD", path, **kwargs)
            file_id = identifier(getattr(uploaded, "file_id", None))
        else:
            file_id = identifier(found.get("id") if isinstance(found, dict) else found)
        self.verify_box(file_id, name, size, sha1)
        return file_id

    def signed_url(self, box_id):
        from .transport import https
        return https(invoke(self.native_box().get_signed_download_url, "BOX_SIGNED_URL", identifier(box_id)))

    def purge_staging(self, file_id, name, size, sha1):
        self.verify_box(file_id, name, size, sha1)
        invoke(self.native_box().delete_and_purge, "BOX_PURGE", file_id)


def create_remote(root, config):
    return NativeRemote(root, config)
