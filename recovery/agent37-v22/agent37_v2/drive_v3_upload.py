"""Resumable Drive blob create with a durable, pre-generated file ID.

The upload receipt is metadata-only. Independent media read-back must still
pass the worker's binary and scientific gates before any promotion.
"""
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

import httpx

from .archive import safe_name, validate_entry
from .drive_v3 import DriveV3Reads, _API
from .state import Stop, fingerprint, lock, matches, read, require, save
from .transport import identifier

_UPLOAD="https://www.googleapis.com/upload/drive/v3/files"
_CHUNK=1024*1024  # multiple of Google's 256 KiB for nonfinal chunks
_OFFSET=re.compile(r"bytes=0-([0-9]+)")


def _session(url):
    require(type(url) is str and 0<len(url)<=4096 and all(32<ord(s)<127 for s in url),
            "DRIVE_UPLOAD_SESSION_UNTRUSTED")
    try:
        parts=urlsplit(url)
        query=parse_qs(parts.query,keep_blank_values=True,strict_parsing=True,max_num_fields=5)
    except ValueError:
        raise Stop("DRIVE_UPLOAD_SESSION_UNTRUSTED") from None
    # The canonical Drive endpoint may echo POST selectors and include an
    # opaque session credential. Both tokens must stay private; preserve the
    # returned URL verbatim for resume without accepting arbitrary selectors.
    constants={"uploadType":"resumable", "supportsAllDrives":"true", "fields":"id"}
    allowed=set(constants)|{"upload_id","session_crd"}
    require(parts.scheme=="https" and parts.netloc=="www.googleapis.com" and parts.path=="/upload/drive/v3/files"
            and not parts.fragment and set(query)<=allowed and len(query.get("upload_id",[]))==1
            and re.fullmatch(r"[A-Za-z0-9_-]{1,2048}",query["upload_id"][0])
            and all(key not in query or query[key]==[value] for key,value in constants.items())
            and ("session_crd" not in query or
                 (len(query["session_crd"])==1 and
                  re.fullmatch(r"[A-Za-z0-9_-]{1,2048}={0,2}",query["session_crd"][0]))),
            "DRIVE_UPLOAD_SESSION_UNTRUSTED")
    return url


def _remote_offset(response,total):
    raw=response.headers.get("Range")
    if raw is None:
        return 0
    m=_OFFSET.fullmatch(raw)
    require(m and len(m[1])<=16,"DRIVE_UPLOAD_BAD_OFFSET")
    value=int(m[1])+1
    require(0<value<total,"DRIVE_UPLOAD_BAD_OFFSET")
    return value


