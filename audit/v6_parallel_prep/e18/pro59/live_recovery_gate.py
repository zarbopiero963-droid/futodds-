"""Operational gate for resuming LIVE assessment; no API/network dependency."""
from dataclasses import dataclass
import json
import re
import sqlite3

_SHA = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True)
class Proof:
    fixture: str
    generation: int
    observed_at_ms: int
    revision: int
    evidence_sha256: str
    time_consistent: bool
    reconciled: bool
    complete_inputs: tuple[str, ...]


class RecoveryGate:
    def __init__(self, path, max_age_ms, required):
        if type(max_age_ms) is not int or max_age_ms < 1:
            raise ValueError("invalid maximum age")
        self.required = {key: frozenset(values) for key, values in required.items()}
        if not self.required or any(not v for v in self.required.values()):
            raise ValueError("each analysis needs an explicit input contract")
        self.max_age = max_age_ms
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS timeline(
          seq INTEGER PRIMARY KEY, fixture TEXT NOT NULL, kind TEXT NOT NULL,
          generation INTEGER NOT NULL, at_ms INTEGER NOT NULL, body TEXT NOT NULL)""")
        self.db.execute("CREATE INDEX IF NOT EXISTS timeline_fixture_seq ON timeline(fixture,seq DESC)")

    def _latest(self, fixture, kinds):
        marks = ','.join('?' for _ in kinds)
        return self.db.execute(
            f"SELECT kind,generation,at_ms,body FROM timeline WHERE fixture=? AND kind IN ({marks}) ORDER BY seq DESC LIMIT 1",
            (fixture, *kinds)).fetchone()

    def _add(self, fixture, kind, generation, at, body=None):
        self.db.execute("INSERT INTO timeline(fixture,kind,generation,at_ms,body) VALUES(?,?,?,?,?)",
                        (fixture, kind, generation, at, json.dumps(body or {}, sort_keys=True)))

    def connection(self, fixture, kind, at):
        if kind not in {"disconnected", "reconnecting", "connected", "process_restart"} or type(at) is not int or at < 0:
            raise ValueError("invalid connection event")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            row = self._latest(fixture, ("disconnected","reconnecting","connected","process_restart"))
            generation = row[1] if row else 0
            if row:
                if at < row[2]:
                    return generation  # earlier event may not reset current connection
                if kind == row[0]:
                    return generation
                allowed = {"disconnected":{"reconnecting"}, "reconnecting":{"connected","disconnected"},
                           "connected":{"disconnected"}, "process_restart":{"reconnecting"}}
                if kind != "process_restart" and kind not in allowed[row[0]]:
                    return generation
            if kind in {"disconnected", "connected", "process_restart"}:
                generation += 1
            self._add(fixture, kind, generation, at)
            return generation

    def process_restart(self, at):
        """At supervised startup, freeze all known fixtures until new verification."""
        fixtures = self.db.execute("SELECT DISTINCT fixture FROM timeline").fetchall()
        for (fixture,) in fixtures:
            self.connection(fixture, "process_restart", at)

    def _proof(self, fixture):
        return self._latest(fixture, ("verified", "invalidated"))

    def verify(self, fixture, proof, at):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            conn = self._latest(fixture, ("disconnected","reconnecting","connected","process_restart"))
            before = self._proof(fixture)
            valid = (conn and conn[0] == "connected" and type(proof.generation) is int
                     and proof.fixture == fixture and proof.generation == conn[1] and type(at) is int and type(proof.observed_at_ms) is int
                     and conn[2] <= proof.observed_at_ms <= at <= proof.observed_at_ms+self.max_age
                     and type(proof.revision) is int and proof.revision > 0
                     and isinstance(proof.evidence_sha256,str) and _SHA.fullmatch(proof.evidence_sha256)
                     and proof.time_consistent is True and proof.reconciled is True
                     and type(proof.complete_inputs) is tuple
                     and all(isinstance(x,str) and x for x in proof.complete_inputs))
            if before and before[1] == proof.generation:
                previous = json.loads(before[3])
                valid = valid and at >= before[2] and (
                    proof.observed_at_ms >= previous["observed_at_ms"] and proof.revision > previous["revision"])
            if not valid:
                return False
            self._add(fixture, "verified", proof.generation, at, {
                "complete_inputs":sorted(set(proof.complete_inputs)), "revision":proof.revision,
                "observed_at_ms":proof.observed_at_ms, "evidence_sha256":proof.evidence_sha256})
            return True

    def invalidate(self, fixture, generation, revision, at, reason):
        """A new revision can invalidate scientific inputs even while the transport remains online."""
        if reason not in {"source_correction", "gap", "temporal_conflict"}:
            raise ValueError("unknown reason")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            conn = self._latest(fixture, ("disconnected","reconnecting","connected","process_restart"))
            if not conn or conn[0] != "connected" or generation != conn[1] or type(at) is not int or at < conn[2]:
                return False
            latest = self._proof(fixture)
            current = json.loads(latest[3]) if latest and latest[1] == generation else {}
            if type(revision) is not int or revision <= current.get("revision", 0) or (latest and at < latest[2]):
                return False
            self._add(fixture, "invalidated", generation, at, {"reason":reason, "revision":revision,
                "observed_at_ms":current.get("observed_at_ms", conn[2])})
            return True

    def evaluate(self, fixture, now):
        conn = self._latest(fixture, ("disconnected","reconnecting","connected","process_restart"))
        evidence = self._proof(fixture)
        candidate = None
        if conn and evidence and conn[0] == "connected" and evidence[0] == "verified" and conn[1] == evidence[1] and evidence[2] <= now:
            candidate = json.loads(evidence[3])
        healthy = candidate is not None and 0 <= now-candidate["observed_at_ms"] <= self.max_age
        last = self._latest(fixture, ("verified",))
        usable = frozenset(candidate["complete_inputs"]) if healthy else frozenset()
        return {
            "last_verified_at_ms": json.loads(last[3])["observed_at_ms"] if last and last[2] <= now else None,
            "state": ("feed_unavailable" if not conn else conn[0] if conn[0] != "connected"
                      else "verification_pending" if not candidate else "synchronized" if healthy else "stale"),
            "components": {key: "enabled" if req <= usable else "awaiting_inputs" if healthy else "suspended"
                           for key,req in self.required.items()}}
