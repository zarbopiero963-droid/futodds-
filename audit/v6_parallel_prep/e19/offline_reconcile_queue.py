"""Bounded synthetic queue. No provider, network, scheduler, promotion or forecast."""
from argparse import ArgumentParser
from contextlib import contextmanager, closing
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat

from collector_policy import plan

_SCOPE = "E19_SYNTHETIC_OFFLINE_QUEUE_V1"
_SHA = re.compile(r"[a-f0-9]{64}")
_ID = re.compile(r"SYNTHETIC_[A-Z0-9_]{1,48}")
_VERSION = re.compile(r"[a-z0-9][a-z0-9._-]{0,31}")
_MAX_JOBS = 256
_MAX_EVENTS = 10_000
_INTAKE = {"scope","source_sha256","version","item","identity_candidates"}
_SOURCES = (
    "CREATE TABLE IF NOT EXISTS policy (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS jobs (key TEXT PRIMARY KEY, body TEXT NOT NULL, state TEXT NOT NULL,"
    " UNIQUE(body))",
    "CREATE TABLE IF NOT EXISTS journal (seq INTEGER PRIMARY KEY, key TEXT NOT NULL REFERENCES jobs(key),"
    " kind TEXT NOT NULL, at INTEGER NOT NULL, value TEXT NOT NULL, reservation INTEGER, UNIQUE(reservation))",
    "CREATE TABLE IF NOT EXISTS receipts (key TEXT PRIMARY KEY REFERENCES jobs(key),"
    " reservation INTEGER NOT NULL REFERENCES journal(seq), sha256 TEXT NOT NULL)"
)


