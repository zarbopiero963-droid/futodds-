"""Local-only DR sidecar controller. Injected adapters; no network, production or MASTER."""
from contextlib import contextmanager
from datetime import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

SCHEMA = "FUTODDS_DR_SIDECAR_V1"
HEX = re.compile(r"[a-f0-9]{64}")
OBJECT = re.compile(r"[A-Za-z0-9_-]{1,256}")
MAX_GENERATION = 437
MAX_ARTIFACT_BYTES = 64 * 1024**2
MAX_JOURNAL_BYTES = 64 * 1024
DESCRIPTOR = {"generation", "cursor_sha256", "previous_cursor_sha256", "artifact_sha256", "size"}
HEAD = {"generation", "cursor_sha256"}
REMOTE = {"object_id", "artifact_sha256", "size"}


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),
                                     allow_nan=False).encode()).hexdigest()


def _sha(value):
    return type(value) is str and HEX.fullmatch(value) and value != "0"*64


def _closed(obj, keys):
    if type(obj) is not dict or set(obj) != keys:
        raise ValueError("invalid closed sidecar schema")


def _generation(value):
    return type(value) is int and 0 <= value <= MAX_GENERATION


def _head(head):
    _closed(head, HEAD)
    if not (_generation(head["generation"]) and _sha(head["cursor_sha256"])):
        raise ValueError("invalid cursor anchor")


def _descriptor(desc):
    _closed(desc, DESCRIPTOR)
    if (not _generation(desc["generation"]) or desc["generation"] == 0
            or not all(_sha(desc[k]) for k in ("cursor_sha256","previous_cursor_sha256","artifact_sha256"))
            or desc["cursor_sha256"] == desc["previous_cursor_sha256"]
            or type(desc["size"]) is not int or not 1 <= desc["size"] <= MAX_ARTIFACT_BYTES):
        raise ValueError("invalid artifact descriptor")


def _remote(receipt, desc):
    _closed(receipt, REMOTE)
    if (type(receipt["object_id"]) is not str or not OBJECT.fullmatch(receipt["object_id"])
            or receipt["artifact_sha256"] != desc["artifact_sha256"]
            or type(receipt["size"]) is not int or receipt["size"] != desc["size"]):
        raise ValueError("remote readback disagrees with bound artifact")


def _state(state):
    _closed(state, {"schema","head","pending","last_backup","seen_cursor_sha256","gap_ranges"})
    if state["schema"] != SCHEMA:
        raise ValueError("invalid journal version")
    _head(state["head"])
    seen = state["seen_cursor_sha256"]
    if (type(seen) is not list or not 1 <= len(seen) <= state["head"]["generation"]+1
            or not all(_sha(v) for v in seen) or len(set(seen)) != len(seen)
            or seen[-1] != state["head"]["cursor_sha256"]):
        raise ValueError("invalid cursor history")
    gaps = state["gap_ranges"]
    if (type(gaps) is not list or len(gaps) > MAX_GENERATION
            or any(type(x) is not list or len(x) != 2 or not all(map(_generation,x))
                   or not 1 <= x[0] <= x[1] < state["head"]["generation"] for x in gaps)
            or any(a[1] >= b[0] for a,b in zip(gaps,gaps[1:]))):
        raise ValueError("invalid historical backup gap record")
    row = state["last_backup"]
    if row is not None:
        _closed(row, {"descriptor","readback"})
        desc = row["descriptor"]
        _descriptor(desc)
        _remote(row["readback"], desc)
        if {k:desc[k] for k in HEAD} != state["head"]:
            raise ValueError("last backup is not the committed cursor")
    if state["pending"] is not None:
        pending = state["pending"]
        _closed(pending,{"descriptor","object_id"})
        _next(state["head"], pending["descriptor"])
        if pending["descriptor"]["cursor_sha256"] in seen:
            raise ValueError("cursor digest already committed")
        if pending["object_id"] is not None and (type(pending["object_id"]) is not str
                                                  or not OBJECT.fullmatch(pending["object_id"])):
            raise ValueError("invalid pending object")


def _next(head, desc):
    _descriptor(desc)
    if (desc["generation"] != head["generation"] + 1
            or desc["previous_cursor_sha256"] != head["cursor_sha256"]):
        raise ValueError("gap, duplicate or wrong cursor predecessor")


def initial(anchor):
    """Anchor must have been authenticated by the caller; never infer or backdate it."""
    _head(anchor)
    return {"schema":SCHEMA, "head":dict(anchor), "pending":None, "last_backup":None,
            "seen_cursor_sha256":[anchor["cursor_sha256"]],"gap_ranges":[]}


