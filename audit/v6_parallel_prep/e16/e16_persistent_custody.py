"""Local synthetic-only E16 holdout custody, independent of scorer lifetime."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import hmac
import re
import sqlite3

from e16_holdout_admission import AdmissionError, _digest, _key, _utc, registration_digest
from e16_paired_freeze import MAX_FREEZE_BYTES, MAX_RELEASE_BYTES, _decode, freeze

_CUSTODY_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
_SCHEMA = """CREATE TABLE IF NOT EXISTS e16_custody_v1 (
    custody_id TEXT PRIMARY KEY NOT NULL,
    cohort_sha TEXT NOT NULL UNIQUE,
    source_sha TEXT NOT NULL,
    labels_sha TEXT NOT NULL,
    freeze_sha TEXT NOT NULL,
    registration_sha TEXT NOT NULL,
    custody_sha TEXT NOT NULL,
    commitments_sha TEXT NOT NULL,
    release_sha TEXT NOT NULL,
    consumed INTEGER NOT NULL DEFAULT 0 CHECK(consumed IN (0, 1)),
    UNIQUE(source_sha, labels_sha)
)"""


def _inputs(custody_id, receipt_bytes, expected_release_sha256, pins):
    if (type(custody_id) is not str or not _CUSTODY_ID.fullmatch(custody_id)
            or not _digest(expected_release_sha256)):
        raise AdmissionError("invalid custodian ID or release pin")
    scorer = freeze(receipt_bytes, **pins)
    receipt = _decode(receipt_bytes, MAX_FREEZE_BYTES)
    custody = receipt["custody"]
    # Fingerprint canonical scoring identities, not receipt order or a new
    # wrapper ID. A custodian must still prevent aliases across other ledgers,
    # overlapping cohorts and different source/identity namespaces.
    cohort = [
        [*key[:-2], key[-2].isoformat(), key[-1].isoformat()]
        for key in sorted({_key(row) for row in receipt["comparison"]["registration"]["cohort"]})
    ]
    binding = (registration_digest(cohort), custody["source_sha256"], custody["labels_sha256"],
               pins["expected_freeze_sha256"], pins["expected_registration_sha256"],
               pins["expected_custody_sha256"], registration_digest(pins["expected_forecast_commitments"]),
               expected_release_sha256)
    return scorer, binding, _utc(custody["release_not_before_utc"])


def _connect(database, mode):
    path = Path(database).absolute()
    connection = sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True, timeout=5.0)
    try:
        # Refuse non-durable journal settings even if the caller points to a
        # previously configured database. The approved path must be local.
        connection.execute("PRAGMA synchronous=FULL")
        if connection.execute("PRAGMA journal_mode").fetchone()[0] not in (
                "delete", "truncate", "persist", "wal"):
            raise AdmissionError("durable local SQLite journal required")
    except BaseException:
        connection.close()
        raise
    return connection


def enroll(database, custody_id, receipt_bytes, *, expected_release_sha256, **pins):
    """Custodian-only setup at a trusted private path, from independently held pins.

    No labels are accepted; the release digest is a commitment supplied by the
    custodian. Re-enrollment is never an update and cannot reset consumption.
    """
    _, binding, _ = _inputs(custody_id, receipt_bytes, expected_release_sha256, pins)
    try:
        with closing(_connect(database, "rwc")) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(_SCHEMA)
            db.execute(
                """INSERT INTO e16_custody_v1
                (custody_id, cohort_sha, source_sha, labels_sha, freeze_sha,
                 registration_sha, custody_sha, commitments_sha, release_sha)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (custody_id, *binding),
            )
    except sqlite3.IntegrityError as exc:
        raise AdmissionError("custody ID, cohort or source/labels already enrolled") from exc
    except sqlite3.Error as exc:
        raise AdmissionError("custody enrollment unavailable") from exc


def _now():
    return datetime.now(timezone.utc)


def score_once_from_custody(database, custody_id, receipt_bytes, *,
                            expected_release_sha256, open_labels, clock=_now, **pins):
    """Commit a single claim before calling a label opener (not before scoring already-open bytes).

    The local DB, clock, enrollment authority, and opener must be entrusted to
    the fixture custodian. The API does not enforce that deployment boundary.
    """
    if not callable(open_labels):
        raise AdmissionError("deferred label opener required")
    scorer, binding, boundary = _inputs(custody_id, receipt_bytes, expected_release_sha256, pins)
    now = clock()
    if not isinstance(now, datetime) or now.utcoffset() is None or now < boundary:
        raise AdmissionError("custodian release boundary has not been reached")
    try:
        # Mode rw will not create or initialize a missing ledger.
        with closing(_connect(database, "rw")) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                """SELECT cohort_sha, source_sha, labels_sha, freeze_sha,
                          registration_sha, custody_sha, commitments_sha,
                          release_sha, consumed
                   FROM e16_custody_v1 WHERE custody_id = ?""",
                (custody_id,),
            ).fetchone()
            if row is None or row[:-1] != binding:
                raise AdmissionError("custody preregistration binding mismatch")
            if row[-1] != 0:
                raise AdmissionError("custody release already consumed")
            changed = db.execute(
                "UPDATE e16_custody_v1 SET consumed=1 WHERE custody_id=? AND consumed=0",
                (custody_id,),
            )
            if changed.rowcount != 1:
                raise AdmissionError("custody claim not acquired")
        # Commit completed and connection closed. Even opener failure,
        # invalid bytes, process termination or scoring failure spends this ID.
    except sqlite3.Error as exc:
        raise AdmissionError("custody claim unavailable") from exc
    release = open_labels()
    if (type(release) is not bytes or not 1 <= len(release) <= MAX_RELEASE_BYTES
            or not hmac.compare_digest(sha256(release).hexdigest(), expected_release_sha256)):
        raise AdmissionError("independent release bytes pin mismatch")
    result = scorer(release)
    return result | {"release_proof": "ONE_ATTEMPT_PER_ENROLLED_COHORT_LOCAL_SQLITE"}