def encode(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(x):
    return hashlib.sha256(encode(x).encode()).hexdigest()


def intake_key(f):
    if (type(f) is not dict or set(f)!=_INTAKE or f["scope"]!=_SCOPE
            or type(f["item"]) is not str or not _ID.fullmatch(f["item"])
            or type(f["source_sha256"]) is not str or not _SHA.fullmatch(f["source_sha256"])
            or type(f["version"]) is not str or not _VERSION.fullmatch(f["version"])):
        raise ValueError("unapproved synthetic intake shape")
    candidates=f["identity_candidates"]
    if (type(candidates) is not list or len(candidates)>8
            or any(type(i) is not str or not _ID.fullmatch(i) for i in candidates)):
        raise ValueError("unapproved synthetic candidates")
    key=digest([_SCOPE,f["source_sha256"],f["version"],f["item"]])
    # Even duplicate appearances of a candidate are ambiguous for this exact input.
    return key,("PENDING" if len(candidates)==1 else "QUARANTINED_AMBIGUOUS_IDENTITY")


def now_check(now):
    if type(now) is not int or not 1 <= now <= 253402300000:
        raise ValueError("explicit bounded clock required")


class Queue:
    def __init__(self, path, *, cap=4, window=60, lease=20):
        if any(type(x) is not int or not 1 <= x <= 3600 for x in (cap,window,lease)):
            raise ValueError("invalid bounded queue policy")
        if not stat.S_ISDIR(path.parent.lstat().st_mode) or path.parent.lstat().st_mode & 0o077:
            raise ValueError("owner-only parent required")
        try:
            fd=os.open(path, os.O_CREAT|os.O_EXCL|os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        self.path=path
        self.cap,self.window,self.lease=cap,window,lease
        with self.tx() as c:
            for d in _SOURCES:
                c.execute(d)
            for table in ("policy","jobs","journal","receipts"):
                for verb in ("UPDATE","DELETE"):
                    c.execute(f"CREATE TRIGGER IF NOT EXISTS {table}_{verb} BEFORE {verb} ON {table}"
                              " BEGIN SELECT RAISE(ABORT,'offline evidence is immutable'); END")
            p=encode([_SCOPE,cap,window,lease])
            c.execute("INSERT OR IGNORE INTO policy VALUES(1,?)",(p,))
            if c.execute("SELECT body FROM policy WHERE id=1").fetchone()!=(p,):
                raise ValueError("queue policy cannot change without a new ledger")

    @contextmanager
    def tx(self):
        st=self.path.lstat()
        if not stat.S_ISREG(st.st_mode) or st.st_mode & 0o077:
            raise ValueError("owner-only queue required")
        with closing(sqlite3.connect(self.path)) as c,c:
            c.execute("PRAGMA foreign_keys=ON")
            c.execute("PRAGMA synchronous=FULL")
            c.execute("BEGIN IMMEDIATE")
            yield c

    def enqueue(self,f):
        k,s=intake_key(f)
        payload=encode(f)
        with self.tx() as c:
            prior=c.execute("SELECT body,state FROM jobs WHERE key=?",(k,)).fetchone()
            if prior is not None:
                if prior != (payload,s):
                    raise ValueError("source/version/item envelope changed")
                return k,s,False
            if c.execute("SELECT count(*) FROM jobs").fetchone()[0]>=_MAX_JOBS:
                raise ValueError("job bound exceeded")
            c.execute("INSERT INTO jobs VALUES(?,?,?)",(k,payload,s))
        return k,s,True

    def _plan(self,c,key,now):
        now_check(now)
        events=c.execute("SELECT key,kind,at,value FROM journal ORDER BY seq LIMIT ?",
                         (_MAX_EVENTS+1,)).fetchall()
        latest=events[-1][2] if events else 0
        if now<latest:
            raise ValueError("clock runs behind ledger")
        return plan(key, tuple((k,s,a,json.loads(v)) for k,s,a,v in events),
                    now, self.cap,self.window)

    def _append(self,c,key,state,at,value=None,reservation=None):
        if c.execute("SELECT count(*) FROM journal").fetchone()[0]>=_MAX_EVENTS:
            raise ValueError("journal bound exceeded")
        return c.execute("INSERT INTO journal(key,kind,at,value,reservation) VALUES(?,?,?,?,?)",
                         (key,state,at,encode(value),reservation)).lastrowid

    def reserve(self,key,now):
        with self.tx() as c:
            state=c.execute("SELECT state FROM jobs WHERE key=?",(key,)).fetchone()
            if state is None:
                raise ValueError("unknown job")
            if state[0]!="PENDING":
                return state[0],None
            kind,when=self._plan(c,key,now)
            if kind!="ELIGIBLE_OFFLINE":
                return kind,when
            return "REQUESTED",self._append(c,key,"REQUESTED",now)

    def _lease(self,c,key):
        return c.execute("SELECT seq,kind,at FROM journal WHERE key=? ORDER BY seq DESC LIMIT 1",
                         (key,)).fetchone()

    def expire(self,key,now):
        """Recover abandoned synthetic work only; external dispatch may not use this."""
        with self.tx() as c:
            current=c.execute("SELECT state FROM jobs WHERE key=?",(key,)).fetchone()
            if current is None or current[0]!="PENDING":
                return False
            state,_=self._plan(c,key,now)
            last=self._lease(c,key)
            if state!="REQUESTED" or last is None or now-last[2]<self.lease:
                return False
            self._append(c,key,"TRANSIENT",now,1,last[0])
            return True

    def complete(self,key,token,now,outcome,*,delay=None):
        if (type(token) is not int or token<1 or type(outcome) is not str
                or outcome not in {"VERIFIED","REJECTED","TRANSIENT","THROTTLED"}):
            raise ValueError("bad synthetic completion")
        retry=outcome in {"TRANSIENT","THROTTLED"}
        if (retry and (type(delay) is not int or not 1<=delay<=86400)) or (not retry and delay is not None):
            raise ValueError("bad synthetic delay")
        with self.tx() as c:
            state,_=self._plan(c,key,now)
            job=c.execute("SELECT body,state FROM jobs WHERE key=?",(key,)).fetchone()
            if job is None or job[1]!="PENDING":
                raise ValueError("job cannot complete")
            receipt=digest({"scope":_SCOPE,"result":"SYNTHETIC_NO_PROVIDER_PAYLOAD",
                            "intake":json.loads(job[0])}) if outcome=="VERIFIED" else delay
            old=c.execute("SELECT key,kind,value FROM journal WHERE reservation=?",(token,)).fetchone()
            if old:
                if old!=(key,outcome,encode(receipt)):
                    raise ValueError("stale or contradictory completion")
                return outcome,receipt,False
            last=self._lease(c,key)
            if (state!="REQUESTED" or last is None or token!=last[0]
                    or now-last[2]>=self.lease):
                raise ValueError("expired or foreign reservation")
            self._append(c,key,outcome,now,receipt,token)
            if outcome=="VERIFIED":
                c.execute("INSERT INTO receipts VALUES(?,?,?)",(key,token,receipt))
            return outcome,receipt,True

    def tick(self,now,*,max_jobs=4):
        """Tick finite synthetic tasks; scheduling a loop is deliberately out of scope."""
        now_check(now)
        if type(max_jobs) is not int or not 1<=max_jobs<=32:
            raise ValueError("invalid tick bound")
        with self.tx() as c:
            keys=[k for k, in c.execute("SELECT key FROM jobs WHERE state='PENDING' ORDER BY key")]
        completed=expired=0
        for key in keys:
            expired+=self.expire(key,now)
            state,token=self.reserve(key,now)
            if state=="REQUESTED" and token is not None:
                self.complete(key,token,now,"VERIFIED")
                completed+=1
                if completed==max_jobs:
                    break
        return {"scope":_SCOPE,"completed":completed,"expired_synthetic":expired,
                "operational_h24":False,"production_writes":False}

    def state(self,key,now):
        with self.tx() as c:
            state=c.execute("SELECT state FROM jobs WHERE key=?",(key,)).fetchone()
            if state is None:
                raise ValueError("unknown job")
            if state[0]!="PENDING":
                return state[0],None
            return self._plan(c,key,now)


def synthetic(n=1,*,version="v1",candidates=None):
    if candidates is None:
        candidates=[f"SYNTHETIC_MATCH_{n}"]
    return {"scope":_SCOPE,"source_sha256":"a"*64,"version":version,"item":f"SYNTHETIC_ROW_{n}",
            "identity_candidates":candidates}


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--db",type=Path,required=True)
    parser.add_argument("--now",type=int,required=True)
    parser.add_argument("--demo",action="store_true",required=True)
    a=parser.parse_args()
    try:
        q=Queue(a.db)
        admitted=q.enqueue(synthetic())
        quarantined=q.enqueue(synthetic(2,candidates=["SYNTHETIC_A","SYNTHETIC_B"]))
        result=q.tick(a.now)
        print(encode(dict(result, new_jobs=int(admitted[2])+int(quarantined[2]), quarantine=1)))
    except (OSError,ValueError,sqlite3.Error):
        parser.exit(2,"offline queue refused invalid or inconsistent input\n")


if __name__=="__main__":
    main()