def advance(journal, exporter, publisher, readback):
    """Advance at most one generation. All exporters/publishers/readers are injected.

    exporter(next_generation, predecessor) returns None if not available or an
    immutable descriptor with durable artifact bytes; it cannot skip forward.
    publisher(stable_intent_key, descriptor) returns an object ID or None when
    pending/uncertain. Publisher MUST retain its own private reservation and
    replay/resume only that exact object, never create another on timeout, and
    must reject changed/absent artifact bytes. A newly issued request after a
    crash is permitted only through that already durable reservation or an
    independently proven unsent intent. Never derive progress from object names.
    readback(object ID, descriptor) must use an independent read-only path and
    validate destination, exact bytes and SHA. It returns None if uncertain.
    No secrets, token paths, upload URLs or worker state handles belong here.
    """
    with journal.locked():
        state = journal.load()
        _state(state)
        head, pending = state["head"], state["pending"]
        if pending is None:
            if head["generation"] >= MAX_GENERATION:
                return "AT_LIMIT"
            desc = exporter(head["generation"]+1, head["cursor_sha256"])
            if desc is None:
                return "NO_SEALED_GENERATION"
            _descriptor(desc)
            if desc["generation"] > head["generation"]+1:
                return "BACKUP_GAP_EXPLICIT_FULL_SNAPSHOT_REQUIRED"
            _next(head,desc)
            if desc["cursor_sha256"] in state["seen_cursor_sha256"]:
                raise ValueError("cursor digest already committed")
            pending = {"descriptor":dict(desc),"object_id":None}
            journal.save({**state,"pending":pending})
        desc = pending["descriptor"]
        object_id = pending["object_id"]
        if object_id is None:
            key = digest({"schema":SCHEMA,"artifact":desc})
            object_id = publisher(key, dict(desc))
            if object_id is None:
                return "PENDING_EXACT_UPLOAD"
            if type(object_id) is not str or not OBJECT.fullmatch(object_id):
                raise ValueError("invalid backup object reference")
            journal.save({**state,"pending":{"descriptor":desc,"object_id":object_id}})
        confirmed = readback(object_id,dict(desc))
        if confirmed is None:
            return "PENDING_INDEPENDENT_READBACK"
        _remote(confirmed,desc)
        if confirmed["object_id"] != object_id:
            raise ValueError("independent readback used a different object")
        if state["last_backup"] and ("object_id" in state["last_backup"]["readback"]
                and object_id == state["last_backup"]["readback"]["object_id"]):
            raise ValueError("previous backup object reused for a new generation")
        journal.save({"schema":SCHEMA,"head":{k:desc[k] for k in HEAD},"pending":None,
                      "last_backup":{"descriptor":desc,"readback":confirmed},
                      "seen_cursor_sha256":[*state["seen_cursor_sha256"],desc["cursor_sha256"]],
                      "gap_ranges":state["gap_ranges"]})
        return "OBSERVED_INDEPENDENT_BACKUP"

def accept_verified_full_gap(journal, descriptor, object_id, read_full_snapshot):
    """Explicit catch-up after an externally uploaded, complete observed snapshot.

    Will never publish. Independent reader must verify actual full prefix, exact
    object bytes, SHA, inventory and bound anchor, not just remote metadata.
    Historical missing per-day objects stay marked as gaps after data is safe.
    """
    with journal.locked():
        state = journal.load()
        _state(state)
        if state["pending"] is not None:
            raise ValueError("resolve exact pending object before gap catch-up")
        head = state["head"]
        _descriptor(descriptor)
        if (descriptor["generation"] <= head["generation"]+1
                or descriptor["previous_cursor_sha256"] != head["cursor_sha256"]
                or descriptor["cursor_sha256"] in state["seen_cursor_sha256"]
                or type(object_id) is not str or not OBJECT.fullmatch(object_id)):
            raise ValueError("invalid explicit gap snapshot")
        confirmed = read_full_snapshot(object_id,dict(descriptor),dict(head))
        if confirmed is None:
            return "BACKUP_GAP_PENDING_FULL_SNAPSHOT_READBACK"
        _remote(confirmed,descriptor)
        if confirmed["object_id"] != object_id or (state["last_backup"]
                and object_id == state["last_backup"]["readback"]["object_id"]):
            raise ValueError("invalid independently verified gap snapshot object")
        journal.save({"schema":SCHEMA,"head":{k:descriptor[k] for k in HEAD},"pending":None,
                      "last_backup":{"descriptor":dict(descriptor),"readback":confirmed},
                      "seen_cursor_sha256":[*state["seen_cursor_sha256"],descriptor["cursor_sha256"]],
                      "gap_ranges":[*state["gap_ranges"],
                                    [head["generation"]+1,descriptor["generation"]-1]]})
        return "OBSERVED_FULL_SNAPSHOT_HISTORICAL_BACKUP_GAP_RETAINED"


