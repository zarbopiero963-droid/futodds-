"""Offline transition journal only. No storage or publication APIs."""
import hashlib
import json
import re
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS job(
 singleton INTEGER PRIMARY KEY CHECK(singleton=1),
 legacy_id TEXT NOT NULL, legacy_sha TEXT NOT NULL, original_sha TEXT NOT NULL,
 plan BLOB NOT NULL, plan_sha TEXT NOT NULL, peak INTEGER NOT NULL,
 revision INTEGER NOT NULL, state TEXT NOT NULL,
 original_proof TEXT, science_proof TEXT, candidate_size INTEGER, candidate_sha TEXT);
"""
STEPS = {"PLANNED": "STAGED", "STAGED": "VERIFIED", "VERIFIED": "READY_LOCAL"}
class Conflict(RuntimeError): pass
class Blocked(RuntimeError): pass

def digest(value):
    return hashlib.sha256(value).hexdigest()

def validate_sha(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}",value):
        raise Blocked("Invalid SHA-256")
    return value

def budget(peak, free, reserve):
    if any(type(x) is not int or not 0 <= x < (1 << 63) for x in (peak, free, reserve)):
        raise Blocked("Invalid storage bytes")
    if peak == 0 or peak > free - reserve:
        raise Blocked("Staging duplicates exceed free less reserve")

def canonical_plan(candidate_size, candidate_sha):
    if type(candidate_size) is not int or not 0 < candidate_size < (1 << 63):
        raise Blocked("Invalid candidate size")
    return json.dumps({"candidate_size": candidate_size, "candidate_sha": validate_sha(candidate_sha)},
                      sort_keys=True, separators=(",", ":")).encode("ascii")

def decode_plan(plan):
    try:
        data = json.loads(plan)
        candidate = data["candidate_size"], data["candidate_sha"]
        if canonical_plan(*candidate) != plan:
            raise Blocked("Noncanonical plan bytes")
        return candidate
    except (ValueError, KeyError, TypeError, UnicodeError) as exc:
        raise Blocked("Invalid plan bytes") from exc

class Journal:
    def __init__(self, path, *, readonly=False):
        if readonly:
            from pathlib import Path
            path = Path(path).resolve().as_uri() + "?mode=ro"
        self.db = sqlite3.connect(path, uri=readonly, isolation_level=None, timeout=.05)
        self.db.row_factory = sqlite3.Row
        if not readonly:
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    def read(self):
        row = self.db.execute("SELECT * FROM job").fetchone()
        if row is not None:
            if digest(row["plan"]) != row["plan_sha"]:
                raise Blocked("Stored plan SHA-256 mismatch")
            candidate = decode_plan(row["plan"])
            proofs = tuple(row)[-4:]
            if row["state"] not in ("PLANNED", "STAGED", "VERIFIED", "READY_LOCAL") or (
                ("PLANNED", "STAGED", "VERIFIED", "READY_LOCAL")[row["revision"]]
                if 0 <= row["revision"] <= 3 else None
            ) != row["state"]:
                raise Blocked("Stored state/revision mismatch")
            if row["state"] in ("VERIFIED", "READY_LOCAL"):
                if proofs[0] != row["original_sha"] or proofs[2:] != candidate:
                    raise Blocked("Stored verification does not bind planned artifact and original")
                validate_sha(proofs[1])
            elif proofs != (None, None, None, None):
                raise Blocked("Premature verification evidence")
        return row

    def _commit(self, change, hook):
        try:
            self.db.execute("BEGIN IMMEDIATE")
            result = change()
            if hook is not None:
                hook()
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        return result

    def admit(self, legacy_id, legacy_sha, original_sha, plan, plan_sha, *,
              peak, free, reserve, hook=None):
        if not isinstance(legacy_id,str) or not legacy_id.strip():
            raise Blocked("Missing legacy identifier")
        for value in (legacy_sha, original_sha, plan_sha):
            validate_sha(value)
        if not isinstance(plan, bytes) or not plan or digest(plan) != plan_sha:
            raise Blocked("Plan byte mismatch")
        if type(peak) is not int or not 0 < peak < (1 << 63):
            raise Blocked("Invalid peak")
        candidate_size, _ = decode_plan(plan)
        if peak < candidate_size:
            raise Blocked("Peak understates candidate package bytes")
        identity = (legacy_id, legacy_sha, original_sha, plan, plan_sha, peak)
        def change():
            row = self.read()
            if row is not None:
                if tuple(row)[1:7] != identity:
                    raise Conflict("Immutable admission changed")
                return row["revision"]
            budget(peak,free,reserve)
            self.db.execute("INSERT INTO job VALUES(1,?,?,?,?,?,?,0,'PLANNED',NULL,NULL,NULL,NULL)", identity)
            return 0
        return self._commit(change,hook)

    def advance(self, revision, target, *, plan_sha, free=None, reserve=None,
                observed_original_sha=None, scientific_status=None,
                scientific_report=None, candidate_readback=None, hook=None):
        if type(revision) is not int or revision < 0:
            raise Conflict("Invalid revision")
        validate_sha(plan_sha)
        proof = (None,None,None,None)
        if target == "VERIFIED":
            validate_sha(observed_original_sha)
            if scientific_status != "PASS" or not isinstance(scientific_report,bytes) or not scientific_report:
                raise Blocked("Independent scientific evidence required")
            if not isinstance(candidate_readback, tuple) or len(candidate_readback) != 2:
                raise Blocked("Independent candidate readback size and SHA required")
            size, sha = candidate_readback
            canonical_plan(size, sha)
            proof = observed_original_sha, digest(scientific_report), size, sha
        elif any(x is not None for x in (observed_original_sha,scientific_status,scientific_report,candidate_readback)):
            raise Blocked("Proof accepted only at verification")
        def change():
            row=self.read()
            if row is None or row["plan_sha"] != plan_sha:
                raise Conflict("Missing job or wrong plan")
            if target == "VERIFIED":
                if proof[0] != row["original_sha"]:
                    raise Blocked("Original byte SHA-256 mismatch")
                if proof[2:] != decode_plan(row["plan"]):
                    raise Blocked("Candidate readback does not match planned bytes")
            if row["revision"] == revision+1 and row["state"] == target:
                if target == "VERIFIED" and tuple(row)[-4:] != proof:
                    raise Conflict("Verification replay changed proof")
                return revision+1
            if row["revision"] != revision or STEPS.get(row["state"]) != target:
                raise Conflict("Stale revision or illegal transition")
            if target == "STAGED":
                budget(row["peak"],free,reserve)
            retained = proof if target == "VERIFIED" else tuple(row)[-4:]
            cursor=self.db.execute("UPDATE job SET revision=revision+1,state=?,original_proof=?,science_proof=?,candidate_size=?,candidate_sha=? WHERE singleton=1 AND revision=?",
                                   (target,*retained,revision))
            if cursor.rowcount != 1:
                raise Conflict("Compare-and-swap failed")
            return revision+1
        return self._commit(change,hook)
