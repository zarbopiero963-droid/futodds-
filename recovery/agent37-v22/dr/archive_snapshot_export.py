"""Read-only local DR export for deployed FUTODDS staging queue 565ee5d.

Only explicit allowlisted local metadata is exported; no network, production
lock, worker startup, credential read, source products, or MASTER writes.
"""
import argparse
from datetime import date
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import stat
import tarfile

DEPLOYED = "565ee5d3dfb4c200eada0279590f457abece22d2"
SCHEMA = "FUTODDS_STAGED_DR_SNAPSHOT_V1"
PROFILE = "profile.json"
INVENTORY = "queue-inventory.json"
CURSOR = "staged-queue-cursor.json"
TOTAL = 437
BASELINE = 13
MAX_EXPORT = 128 * 1024**2
PROFILE_KEYS = {"schema","workspace","scratch","reader","writer","destination","destination_parent",
                "originals","source","prior_source","prior","official_manifest_sha"}
PRIOR_KEYS = {"kind","folder","reconciliation","partition_manifest","checksums","official_snapshot_manifest"}
INTEGRITY = {"DRIVE_RESTORE_PASS","ZIP_MEMBERS_SHA256_PASS","ORIGINAL_SHA256_PASS","MANIFEST_READBACK_PASS"}
INTRA = {"READ_PASS","PRESERVATION_PASS","ROUNDTRIP_PASS","TRACEABILITY_PASS","NESTED_COMPLETE_PASS",
         "QUERY_PASS","TEMPORAL_PASS","PARTITION_SIZE_PASS","ANTI_LEAKAGE_PASS"}
SPECIAL = {"BACK_LAY_ODDS_PASS","OPTA_ITEMS_PASS","PRESSURE_PASS","TIME_WINDOWS_PASS","DYNAMIC_FIELDS_PASS"}
FORMAT = "futodds-agent37/v2"
SHA = re.compile(r"[a-f0-9]{64}")
OBJECT = re.compile(r"[A-Za-z0-9_-]{1,200}")
PATH = re.compile(r"/[A-Za-z0-9._/-]{0,1023}")


class SnapshotError(ValueError):
    """Refused export with codes that do not disclose state contents."""


class SnapshotDurabilityUnconfirmed(SnapshotError):
    """Final link exists but its durability must be resolved separately."""


def need(condition, code):
    if not condition:
        raise SnapshotError(code)