class DriveV3Uploads(DriveV3Reads):
    def __init__(self, token_supplier, *, folders, write_folder, transport=None):
        require(isinstance(folders,(list,tuple)) and bool(folders),"DRIVE_READ_FOLDERS_REQUIRED")
        self.folder=identifier(write_folder)
        require(self.folder not in folders,"DRIVE_WRITE_FOLDER_MUST_BE_ISOLATED")
        super().__init__(token_supplier,folders=[*folders,self.folder],transport=transport)

    def _send(self, method, url, **all_args):
        supplied=all_args.pop("headers",{})
        try:
            return self.client.request(method,url,headers={**self.headers(),**supplied},**all_args)
        except httpx.TimeoutException:
            raise Stop("DRIVE_UPLOAD_TIMEOUT",True) from None
        except httpx.TransportError:
            raise Stop("DRIVE_UPLOAD_TRANSPORT",True) from None

    def _confirmed(self, intent, file_id):
        meta=self._metadata(file_id,missing_ok=True)
        if meta is None:
            return False
        require(meta["folder"]==intent["folder"] and meta["name"]==intent["name"] and matches(meta,intent),
                "DRIVE_UPLOAD_EXISTING_OBJECT_MISMATCH")
        require(self.find_drive(intent["name"],intent["folder"])==[file_id],"DRIVE_UPLOAD_DUPLICATE_NAME")
        return True

    def upload(self, path, name, expected, checkpoint):
        """Create/resume one immutable QA blob. Never uploads to a source folder."""
        path,checkpoint=Path(path),Path(checkpoint)
        name=safe_name(name)
        require(Path(name).name==name and len(name)<=255,"DRIVE_UPLOAD_FLAT_NAME_REQUIRED")
        validate_entry(expected)
        require(not path.is_symlink() and path.is_file() and matches(fingerprint(path),expected),
                "DRIVE_UPLOAD_LOCAL_BYTES")
        require(checkpoint.parent.is_dir() and not checkpoint.parent.is_symlink() and checkpoint!=path
                and not checkpoint.is_symlink() and (not checkpoint.exists() or checkpoint.is_file()),
                "DRIVE_UPLOAD_LOCAL_CHECKPOINT")
        intent={"name":name,"folder":self.folder,"size":expected["size"],"sha256":expected["sha256"]}
        with lock(checkpoint.with_name(checkpoint.name+".lock")):
            return self._upload_locked(path,intent,checkpoint)

    def _upload_locked(self,path,intent,checkpoint):
        if checkpoint.exists():
            state=read(checkpoint)
            require(set(state)=={"intent","file_id","session"} and state["intent"]==intent,
                    "DRIVE_UPLOAD_CHECKPOINT_MISMATCH")
        else:
            require(not self.find_drive(intent["name"],self.folder),"DRIVE_UPLOAD_NAME_IN_USE")
            raw=self._get_json(_API+"/generateIds",{"count":"1","space":"drive","type":"files"})
            ids=raw.get("ids")
            require(type(ids) is list and len(ids)==1,"DRIVE_UPLOAD_ID_RESERVATION")
            state={"intent":intent,"file_id":identifier(ids[0]),"session":None}
            save(checkpoint,state)
        file_id=identifier(state["file_id"])
        total=intent["size"]
        if self._confirmed(intent,file_id):
            return file_id
        offset=0
        if state["session"] is not None:
            url=_session(state["session"])
            response=self._send("PUT",url,headers={"Content-Range":f"bytes */{total}","Content-Length":"0"},content=b"")
            if response.status_code in {200,201}:
                require(self._confirmed(intent,file_id),"DRIVE_UPLOAD_COMPLETION_NOT_READABLE")
                return file_id
            if response.status_code==404:
                state["session"]=None
                save(checkpoint,state)
            else:
                self._status(response.status_code,{308})
                offset=_remote_offset(response,total)
        if state["session"] is None:
            # Even after an expired session or lost response, retry with the SAME pre-generated ID.
            require(not self.find_drive(intent["name"],self.folder),"DRIVE_UPLOAD_NAME_IN_USE")
            response=self._send("POST",_UPLOAD,params={"uploadType":"resumable","supportsAllDrives":"true","fields":"id"},
                  headers={"X-Upload-Content-Type":"application/octet-stream","X-Upload-Content-Length":str(total)},
                  json={"id":file_id,"name":intent["name"],"parents":[self.folder],"mimeType":"application/octet-stream"})
            if response.status_code==409:
                require(self._confirmed(intent,file_id),"DRIVE_UPLOAD_CONFLICT")
                return file_id
            self._status(response.status_code,{200,201})
            state["session"]=_session(response.headers.get("Location"))
            save(checkpoint,state)
        url=_session(state["session"])
        with path.open("rb") as source:
            while offset<total:
                count=min(_CHUNK,total-offset)
                source.seek(offset)
                data=source.read(count)
                require(len(data)==count,"DRIVE_UPLOAD_SOURCE_TRUNCATED")
                end=offset+count-1
                response=self._send("PUT",url,headers={
                    "Content-Length":str(count),"Content-Type":"application/octet-stream",
                    "Content-Range":f"bytes {offset}-{end}/{total}"},content=data)
                if response.status_code in {200,201}:
                    require(end+1==total and self._confirmed(intent,file_id),"DRIVE_UPLOAD_COMPLETION_UNVERIFIED")
                    return file_id
                self._status(response.status_code,{308})
                progressed=_remote_offset(response,total)
                require(offset<progressed<=end+1,"DRIVE_UPLOAD_NO_PROGRESS")
                offset=progressed
        raise Stop("DRIVE_UPLOAD_NO_COMPLETE_ACK")
