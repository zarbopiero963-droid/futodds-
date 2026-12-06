"""Owner-only staged Google consent behind a loopback SSH tunnel."""
from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import secrets
import sys
import time
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import build_opener, ProxyHandler, Request

from google_drive_picker_grant import (AUTH_URI, CALLBACK_PATH, MAX_RESPONSE,
    NoRedirect, SCOPE, TOKEN_URI, authorize_params, authorized_selection,
    parse_callback, PickerCallbackRejected, read_private)

READ_ONLY = "https://www.googleapis.com/auth/drive.readonly"


def reader_callback(url, state):
    parsed=urlsplit(url)
    if parsed.path!=CALLBACK_PATH or parsed.netloc:
        raise ValueError("invalid path")
    data=parse_qs(parsed.query,max_num_fields=16,keep_blank_values=True)
    for k in ("state","code","scope"):
        if len(data.get(k,[]))!=1 or not data[k][0]:
            raise ValueError("invalid callback")
    if ("error" in data or not secrets.compare_digest(data["state"][0],state)
            or data["scope"][0].split()!=[READ_ONLY]):
        raise ValueError("wrong scope or state")
    return data["code"][0]


def save_grant(path, stage, scope, client, code, redirect):
    req=Request(TOKEN_URI,data=urlencode(dict(client_id=client["client_id"],
        client_secret=client["client_secret"], code=code, code_verifier=stage["verifier"],
        redirect_uri=redirect, grant_type="authorization_code")).encode())
    with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=15) as result:
        raw=result.read(MAX_RESPONSE+1)
    if len(raw)>MAX_RESPONSE:
        raise ValueError("response too large")
    token=json.loads(raw)
    if token.get("scope","").split()!=[scope] or not token.get("refresh_token"):
        raise ValueError("exact refresh scope refused")
    body=dict(type="authorized_user",client_id=client["client_id"],client_secret=client["client_secret"],
              refresh_token=token["refresh_token"],token_uri=TOKEN_URI)
    fd=os.open(path,os.O_WRONLY|os.O_NOFOLLOW|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as file:
        json.dump(body,file);file.write("\n");file.flush();os.fsync(file.fileno())
    dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(dfd)
    finally:os.close(dfd)


def stage_query(client, targets, step, redirect, state, verifier):
    """Expose exactly the object that the callback for this stage accepts."""
    if len(targets) != 3 or len(set(targets)) != 3 or not 0 <= step <= 3:
        raise ValueError("invalid consent stage")
    # Keep validating all three configured target identifiers before using one.
    q = authorize_params(client, targets, redirect, state, verifier)
    q.pop("allow_multiple")
    if step == 0:
        q.pop("trigger_onepick")
        q.pop("file_ids")
        q["scope"] = READ_ONLY
    else:
        q["file_ids"] = targets[step - 1]
        if step == 3:
            q["allow_folder_selection"] = "true"
    return q


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vault",required=True,type=Path)
    parser.add_argument("--port",default=18766,type=int)
    args=parser.parse_args()
    os.umask(0o077)
    try:
        private=args.vault
        if not private.is_absolute() or private.resolve()!=private or not private.is_dir():
            raise ValueError("unsafe vault")
        st=private.stat()
        if st.st_uid!=os.geteuid() or st.st_mode&0o077 or not 1024<=args.port<=65535:
            raise ValueError("unsafe listener")
        client=read_private(private/"desktop-client.json")["installed"]
        targets,allow_folder=authorized_selection(read_private(private/"production-selection.json"))
        if not allow_folder:
            raise ValueError("two control files and a separate output folder required")
        # The Desktop Picker in a phone browser may not support multi-select.
        # Each successful selection belongs to this same Personal OAuth app.
        files=[private/"drive-production-reader.json",private/"drive-writer-step-1.json",
               private/"drive-writer-step-2.json",private/"drive-production-writer.json"]
        for file in files:
            if file.is_symlink() or (file.exists() and not file.is_file()):
                raise ValueError("unsafe output")
        present=[f.exists() for f in files]
        completed=sum(present)
        if present!=[i<completed for i in range(len(files))]:
            raise ValueError("invalid consent order")
        if completed==len(files):
            print("CONSENT_FILES_ALREADY_PRESENT_NO_DRIVE_WRITES")
            return 0
        host=f"127.0.0.1:{args.port}"
        redirect="http://"+host+CALLBACK_PATH
        scopes=[READ_ONLY,SCOPE,SCOPE,SCOPE]
        choices=[targets,*([target] for target in targets)]
        stages=[]
        for i,scope in enumerate(scopes):
            state,verifier=secrets.token_urlsafe(32),secrets.token_urlsafe(64)
            q=stage_query(client,targets,i,redirect,state,verifier)
            stages.append({"state":state,"verifier":verifier,"url":AUTH_URI+"?"+urlencode(q)})
        fatal=False

        class Callback(BaseHTTPRequestHandler):
            def setup(self):
                super().setup()
                self.connection.settimeout(8)

            def log_message(self,*_):
                pass

            def page(self, status, message="", location=None):
                self.send_response(status)
                self.send_header("Content-Type","text/plain; charset=utf-8")
                self.send_header("Cache-Control","no-store")
                self.send_header("Referrer-Policy","no-referrer")
                if location:
                    self.send_header("Location",location)
                self.end_headers()
                self.wfile.write(message.encode("utf-8"))

            def do_GET(self):
                nonlocal completed,fatal
                if self.headers.get("Host")!=host:
                    self.page(400,"Apri il link locale tramite SSH.");return
                parsed=urlsplit(self.path)
                if not parsed.netloc and parsed.path in ("/","/start"):
                    if completed==len(files):
                        self.page(200,"Consensi ricevuti. Torna in chat e scrivi autorizzato.");return
                    print("START_READER" if completed==0 else f"START_WRITER_{completed}_OF_3",flush=True)
                    self.page(303,"Apertura Google.",stages[completed]["url"]);return
                if completed==len(files):
                    self.page(200,"Consensi ricevuti. Torna in chat e scrivi autorizzato.");return
                stage=stages[completed]
                try:
                    code=(reader_callback(self.path,stage["state"]) if completed==0 else
                          parse_callback(self.path,stage["state"],choices[completed]))
                except PickerCallbackRejected as err:
                    print(f"WRITER_CALLBACK_REFUSED_STEP_{completed} {err.reason}",flush=True)
                    if err.reason in ("SELECTION_NOT_CONFIRMED","SELECTION_MISMATCH"):
                        self.page(400,"Selezione non confermata: riapri /start e scegli l'unico elemento proposto.")
                    else:
                        self.page(400,"Consenso di scrittura non confermato. Torna in chat.")
                    return
                except (ValueError,TypeError):
                    if parsed.path==CALLBACK_PATH:
                        print("CALLBACK_REFUSED_NO_GRANT",flush=True)
                    self.page(400,"Consenso o selezione non confermati. Torna al link /start.");return
                try:
                    save_grant(files[completed],stage,scopes[completed],client,code,redirect)
                except (OSError,ValueError,TypeError,KeyError) as err:
                    print("CONSENT_EXCHANGE_REFUSED "+type(err).__name__,file=sys.stderr,flush=True)
                    fatal=True
                    self.page(400,"Google non ha confermato il permesso esatto. Torna in chat.");return
                completed+=1
                print("READER_SAVED_NO_DRIVE_WRITES" if completed==1 else
                      "WRITER_SAVED_NO_DRIVE_WRITES" if completed==len(files) else
                      f"WRITER_STEP_{completed-1}_SAVED_NO_DRIVE_WRITES",flush=True)
                if completed<len(files):
                    self.page(303,"Ora seleziona il prossimo elemento.","/start")
                else:
                    self.page(200,"Consensi ricevuti. Torna in chat e scrivi autorizzato.")

        with HTTPServer(("127.0.0.1",args.port),Callback) as server:
            server.timeout=1
            deadline=time.monotonic()+1800
            print("LOOPBACK_CONSENT_READY",flush=True)
            while not fatal and completed<len(files) and time.monotonic()<deadline:
                server.handle_request()
        return 0 if completed==len(files) else 2
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print("CONSENT_SETUP_REFUSED "+type(exc).__name__,file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
