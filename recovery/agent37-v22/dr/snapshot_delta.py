"""Private offline V1 snapshot delta. No publisher, filesystem extractor or credentials."""
import base64
import hashlib
import io
import json
import re
import tarfile
from datetime import date, timedelta

CAP = 128 * 1024**2
DELTA_CAP = 32 * 1024**2
INDEX = "snapshot-index.json"
CURSOR = "staged-queue-cursor.json"
SCHEMA = "FUTODDS_STAGED_DR_SNAPSHOT_V1"
DELTA = "FUTODDS_STAGED_DR_DELTA_V1"
BASE = ("profile.json", "queue-inventory.json", CURSOR)

def require(condition):
    if not condition:
        raise ValueError("SNAPSHOT_CHAIN_REFUSED")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode()

def parse(raw):
    def pairs(items):
        result = dict(items)
        require(len(items) == len(result))
        return result
    return json.loads(raw, object_pairs_hook=pairs)

def members(i):
    day = (date(2025,9,16) + timedelta(days=i)).isoformat()
    return day + "/receipt.json", day + "/evidence/manifest.readback.json"

def _tar(data):
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for name, raw in data.items():
            entry = tarfile.TarInfo(name)
            entry.mode = 0o600
            entry.size = len(raw)
            tar.addfile(entry, io.BytesIO(raw))
    return out.getvalue()

def decode_snapshot(raw, pin):
    require(type(raw) is bytes and len(raw) <= CAP + 2**20 and sha(raw) == pin)
    result = {}
    total = 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tar:
        for entry in tar:
            name = entry.name
            require(entry.isreg() and entry.mode == 0o600 and name not in result
                    and len(result) < 852 and 0 < entry.size <= CAP - total
                    and (name in (*BASE, INDEX) or re.fullmatch(
                      r"[0-9]{4}-[0-9]{2}-[0-9]{2}/(?:receipt\.json|evidence/manifest\.readback\.json)",name)))
            result[name] = tar.extractfile(entry).read()
            require(len(result[name]) == entry.size)
            total += entry.size
    idx = parse(result[INDEX])
    nxt = idx["next_inventory_index"]
    require(idx["schema"] == SCHEMA and type(nxt) is int and 14 <= nxt <= 437)
    expected = (*BASE, *(n for i in range(13,nxt) for n in members(i)), INDEX)
    require(tuple(result) == expected and idx["sealed_staging_days"] == nxt - 13
            and idx["last_sealed_source"] == members(nxt-1)[0].split("/")[0]+".parquet"
            and idx["next_source"] == (members(nxt)[0].split("/")[0]+".parquet" if nxt<437 else None)
            and idx["files"] == {n:{"size":len(result[n]),"sha256":sha(result[n])} for n in expected[:-1]}
            and idx["profile_sha256"] == sha(result[BASE[0]])
            and idx["inventory_sha256"] == sha(result[BASE[1]])
            and idx["cursor_sha256"] == sha(result[CURSOR]))
    cursor = parse(result[CURSOR])
    p = cursor["payload"]
    require(set(cursor) == {"payload","sha256"} and set(p) == {"binding","next","predecessor_receipt"}
            and cursor["sha256"] == sha(canonical(p)) and p["next"] == nxt
            and p["binding"] == sha(canonical({"profile":idx["profile_sha256"],
               "inventory":idx["inventory_sha256"],"seed_receipt":idx["seed_receipt_sha256"]}))
            and p["predecessor_receipt"] == sha(result[members(nxt-1)[0]])
            and idx["seed_receipt_sha256"] == sha(result[members(13)[0]]))
    return idx, result

def _advance(old, a, new, b):
    nxt = old["next_inventory_index"]
    require(new["next_inventory_index"] == nxt+1
            and all(b[k] == v for k,v in a.items() if k not in (CURSOR,INDEX))
            and all(new[k] == old[k] for k in ("schema","deployed_commit","profile_sha256",
                    "inventory_sha256","seed_receipt_sha256")))
    old_j = old["journal_verified_sha256"]
    new_j = new["journal_verified_sha256"]
    day = members(nxt)[0].split("/")[0]
    require(set(new_j) == set(old_j) | {day} and day not in old_j
            and all(new_j[k] == v for k,v in old_j.items())
            and all(re.fullmatch(r"[a-f0-9]{64}",v) for v in new_j.values()))
    receipt = parse(b[members(nxt)[0]])
    manifest = b[members(nxt)[1]]
    require(receipt["status"] == "VERIFIED" and receipt["manifest"]["sha256"] == sha(manifest)
            and receipt["manifest"]["size"] == len(manifest)
            and parse(manifest)["previous"] == parse(a[members(nxt-1)[0]])["manifest"])
    return (*members(nxt), CURSOR, INDEX)

def encode(previous, current, *, previous_pin, current_pin):
    """Both pins must come from independently verified observed full artifacts."""
    old,a=decode_snapshot(previous,previous_pin)
    new,b=decode_snapshot(current,current_pin)
    names=_advance(old,a,new,b)
    # Strictly reconstruct exact archive bytes; do not model equivalent metadata as custody.
    require(_tar(b) == current)
    frame={"schema":DELTA, "previous_sha":previous_pin, "current_sha":current_pin,
           "previous_cursor":old["cursor_sha256"], "current_cursor":new["cursor_sha256"],
           "next_inventory_index":new["next_inventory_index"],
           "members":{n:base64.b64encode(b[n]).decode("ascii") for n in names}}
    blob=canonical(frame)
    require(len(blob)<=DELTA_CAP)
    return blob

def apply(previous, delta, *, previous_pin, delta_pin):
    """Take a previously independently trusted chain tip and separately pinned delta."""
    require(type(delta) is bytes and len(delta)<=DELTA_CAP and sha(delta)==delta_pin)
    old,a=decode_snapshot(previous,previous_pin)
    d=parse(delta)
    require(set(d)=={"schema","previous_sha","current_sha","previous_cursor","current_cursor",
                     "next_inventory_index","members"}
            and d["schema"]==DELTA and d["previous_sha"]==previous_pin
            and d["previous_cursor"]==old["cursor_sha256"])
    nxt=old["next_inventory_index"]
    names=(*members(nxt),CURSOR,INDEX)
    require(d["next_inventory_index"]==nxt+1 and set(d["members"])==set(names))
    added={n:base64.b64decode(d["members"][n],validate=True) for n in names}
    require(sha(added[CURSOR])==d["current_cursor"])
    a[CURSOR]=added[CURSOR]
    a.pop(INDEX)
    a.update((n,added[n]) for n in (*members(nxt),INDEX))
    raw=_tar(a)
    new,b=decode_snapshot(raw,d["current_sha"])
    # Old views restored from original bytes; do not trust delta's companion index to deny a fork.
    _,original=decode_snapshot(previous,previous_pin)
    _advance(old,original,new,b)
    return raw