def canonical(content):
    return json.dumps(content, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _sha(value):
    return type(value) is str and SHA.fullmatch(value) is not None


def _object(value):
    return type(value) is str and OBJECT.fullmatch(value) is not None


def _safe_rel(raw):
    return (type(raw) is str and 0 < len(raw) <= 1024 and "\\" not in raw and not raw.startswith("/")
            and all(part not in ("", ".", "..") and not any(ord(ch)<32 for ch in part)
                    for part in raw.split("/")))


def _path(raw):
    need(type(raw) is str and PATH.fullmatch(raw) is not None and _safe_rel(raw[1:]), "UNSAFE_PATH")
    return PurePosixPath(raw)


def _separate(a,b):
    return not (a==b or a in b.parents or b in a.parents)


def _shape(obj, fields, code):
    need(type(obj) is dict and set(obj)==set(fields), code)


def _pairs(items):
    output = {}
    for key,value in items:
        need(key not in output,"DUPLICATE_JSON_FIELD")
        output[key]=value
    return output


def _json(raw, code):
    try:
        value=json.loads(raw,object_pairs_hook=_pairs)
        need(type(value) is dict and canonical(value)==raw,code)
        return value
    except (ValueError,TypeError,UnicodeError,RecursionError) as exc:
        raise SnapshotError(code) from exc


def _key(st):
    return st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns


def _dir(absolute):
    normalized = _path(str(absolute))
    fd=os.open("/",os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        for part in normalized.parts[1:]:
            nextfd=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
            os.close(fd)
            fd=nextfd
        meta=os.fstat(fd)
        need(meta.st_uid==os.geteuid() and stat.S_IMODE(meta.st_mode)==0o700,"EXPLICIT_PRIVATE_DIRECTORY")
        result=fd
        fd=None
        return result
    finally:
        if fd is not None:
            os.close(fd)


def _read(fd, name, maximum):
    need(_safe_rel(name),"NON_ALLOWLISTED_PATH")
    parts=name.split("/")
    walking=os.dup(fd)
    try:
        for segment in parts[:-1]:
            nxt=os.open(segment,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=walking)
            os.close(walking)
            walking=nxt
            props=os.fstat(walking)
            need(props.st_uid==os.geteuid() and stat.S_IMODE(props.st_mode)==0o700,"NONPRIVATE_STATE_SUBDIRECTORY")
        flags=os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW|getattr(os,"O_NOATIME",0)
        item=os.open(parts[-1],flags,dir_fd=walking)
        with os.fdopen(item,"rb") as stream:
            before=os.fstat(stream.fileno())
            need(stat.S_ISREG(before.st_mode) and before.st_uid==os.geteuid()
                 and stat.S_IMODE(before.st_mode)==0o600 and 0<before.st_size<=maximum,"NONPRIVATE_STATE_FILE")
            raw=stream.read(maximum+1)
            need(len(raw)==before.st_size and _key(os.fstat(stream.fileno()))==_key(before),
                 "FILE_MUTATED_DURING_READ")
        end=os.stat(parts[-1],dir_fd=walking,follow_symlinks=False)
        need(_key(end)==_key(before),"FILE_REPLACED_DURING_READ")
        return raw,_key(before)
    finally:
        os.close(walking)


def _reference(obj, maximum, name=False):
    keys={"drive_id","size","sha256"} | ({"name"} if name else set())
    _shape(obj,keys,"REFERENCE_SCHEMA")
    need(_object(obj["drive_id"]) and type(obj["size"]) is int and 0<obj["size"]<=maximum
         and _sha(obj["sha256"]) and (not name or _safe_rel(obj["name"])),"REFERENCE_SCHEMA")


def _source(obj):
    _reference(obj,2**63-1,name=True)
    name=obj["name"]
    need(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\.parquet",name) is not None,"SOURCE_DAY")
    try:
        return date.fromisoformat(name[:-8])
    except ValueError as exc:
        raise SnapshotError("SOURCE_DAY") from exc


def _profile(raw, state, pin):
    need(_sha(pin) and digest(raw)==pin,"PROFILE_PIN")
    d=_json(raw,"PROFILE_SCHEMA")
    _shape(d,PROFILE_KEYS,"PROFILE_SCHEMA")
    need(d["schema"]=="FUTODDS_FIRST_ARCHIVE_STAGE_V1" and _path(d["workspace"])==state,"PROFILE_WORKSPACE")
    scratch=_path(d["scratch"])
    reader,writer=(_path(d[key]) for key in ("reader","writer"))
    need(_separate(scratch,state) and reader!=writer
         and all(_separate(ref,scratch) for ref in (reader,writer)),
         "PROFILE_REFERENCE_SCOPE")
    need(_source(d["source"]).isoformat()=="2025-09-29"
         and _source(d["prior_source"]).isoformat()=="2025-09-28","PROFILE_DAY")
    prior=d["prior"]
    _shape(prior,PRIOR_KEYS,"PROFILE_PREDECESSOR")
    need(prior["kind"]=="DW2_DIRECTORY","PROFILE_PREDECESSOR")
    m=prior["official_snapshot_manifest"]
    _shape(m,("path","size","sha256"),"PROFILE_OFFICIAL_MANIFEST")
    manifest_path=m["path"]
    lexical_absolute=(type(manifest_path) is str and PATH.fullmatch(manifest_path) is not None
                      and _safe_rel(manifest_path[1:]))
    need((_safe_rel(manifest_path) or lexical_absolute) and type(m["size"]) is int and m["size"]>0
         and _sha(m["sha256"]) and m["sha256"]==d["official_manifest_sha"],"PROFILE_OFFICIAL_MANIFEST")
    for key,cap in (("reconciliation",8_000_000),("partition_manifest",8_000_000),("checksums",128_000)):
        _reference(prior[key],cap)
    ids=[d[k] for k in ("destination","destination_parent","originals")]+[prior["folder"],
                        d["source"]["drive_id"],d["prior_source"]["drive_id"]]+[
                        prior[k]["drive_id"] for k in ("reconciliation","partition_manifest","checksums")]
    need(all(map(_object,ids)) and len(set(ids))==len(ids),"PROFILE_ID_ALIASES")
    return d,scratch,(reader,writer)


def _inventory(raw, pin, profile):
    need(_sha(pin) and digest(raw)==pin,"INVENTORY_PIN")
    obj=_json(raw,"INVENTORY_SCHEMA")
    _shape(obj,("files","folder","hash_source"),"INVENTORY_SCHEMA")
    rows=obj["files"]
    need(obj["folder"]==profile["originals"] and
         obj["hash_source"]=="Drive SHA-256 metadata of the original immutable blobs"
         and type(rows) is list and len(rows)==TOTAL,"INVENTORY_SCHEMA")
    files=[]
    dates=[]
    for row in rows:
        _shape(row,("file_id","name","size","expected_sha256"),"INVENTORY_SOURCE_SCHEMA")
        d={"name":row["name"],"size":row["size"],"sha256":row["expected_sha256"],"drive_id":row["file_id"]}
        dates.append(_source(d))
        files.append(d)
    need(all((b-a).days==1 for a,b in zip(dates,dates[1:])) and
         len({d["drive_id"] for d in files})==TOTAL and files[BASELINE]==profile["source"]
         and files[BASELINE-1]==profile["prior_source"],"INVENTORY_CHRONOLOGY")
    return files


def _cursor(raw, profile_pin, inventory_pin, seed):
    data=_json(raw,"CURSOR_SCHEMA")
    _shape(data,("payload","sha256"),"CURSOR_SCHEMA")
    c=data["payload"]
    _shape(c,("binding","next","predecessor_receipt"),"CURSOR_SCHEMA")
    pin=digest(canonical({"profile":profile_pin,"inventory":inventory_pin,"seed_receipt":seed}))
    need(c["binding"]==pin and digest(canonical(c))==data["sha256"] and _sha(c["predecessor_receipt"])
         and type(c["next"]) is int and BASELINE+1<=c["next"]<=TOTAL,"CURSOR_BINDING")
    return c


def _receipt(raw, source):
    o=_json(raw,"RECEIPT_SCHEMA")
    _shape(o,("status","source","manifest","integrity","certified_at"),"RECEIPT_SCHEMA")
    now=o["certified_at"]
    need(o["status"]=="VERIFIED" and o["source"]==source and type(now) in (float,int)
         and math.isfinite(now) and now>0,"RECEIPT_SOURCE_STATUS")
    _shape(o["integrity"],INTEGRITY,"RECEIPT_GATES")
    need(all(v is True for v in o["integrity"].values()),"RECEIPT_GATES")
    _reference(o["manifest"],8_000_000)
    return o


def _manifest(raw, receipt, source, prev, profile):
    ref=receipt["manifest"]
    need(len(raw)==ref["size"] and digest(raw)==ref["sha256"],"MANIFEST_READBACK_PIN")
    m=_json(raw,"MANIFEST_SCHEMA")
    _shape(m,("schema","source","gates","members","archive","previous","destination","normalization",
              "integrity"),"MANIFEST_SCHEMA")
    need(m["schema"]==FORMAT and m["source"]==source and m["previous"]==prev
         and m["destination"]==profile["destination"],"MANIFEST_BINDING")
    _shape(m["integrity"],INTEGRITY-{"MANIFEST_READBACK_PASS"},"MANIFEST_INTEGRITY")
    need(all(v is True for v in m["integrity"].values()),"MANIFEST_INTEGRITY")
    need(type(m["members"]) is list and 1<=len(m["members"])<=10000,"MANIFEST_MEMBERS")
    members={}
    for entry in m["members"]:
        _shape(entry,("name","size","sha256"),"MANIFEST_MEMBER_SCHEMA")
        name=entry["name"]
        need(_safe_rel(name) and name.casefold() not in members and type(entry["size"]) is int
             and entry["size"]>0 and _sha(entry["sha256"]),"MANIFEST_MEMBER_SCHEMA")
        members[name.casefold()]=entry
    need(members.get(source["name"])=={k:source[k] for k in ("name","size","sha256")},"MANIFEST_ORIGINAL")
    a=m["archive"]
    _shape(a,("size","sha256","segments"),"MANIFEST_ARCHIVE_SCHEMA")
    need(type(a["size"]) is int and a["size"]>0 and _sha(a["sha256"]) and type(a["segments"]) is list
         and 1<=len(a["segments"])<=20000,"MANIFEST_ARCHIVE_SCHEMA")
    offset=0
    used=set()
    for i, segment in enumerate(a["segments"]):
        _shape(segment,("index","offset","size","sha256","drive_id","name"),"SEGMENT_SCHEMA")
        _reference({k:segment[k] for k in ("size","sha256","drive_id","name")},32*1024**2,name=True)
        need(type(segment["index"]) is int and i==segment["index"] and type(segment["offset"]) is int
             and segment["offset"]==offset and segment["drive_id"] not in used
             and "/" not in segment["name"],"MANIFEST_SEGMENT_CHAIN")
        used.add(segment["drive_id"])
        offset+=segment["size"]
    need(offset==a["size"],"MANIFEST_SEGMENT_CHAIN")
    gates=m["gates"]
    _shape(gates,("intra","specialized","cross"),"SCIENCE_SCHEMA")
    intra,special,cross=(gates[k] for k in ("intra","specialized","cross"))
    need(type(intra) is dict and intra.get("status")=="MASTER_PASS_INTRA"
         and type(intra.get("gates")) is dict and all(intra["gates"].get(k) is True for k in INTRA)
         and type(special) is dict and all(special.get(k) is True for k in SPECIAL)
         and type(cross) is dict,"SCIENCE_GATES")
    passed=cross.get("CROSS_FILE_RECONSTRUCTION_PASS") is True
    no_shared=(cross.get("applicability")=="NO_SHARED_EVENTS" and type(cross.get("cross_file")) is dict
               and type(cross["cross_file"].get("shared_event_ids")) is int
               and cross["cross_file"]["shared_event_ids"]==0)
    need(passed or no_shared,"CROSS_FILE_GATES")
    return m,used


def _journal(raw, receipt, profile, source, previous_source, previous, day):
    wrapped=_json(raw,"JOURNAL_SCHEMA")
    _shape(wrapped,("data","sha256"),"JOURNAL_SCHEMA")
    j=wrapped["data"]
    need(type(j) is dict and digest(canonical(j))==wrapped["sha256"],"JOURNAL_CONTENT_PIN")
    expected={"schema":FORMAT,"folder":profile["destination"],"source":source,"first":False,
              "previous":previous,"expected_previous":previous_source,
              "scratch_layout":digest(canonical({"path":str(PurePosixPath(profile["scratch"])/day)}))}
    need(j.get("identity")==expected and j.get("receipt")==receipt and j.get("cleaned") is True
         and j.get("manifest_readback_id")==receipt["manifest"]["drive_id"],"JOURNAL_NOT_SEALED")


def _add(tar,name,raw):
    entry=tarfile.TarInfo(name)
    entry.size=len(raw)
    entry.uid=entry.gid=entry.mtime=0
    entry.mode=0o600
    tar.addfile(entry,io.BytesIO(raw))


def export(state_root,destination,*,profile_sha,inventory_sha,seed_receipt_sha,before_recheck=None):
    """Create one new exclusively published local TAR from a stable read-only prefix."""
    need(all(map(_sha,(profile_sha,inventory_sha,seed_receipt_sha))),"INDEPENDENT_PINS_REQUIRED")
    state=_path(str(state_root))
    dest=_path(str(destination))
    need(dest.suffix==".tar" and _separate(state,dest.parent),"OUTSIDE_PRIVATE_BACKUP_REQUIRED")
    fd=_dir(state)
    outfd=None
    fresh=None
    try:
        reads={}
        def get(name,limit):
            raw,props=_read(fd,name,limit)
            reads[name]=(limit,digest(raw),props)
            return raw
        profile_raw=get(PROFILE,262144)
        profile,scratch,grants=_profile(profile_raw,state,profile_sha)
        need(_separate(scratch,dest.parent) and all(_separate(dest.parent,p) for p in grants),
             "OUTSIDE_PRIVATE_BACKUP_REQUIRED")
        inventory_raw=get(INVENTORY,4_000_000)
        files=_inventory(inventory_raw,inventory_sha,profile)
        cursor_raw=get(CURSOR,8192)
        c=_cursor(cursor_raw,profile_sha,inventory_sha,seed_receipt_sha)
        outfd=_dir(dest.parent)
        need((os.fstat(fd).st_dev,os.fstat(fd).st_ino)!=(os.fstat(outfd).st_dev,os.fstat(outfd).st_ino),
             "BACKUP_DESTINATION_ALIASES_STATE")
        candidate=".futodds-dr-temp-"+secrets.token_hex(16)
        tmpfd=os.open(candidate,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=outfd)
        fresh=candidate
        named={}
        snapshot_bytes=0
        with os.fdopen(tmpfd,"w+b") as output:
            os.fchmod(output.fileno(),0o600)
            with tarfile.open(fileobj=output,mode="w",format=tarfile.USTAR_FORMAT) as backup:
                def add(name,raw):
                    nonlocal snapshot_bytes
                    snapshot_bytes+=len(raw)
                    need(snapshot_bytes<=MAX_EXPORT,"SNAPSHOT_BYTE_LIMIT")
                    _add(backup,name,raw)
                    named[name]={"size":len(raw),"sha256":digest(raw)}
                for name,raw in ((PROFILE,profile_raw),(INVENTORY,inventory_raw),(CURSOR,cursor_raw)):
                    add(name,raw)
                previous=profile["prior"]
                ids={f["drive_id"] for f in files}
                ids.update(profile[k] for k in ("destination","destination_parent","originals"))
                ids.update(profile["prior"][k]["drive_id"] for k in ("reconciliation","partition_manifest","checksums"))
                ids.add(profile["prior"]["folder"])
                journal_pins={}
                for i in range(BASELINE,c["next"]):
                    source=files[i]
                    day=source["name"][:-8]
                    receipt_name=day+"/receipt.json"
                    manifest_name=day+"/evidence/manifest.readback.json"
                    journal_name=day+"/checkpoint.json"
                    rr=get(receipt_name,262144)
                    if i==BASELINE:
                        need(digest(rr)==seed_receipt_sha,"SEED_RECEIPT_PIN")
                    if i==c["next"]-1:
                        need(digest(rr)==c["predecessor_receipt"],"CURSOR_PREDECESSOR_PIN")
                    receipt=_receipt(rr,source)
                    mr=get(manifest_name,8_000_000)
                    _,segment_ids=_manifest(mr,receipt,source,previous,profile)
                    bound=receipt["manifest"]["drive_id"]
                    need(bound not in segment_ids and bound not in ids and not ids.intersection(segment_ids),
                         "MANIFEST_OR_SEGMENT_ID_ALIAS")
                    ids.update(segment_ids)
                    ids.add(bound)
                    jr=get(journal_name,8_000_000)
                    _journal(jr,receipt,profile,source,files[i-1],previous,day)
                    journal_pins[day]=digest(jr)  # attest only; never export journal bytes
                    add(receipt_name,rr)
                    add(manifest_name,mr)
                    previous=receipt["manifest"]
                last=files[c["next"]-1]["name"]
                metadata={"schema":SCHEMA,"deployed_commit":DEPLOYED,"status":"LOCAL_STAGING_METADATA_SNAPSHOT",
                          "official_master_written":False,"remote_readback_revalidated":False,
                          "next_inventory_index":c["next"],"sealed_staging_days":c["next"]-BASELINE,
                          "last_sealed_source":last,"next_source":files[c["next"]]["name"] if c["next"]<TOTAL else None,
                          "profile_sha256":profile_sha,"inventory_sha256":inventory_sha,
                          "seed_receipt_sha256":seed_receipt_sha,"cursor_sha256":digest(cursor_raw),
                          "journal_verified_sha256":journal_pins,"files":named}
                _add(backup,"snapshot-index.json",canonical(metadata))
            output.flush()
            os.fsync(output.fileno())
            output.seek(0)
            snapshot_sha=hashlib.file_digest(output,"sha256").hexdigest()
            size=os.fstat(output.fileno()).st_size
        if before_recheck is not None:
            before_recheck()
        def recheck(name):
            limit,sha,oldprops=reads[name]
            raw,props=_read(fd,name,limit)
            need(sha==digest(raw) and props==oldprops,"STALE_DOUBLE_READ")
        recheck(CURSOR)
        for name in reads:
            if name!=CURSOR:
                recheck(name)
        recheck(CURSOR)
        for directory, opened in ((state, fd),(dest.parent, outfd)):
            checkfd=_dir(directory)
            try:
                current, original = os.fstat(checkfd), os.fstat(opened)
                need((current.st_dev,current.st_ino)==(original.st_dev,original.st_ino),
                     "STALE_DIRECTORY_REPLACEMENT")
            finally:
                os.close(checkfd)
        os.link(fresh,dest.name,src_dir_fd=outfd,dst_dir_fd=outfd,follow_symlinks=False)
        # Publication has occurred. Failure from here cannot be called a refusal.
        candidate=fresh
        fresh=None
        try:
            os.unlink(candidate,dir_fd=outfd)
            os.fsync(outfd)
        except OSError as exc:
            raise SnapshotDurabilityUnconfirmed("FINAL_LINK_CREATED_DURABILITY_UNCONFIRMED") from exc
        return {"status":"LOCAL_STAGING_METADATA_SNAPSHOT","sealed_staging_days":metadata["sealed_staging_days"],
                "next_inventory_index":c["next"],"local_snapshot_sha256":snapshot_sha,
                "snapshot_bytes":size,"master_written":False,"drive_uploaded":False}
    finally:
        if outfd is not None:
            if fresh is not None:
                os.unlink(fresh,dir_fd=outfd)
            os.close(outfd)
        os.close(fd)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("state-root","destination","profile-sha","inventory-sha","seed-receipt-sha"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    try:
        result=export(args.state_root,args.destination,profile_sha=args.profile_sha,
                      inventory_sha=args.inventory_sha,seed_receipt_sha=args.seed_receipt_sha)
    except SnapshotDurabilityUnconfirmed as exc:
        print(json.dumps({"status":"SNAPSHOT_DURABILITY_UNCONFIRMED","reason":str(exc),
                          "final_link_created":True,"safe_to_upload":False,
                          "master_written":False,"drive_uploaded":False}))
        return 3
    except (SnapshotError,OSError,ValueError,OverflowError,TypeError,KeyError) as exc:
        reason=str(exc) if isinstance(exc,SnapshotError) else type(exc).__name__
        print(json.dumps({"status":"SNAPSHOT_REFUSED","reason":reason,"master_written":False,"drive_uploaded":False}))
        return 2
    print(json.dumps(result,sort_keys=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