def _time(stamp):
    if type(stamp) is not str or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z",stamp):
        raise ValueError("lag observation must use UTC seconds")
    return datetime.fromisoformat(stamp[:-1]+"+00:00")


def backup_lag(*, sealed_generation, confirmed_generation, observed_utc, previous_detections,
               confirmed_alerts):
    """Pure lag projection. Caller must persist detections + accepted alert acknowledgments.

    confirmed_generation comes from an independently checked exact remote
    pin, never a listing or optimistic upload. confirmed_alerts only contains
    notifications whose delivery was verified; unacknowledged gaps reappear.
    Generation numbers are inventory sequences, not substitution for ISO dates;
    the caller can map them through the independently pinned inventory.
    """
    now = _time(observed_utc)
    if (not _generation(sealed_generation) or not _generation(confirmed_generation)
            or confirmed_generation > sealed_generation or type(previous_detections) is not dict
            or type(confirmed_alerts) is not list or len(previous_detections) > MAX_GENERATION
            or len(confirmed_alerts) > MAX_GENERATION or any(not _generation(i) for i in confirmed_alerts)
            or any(not _generation(i) or _time(t) > now for i,t in previous_detections.items())):
        raise ValueError("invalid backup lag observation")
    unbacked = list(range(confirmed_generation+1,sealed_generation+1))
    first = {i:previous_detections.get(i,observed_utc) for i in unbacked}
    already = set(confirmed_alerts)
    return {"sealed_generation":sealed_generation,"confirmed_backup_generation":confirmed_generation,
            "unbacked_generations":unbacked,"lag_count":len(unbacked),
            "oldest_unbacked_generation":unbacked[0] if unbacked else None,
            "oldest_detected_utc":min(first.values()) if first else None,
            "first_detected_by_generation":first,
            "needs_alert":[i for i in unbacked if i not in already]}


class DirectoryJournal:
    """Atomic fsync+rename journal for a private sidecar directory, never worker lock."""
    def __init__(self, path):
        self.root = Path(path)
        st = self.root.lstat()
        if (not stat.S_ISDIR(st.st_mode) or st.st_uid != os.geteuid()
                or st.st_mode & 0o077):
            raise ValueError("sidecar directory not private")
        if any((self.root/name).exists() for name in ("profile.json", "queue-inventory.json",
                                                     "staged-queue-cursor.json", "MASTER_CHECKPOINT.json")):
            raise ValueError("sidecar cannot use worker or MASTER directory")
        self.state_path = self.root/"backup_state.json"

    @contextmanager
    def locked(self):
        fd = os.open(self.root/"backup_state.lock",os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
        try:
            st = os.fstat(fd)
            if not stat.S_ISREG(st.st_mode) or st.st_uid != os.geteuid() or st.st_mode & 0o077:
                raise ValueError("invalid sidecar-only lock")
            fcntl.flock(fd,fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def load(self):
        fd = os.open(self.state_path,os.O_RDONLY|os.O_NOFOLLOW)
        with os.fdopen(fd,"rb") as f:
            st = os.fstat(f.fileno())
            if (not stat.S_ISREG(st.st_mode) or st.st_uid != os.geteuid()
                    or st.st_mode & 0o077 or not 1 <= st.st_size <= MAX_JOURNAL_BYTES):
                raise ValueError("invalid sidecar journal")
            raw = f.read(MAX_JOURNAL_BYTES+1)
        if len(raw) != st.st_size:
            raise ValueError("unexpected sidecar size")
        body = json.loads(raw)
        _closed(body,{"payload","sha256"})
        if digest(body["payload"]) != body["sha256"]:
            raise ValueError("sidecar journal hash mismatch")
        _state(body["payload"])
        return body["payload"]

    def initialize(self, anchor):
        with self.locked():
            if os.path.lexists(self.state_path):
                raise ValueError("sidecar already initialized")
            self.save(initial(anchor))

    def save(self, payload):
        _state(payload)
        data = (json.dumps({"payload":payload,"sha256":digest(payload)},sort_keys=True,
                           separators=(",",":"))+"\n").encode()
        with tempfile.NamedTemporaryFile(dir=self.root,delete=False) as f:
            path = Path(f.name)
            try:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
                os.replace(path,self.state_path)
                fd = os.open(self.root,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
            finally:
                path.unlink(missing_ok=True)
