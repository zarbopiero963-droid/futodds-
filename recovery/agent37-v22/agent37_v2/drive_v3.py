"""Google Drive v3 blob reads, independent of Agent37/Composio/Box.

This module accepts a caller-authorized renewable token supplier. It does
not discover credentials, create permissions, or write to Google Drive.
"""
from pathlib import Path
import os
import re

import httpx

from .archive import safe_name, validate_entry
from .state import BLOCK, Stop, fingerprint, guard, matches, read, require, save, sync_dir
from .transport import identifier

_API = "https://www.googleapis.com/drive/v3/files"
_FIELDS = "id,name,parents,trashed,size,sha256Checksum,version,mimeType"
_RANGE = re.compile(r"bytes ([0-9]+)-([0-9]+)/([0-9]+)")


def _same_blob_with_nondecreasing_version(before, after):
    """Drive may advance File.version without changing the downloadable blob."""
    if type(before) is not dict or set(before) != set(after):
        return False
    version = before.get("version")
    return (type(version) is str and version.isascii() and version.isdecimal()
            and len(version) <= 32 and int(version) <= int(after["version"])
            and all(before[key] == value for key, value in after.items() if key != "version"))


class DriveV3Reads:
    def __init__(self, token_supplier, *, folders, transport=None):
        require(callable(token_supplier), "DRIVE_TOKEN_SUPPLIER_REQUIRED")
        require(isinstance(folders,(list,tuple)) and bool(folders), "DRIVE_FOLDER_SCOPE_REQUIRED")
        self.allowed=frozenset(identifier(x) for x in folders)
        self.token_supplier=token_supplier
        self.client=httpx.Client(trust_env=False,follow_redirects=False,
                                 timeout=httpx.Timeout(60,connect=15),transport=transport)

    def close(self):
        self.client.close()

    def headers(self):
        token=self.token_supplier()
        require(type(token) is str and 0<len(token)<=4096 and
                token.isascii() and all(32<ord(x)<127 for x in token),"DRIVE_AUTH_UNAVAILABLE")
        return {"Authorization":"Bearer "+token,"Accept-Encoding":"identity"}

    @staticmethod
    def _status(code, expected):
        if code in expected:
            return
        if code in {401,403}:
            raise Stop("DRIVE_AUTH_OR_SCOPE")
        if code in {408,429} or 500<=code<=599:
            raise Stop("DRIVE_RETRYABLE_STATUS",True)
        raise Stop("DRIVE_UNEXPECTED_STATUS")

    def _get_json(self, url, params, *, missing_ok=False):
        try:
            response=self.client.get(url,params=params,headers=self.headers())
            if missing_ok and response.status_code == 404:
                return None
            self._status(response.status_code,{200})
            require(len(response.content)<=2_000_000,"DRIVE_METADATA_LIMIT")
            obj=response.json()
            require(type(obj) is dict,"DRIVE_METADATA_SCHEMA")
            return obj
        except httpx.TimeoutException:
            raise Stop("DRIVE_TIMEOUT",True) from None
        except httpx.TransportError:
            raise Stop("DRIVE_TRANSPORT",True) from None
        except ValueError:
            raise Stop("DRIVE_METADATA_SCHEMA") from None

    def require_storage(self, planned_bytes, *, reserve_bytes=16 * 1024**2):
        """Check account quota, not a reservation or certification of the batch."""
        require(type(planned_bytes) is int and planned_bytes >= 0
                and type(reserve_bytes) is int and reserve_bytes > 0,
                "DRIVE_QUOTA_BAD_PLAN")
        response = self._get_json("https://www.googleapis.com/drive/v3/about",
                                  {"fields": "storageQuota(limit,usage)"})
        quota = response.get("storageQuota")
        require(type(quota) is dict, "DRIVE_QUOTA_UNKNOWN")
        limit, usage = quota.get("limit"), quota.get("usage")
        require(all(type(value) is str and re.fullmatch(r"[0-9]{1,24}", value)
                    for value in (limit, usage)), "DRIVE_QUOTA_UNKNOWN")
        free = max(0, int(limit) - int(usage))
        require(free >= planned_bytes + reserve_bytes, "DRIVE_QUOTA_INSUFFICIENT")
        return free

    def _metadata(self, file_id, *, missing_ok=False):
        file_id=identifier(file_id)
        blob=self._get_json(_API+"/"+file_id,{"fields":_FIELDS,"supportsAllDrives":"true"},missing_ok=missing_ok)
        if blob is None:
            return None
        parents=blob.get("parents")
        require(blob.get("id")==file_id and type(parents) is list and
                len(parents)==1 and type(parents[0]) is str and parents[0] in self.allowed
                and blob.get("trashed") is False,"DRIVE_OBJECT_OUT_OF_SCOPE")
        mime=blob.get("mimeType")
        require(type(mime) is str and not mime.startswith("application/vnd.google-apps."),
                "DRIVE_OBJECT_NOT_BLOB")
        size=blob.get("size")
        version=blob.get("version")
        require(type(size) is str and size.isascii() and size.isdecimal() and len(size)<=14 and
                type(version) is str and version.isascii() and version.isdecimal() and len(version)<=32,
                "DRIVE_METADATA_SCHEMA")
        result={"id":file_id,"name":safe_name(blob.get("name")),"folder":parents[0],"version":version,
                "size":int(size),"sha256":blob.get("sha256Checksum")}
        validate_entry(result)
        return result

    def download(self, file_id, destination, maximum):
        """Resume a bound same-version partial; publish only at exact length and SHA-256."""
        dst=Path(destination)
        require(type(maximum) is int and maximum>0 and dst.parent.is_dir(),"DRIVE_DOWNLOAD_LIMIT")
        meta=self._metadata(file_id)
        require(meta["size"]<=maximum,"DRIVE_DOWNLOAD_LIMIT")
        partial=dst.with_name(dst.name+".partial")
        identity=dst.with_name(dst.name+".partial.identity.json")
        for path in (dst,partial,identity):
            require(not path.is_symlink() and (not path.exists() or path.is_file()),"DRIVE_UNSAFE_DESTINATION")
        offset=partial.stat().st_size if partial.exists() else 0
        total=meta["size"]
        if identity.exists():
            bound=read(identity)
            # Never append bytes across version boundaries. A complete staged
            # blob can be rechecked below without another media request.
            require(bound==meta or (partial.is_file() and offset==total
                    and _same_blob_with_nondecreasing_version(bound,meta)),
                    "DRIVE_RESUME_VERSION_CHANGED")
        else:
            require(not partial.exists(),"DRIVE_UNBOUND_PARTIAL")
            save(identity,meta)
        require(offset<=total,"DRIVE_PARTIAL_EXCEEDS_SIZE")
        if offset<total:
            guard(dst.parent,total-offset)
            h=self.headers()
            if offset:
                h["Range"]=f"bytes={offset}-"
            try:
                with self.client.stream("GET",_API+"/"+file_id,headers=h,
                          params={"alt":"media","supportsAllDrives":"true"}) as response:
                    self._status(response.status_code,{206} if offset else {200})
                    require(response.headers.get("content-encoding","identity")=="identity",
                            "DRIVE_UNEXPECTED_ENCODING")
                    if offset:
                        m=_RANGE.fullmatch(response.headers.get("Content-Range",""))
                        require(m and tuple(map(int,m.groups()))==(offset,total-1,total),"DRIVE_CONTENT_RANGE")
                    with partial.open("ab") as output:
                        for block in response.iter_raw(chunk_size=BLOCK):
                            require(offset+len(block)<=total,"DRIVE_DOWNLOAD_OVERSIZE")
                            output.write(block)
                            offset+=len(block)
                        output.flush()
                        os.fsync(output.fileno())
            except httpx.TimeoutException:
                raise Stop("DRIVE_TIMEOUT",True) from None
            except httpx.TransportError:
                raise Stop("DRIVE_TRANSPORT",True) from None
        require(offset==total,"DRIVE_DOWNLOAD_TRUNCATED")
        require(matches(fingerprint(partial),meta),"DRIVE_DOWNLOAD_SHA256")
        require(_same_blob_with_nondecreasing_version(meta,self._metadata(file_id)),
                "DRIVE_OBJECT_CHANGED_DURING_DOWNLOAD")
        os.replace(partial,dst)
        sync_dir(dst.parent)
        identity.unlink()
        sync_dir(dst.parent)

    def find_drive(self, name, folder):
        """Scoped, paginated exact-name lookup; ambiguity is left visible to the caller."""
        folder=identifier(folder)
        require(folder in self.allowed,"DRIVE_FOLDER_OUT_OF_SCOPE")
        name=safe_name(name)
        require(len(name)<=255,"DRIVE_NAME_TOO_LONG")
        quoted=name.replace("'", "\\'")
        return [item["id"] for item in self._list_folder(folder,f"name = '{quoted}'",exact_name=name)]

    def list_originals(self,folder):
        folder=identifier(folder)
        require(folder in self.allowed,"DRIVE_FOLDER_OUT_OF_SCOPE")
        return self._list_folder(folder,"name contains '.parquet'")

    def _list_folder(self,folder,filter_expression,*,exact_name=None):
        params={"q":f"'{folder}' in parents and trashed = false and {filter_expression}",
                "fields":f"nextPageToken,incompleteSearch,files({_FIELDS})",
                "pageSize":"100","supportsAllDrives":"true","includeItemsFromAllDrives":"true"}
        output,tokens=set(),set()
        for _ in range(50):
            obj=self._get_json(_API,params)
            items=obj.get("files")
            require(type(items) is list and obj.get("incompleteSearch",False) is False,
                    "DRIVE_LIST_INCOMPLETE")
            for item in items:
                require(type(item) is dict and (exact_name is None or item.get("name")==exact_name)
                        and item.get("parents")==[folder] and item.get("trashed") is False,
                        "DRIVE_LIST_SCOPE_MISMATCH")
                ref=identifier(item.get("id"))
                require(ref not in output,"DRIVE_DUPLICATE_LISTING")
                output.add(ref)
                yield item
            more=obj.get("nextPageToken")
            if more is None:
                return
            require(type(more) is str and 0<len(more)<=4096 and more not in tokens,"DRIVE_INVALID_PAGE_TOKEN")
            tokens.add(more)
            params["pageToken"]=more
        raise Stop("DRIVE_LIST_LIMIT")
