"""Read-only admission of the production Drive destination and narrow grants."""
import httpx

from .narrow_grant_probe import _records, compare_views
from .state import Stop, require
from .transport import identifier

_API = "https://www.googleapis.com/drive/v3/files/"
_FOLDER = "application/vnd.google-apps.folder"


def _file(client, token, identity, fields):
    with client.stream("GET",_API+identifier(identity),params={"fields":fields,"supportsAllDrives":"true"},
                       headers={"Authorization":"Bearer "+token}) as response:
        if response.status_code!=200:
            return response.status_code,None
        raw=bytearray()
        for block in response.iter_bytes(8192):
            require(len(raw)+len(block)<=32768,"PRODUCTION_DRIVE_METADATA_LIMIT")
            raw.extend(block)
    from .master_transition import _mapping
    return 200,_mapping(bytes(raw))


def probe_destination(config, read_token, write_token, *, transport=None):
    """Check exact records and immutable source isolation; never acquires the lease.

    The caller must enforce exact scopes using fresh Google OAuth responses.
    This check does not provision permissions, perform a write or certify
    that Drive can retain all future archives.
    """
    require(type(config) is dict and set(config)=={"records","destination","origins"},
            "PRODUCTION_DRIVE_CONFIG")
    records=_records(config["records"])
    destination=config["destination"]
    require(type(destination) is dict and set(destination)=={"id","parent","name"}
            and type(destination["name"]) is str and 0<len(destination["name"])<=128,
            "PRODUCTION_DRIVE_DESTINATION_PIN")
    dest,parent=identifier(destination["id"]),identifier(destination["parent"])
    places={item["parent"] for item in records.values()}
    controls={item["id"] for item in records.values()}
    require(dest!=parent and dest not in controls|places and parent not in controls,
            "PRODUCTION_DRIVE_DESTINATION_NOT_ISOLATED")
    origins=config["origins"]
    require(type(origins) is dict and set(origins)=={"folder","samples"}
            and type(origins["samples"]) is list and 2<=len(origins["samples"])<=8,
            "PRODUCTION_DRIVE_SOURCE_PINS")
    orig=identifier(origins["folder"])
    sample_ids={identifier(x) for x in origins["samples"]}
    require(len(sample_ids)==len(origins["samples"])
            and orig not in controls|{dest,parent} and not sample_ids & (controls|{orig,dest,parent}),
            "PRODUCTION_DRIVE_DESTINATION_NOT_ISOLATED")
    report=compare_views(records,read_token,write_token,transport=transport)
    with httpx.Client(transport=transport,trust_env=False,follow_redirects=False,timeout=15) as client:
        fields="id,name,parents,mimeType,trashed,ownedByMe,shared,permissions(type,role),isAppAuthorized,capabilities(canAddChildren)"
        rs,r=_file(client,read_token,dest,fields)
        ws,w=_file(client,write_token,dest,fields)
        expected={"id":dest,"name":destination["name"],"parents":[parent],"mimeType":_FOLDER,
                  "trashed":False,"ownedByMe":True,"shared":False,
                  "permissions":[{"type":"user","role":"owner"}]}
        folder_ok=rs==ws==200 and all(obj.get(k)==v for obj in (r,w) for k,v in expected.items())
        added=bool(folder_ok and w.get("isAppAuthorized") is True
                   and w.get("capabilities")=={"canAddChildren":True})
        isolation=True
        for file in sorted(sample_ids):
            found,source=_file(client,read_token,file,"id,parents,trashed")
            denied,_=_file(client,write_token,file,"id")
            isolation &= (found==200 and source=={"id":file,"parents":[orig],"trashed":False} and denied==404)
    return {**report,"status":"READ_ONLY_PRODUCTION_DRIVE_ADMISSION",
            "output_folder_private_and_pinned":folder_ok,
            "output_folder_writable_metadata":added,
            "sample_originals_hidden_to_writer":isolation,
            "drive_metadata_admitted":bool(report["narrow_metadata_preflight"] and added and isolation),
            "legacy_writer_excluded":False,"production_start_authorized_by_probe":False}
