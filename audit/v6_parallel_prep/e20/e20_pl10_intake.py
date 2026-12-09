"""Private, chronological PL10 admission inventory. Never reads outcomes or predicts."""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
from hashlib import file_digest, sha256
import hmac
import json
import os
from pathlib import Path
import re
import resource
import sqlite3
import stat
import time

_FIELDS = ("kickoff", "match_entity_id", "source_zip", "source_member", "source_row_num")
_ZONE = timezone.utc
_EPOCH = datetime(1970, 1, 1, tzinfo=_ZONE)
_UNITS = {"s": 0, "ms": 3, "us": 6, "ns": 9}
_SHA = re.compile(r"[a-f0-9]{64}")
_SCOPE = "PREMATCH_PL10_PRIVATE_INTAKE_NOT_PIT_NO_FORECAST_NO_LABEL_READ"
_TABLES = {
    "sources": "(id TEXT PRIMARY KEY, sha TEXT UNIQUE NOT NULL, total INTEGER NOT NULL, "
               "blocks INTEGER NOT NULL, first_ties INTEGER NOT NULL, last_ties INTEGER NOT NULL)",
    "blocks": "(source TEXT NOT NULL REFERENCES sources(id), n INTEGER NOT NULL, month TEXT NOT NULL, "
              "rows INTEGER NOT NULL, sha TEXT NOT NULL, PRIMARY KEY(source,n))",
    "cards": "(source TEXT NOT NULL, block INTEGER NOT NULL, ordinal INTEGER NOT NULL, "
             "clock TEXT, fixture TEXT, locator TEXT, flags INTEGER NOT NULL, "
             "PRIMARY KEY(source,ordinal), FOREIGN KEY(source,block) REFERENCES blocks(source,n))",
    "done": "(source TEXT PRIMARY KEY REFERENCES sources(id), summary TEXT NOT NULL)",
}


def stable(x):
    return json.dumps(x, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def source_identity(file):
    s = os.fstat(file.fileno())
    return s.st_ino, s.st_size, s.st_ctime_ns, s.st_mtime_ns


def open_regular(path, max_size):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    f = os.fdopen(fd, "rb")
    s = os.fstat(f.fileno())
    if not stat.S_ISREG(s.st_mode) or not 0 < s.st_size <= max_size:
        f.close()
        raise ValueError("unqualified file type or size")
    return f


def private(path):
    if path.is_symlink() or not path.is_dir() or path.stat().st_mode & 0o077:
        raise ValueError("private directory with mode 0700 required")


def describe_clock(tick, digits):
    if tick is None:
        return None
    sec, frac = divmod(tick, 10**digits)
    stamp = (_EPOCH + timedelta(seconds=sec)).replace(tzinfo=None).isoformat()
    return stamp + (f".{frac:0{digits}d}" if digits else "") + "Z"


def scan(archive, keyed, source):
    import pyarrow as pa
    import pyarrow.parquet as pq

    part = pq.ParquetFile(archive)
    if not set(_FIELDS) <= set(part.schema_arrow.names) or part.metadata.num_rows > 600_000:
        raise ValueError("missing required columns or row limit exceeded")
    typ = part.schema_arrow.field("kickoff").type
    if not pa.types.is_timestamp(typ) or typ.unit not in _UNITS or typ.tz is None:
        raise ValueError("unorderable PL10 clock; aware Arrow timestamp required")
    digits = _UNITS[typ.unit]
    rows = []
    fixtures = Counter()
    locators = Counter()

    def usable(value):
        return type(value) is str and 0 < len(value) <= 1024 and bool(value.strip())

    for batch in part.iter_batches(batch_size=8192, columns=list(_FIELDS), use_threads=False):
        cols = [batch.column(0).cast(pa.int64()).to_pylist()]
        cols.extend(batch.column(i).to_pylist() for i in range(1, len(_FIELDS)))
        for tick, fixture, zip_name, member, number in zip(*cols, strict=True):
            ordinal = len(rows)
            key = keyed("provisional-fixture", [source, fixture]) if usable(fixture) else None
            locator = (keyed("source-locator", [source, zip_name, member, number])
                       if usable(zip_name) and usable(member) and type(number) is int and number >= 0
                       else None)
            if key:
                fixtures[key] += 1
            if locator:
                locators[locator] += 1
            rows.append((tick, ordinal, key, locator))
    if len(rows) != part.metadata.num_rows:
        raise ValueError("incomplete projection")
    rows.sort(key=lambda x: (x[0] is None, x[0] if x[0] is not None else 0, x[1]))
    clock_counts = Counter(tick for tick, *_ in rows if tick is not None)
    partitions = {}
    stats = Counter()
    prior_tick = prior_clock = None
    for tick, ordinal, key, locator in rows:
        if tick != prior_tick:
            prior_tick, prior_clock = tick, describe_clock(tick, digits)
        stamp = prior_clock
        month = stamp[:7] if stamp else "UNORDERED"
        # Flags are independent: missing fixture, repeated fixture, missing source
        # locator, repeated source locator, missing clock, warmup (earliest tie).
        bits = (key is None, bool(key and fixtures[key] > 1), locator is None,
                bool(locator and locators[locator] > 1), tick is None,
                bool(clock_counts and tick is not None and tick == rows[0][0]))
        flags = sum(1 << i for i, bad in enumerate(bits) if bad)
        for label, bad in zip(("identity_missing", "identity_ambiguous", "locator_missing",
                               "locator_repeated", "schedule_missing", "warmup"), bits, strict=True):
            stats[label] += bad
        partitions.setdefault(month, []).append((ordinal, stamp, key, locator, flags))
    stats.update({"distinct_provisional_ids": len(fixtures),
                  "ambiguous_provisional_ids": sum(c > 1 for c in fixtures.values()),
                  "repeated_source_locators": sum(c > 1 for c in locators.values()),
                  "scheduled_tie_groups": sum(c > 1 for c in clock_counts.values()),
                  "first_ties": clock_counts[rows[0][0]] if clock_counts else 0,
                  "last_ties": clock_counts[max(clock_counts)] if clock_counts else 0})
    return partitions, dict(stats)


def run(args):
    t = time.perf_counter()
    if not _SHA.fullmatch(args.expected_sha256):
        raise ValueError("explicit source SHA-256 required")
    private(args.directory)
    key_path = args.directory / "fixture.key"
    with open_regular(key_path, 32) as f:
        if os.fstat(f.fileno()).st_mode & 0o077 or len(secret := f.read()) != 32:
            raise ValueError("owner-only fixture key required")
    path = args.directory / "intake.sqlite"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o077:
        raise ValueError("owner-only ledger required")
    with open_regular(args.parquet, 256 * 1024 * 1024) as archive, sqlite3.connect(path) as db:
        initial = source_identity(archive)
        pinned = file_digest(archive, "sha256").hexdigest()
        if not hmac.compare_digest(pinned, args.expected_sha256):
            raise ValueError("unqualified SHA-256")
        def keyed(domain, value):
            return hmac.digest(secret, stable([domain, value]), "sha256").hex()
        source = keyed("source", [_SCOPE, pinned, sha256(Path(__file__).read_bytes()).hexdigest()])
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("PRAGMA synchronous = FULL")
        with db:
            db.execute("BEGIN IMMEDIATE")
            for name, spec in _TABLES.items():
                db.execute(f"CREATE TABLE IF NOT EXISTS {name} {spec}")
                for verb in ("UPDATE", "DELETE"):
                    db.execute(f"CREATE TRIGGER IF NOT EXISTS {name}_{verb} BEFORE {verb} ON {name}"
                               " BEGIN SELECT RAISE(ABORT,'append-only intake'); END")
        prior = db.execute("SELECT summary FROM done WHERE source=?", (source,)).fetchone()
        if prior:
            summary = json.loads(prior[0])
            blocks = db.execute("SELECT n,month,rows,sha FROM blocks WHERE source=? ORDER BY n",
                                (source,)).fetchall()
            total = db.execute("SELECT count(*) FROM cards WHERE source=?", (source,)).fetchone()[0]
            if (source_identity(archive) != initial or total != summary["rows"]
                    or sha256(stable(blocks)).hexdigest() != summary["manifest_sha256"]):
                raise ValueError("checkpoint invalid")
            return dict(summary, inserted_rows=0, new_blocks=0, reused_blocks=len(blocks),
                        seconds=time.perf_counter() - t, resumed_complete=True)

        archive.seek(0)
        partitions, stats = scan(archive, keyed, source)
        if source_identity(archive) != initial:
            raise ValueError("input changed while reading")
        rows = sum(map(len, partitions.values()))
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT OR IGNORE INTO sources VALUES (?,?,?,?,?,?)",
                       (source, pinned, rows, len(partitions), stats["first_ties"], stats["last_ties"]))
            if db.execute("SELECT id FROM sources WHERE sha=?", (pinned,)).fetchone() != (source,):
                raise ValueError("same source with changed key or runner; use a new isolated ledger")
        inserted = reused = advanced = 0
        for n, (month, members) in enumerate(partitions.items()):
            # Never split an equal kickoff group across transactions.
            digest = sha256(stable(members)).hexdigest()
            with db:
                db.execute("BEGIN IMMEDIATE")
                old = db.execute("SELECT rows,sha FROM blocks WHERE source=? AND n=?",
                                 (source, n)).fetchone()
                if old:
                    if old != (len(members), digest):
                        raise ValueError("checkpoint mismatch")
                    reused += 1
                    continue
                if args.max_new_blocks is not None and advanced == args.max_new_blocks:
                    break
                db.execute("INSERT INTO blocks VALUES (?,?,?,?,?)", (source, n, month, len(members), digest))
                db.executemany("INSERT INTO cards VALUES (?,?,?,?,?,?,?)",
                               ((source, n, *member) for member in members))
                inserted += len(members)
                advanced += 1
        complete = advanced + reused == len(partitions)
        with db:
            db.execute("BEGIN IMMEDIATE")
            blocks = db.execute("SELECT n,month,rows,sha FROM blocks WHERE source=? ORDER BY n",
                                (source,)).fetchall()
            summary = {"scope": _SCOPE, "source_sha256": pinned, "rows": rows, **stats,
                       "completed_rows": sum(row[2] for row in blocks),
                       "total_blocks": len(partitions), "complete": complete,
                       "manifest_sha256": sha256(stable(blocks)).hexdigest(),
                       "labels_read": 0, "forecasts": 0, "qualified_pit": 0,
                       "peak_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024}
            if complete:
                previous = db.execute("SELECT summary FROM done WHERE source=?", (source,)).fetchone()
                if previous:
                    summary = json.loads(previous[0])
                else:
                    db.execute("INSERT INTO done VALUES (?,?)", (source, stable(summary).decode()))
            return dict(summary, new_blocks=advanced, inserted_rows=inserted, reused_blocks=reused,
                        seconds=time.perf_counter()-t, resumed_complete=False)


def lookup(directory, source_sha256, ordinal):
    """Owner-only read; one physical row, never a claim of canonical fixture identity."""
    if not _SHA.fullmatch(source_sha256) or type(ordinal) is not int or ordinal < 0:
        raise ValueError("invalid private lookup request")
    private(directory)
    path = directory / "intake.sqlite"
    if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o077:
        raise ValueError("owner-only ledger required")
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        item = db.execute("SELECT c.source,c.block,c.clock,c.fixture,c.locator,c.flags,b.sha"
                          " FROM cards c JOIN sources s ON s.id=c.source"
                          " JOIN blocks b ON b.source=c.source AND b.n=c.block"
                          " WHERE s.sha=? AND c.ordinal=?", (source_sha256, ordinal)).fetchone()
        if item is None:
            return None
        source, block, clock, fixture, locator, flags, block_sha = item
        members = db.execute("SELECT ordinal,clock,fixture,locator,flags FROM cards"
                             " WHERE source=? AND block=? ORDER BY clock IS NULL,clock,ordinal",
                             (source, block)).fetchall()
        if sha256(stable(members)).hexdigest() != block_sha:
            raise ValueError("checkpoint membership mismatch")
    return {"scope": _SCOPE, "source_sha256": source_sha256, "source_ordinal": ordinal,
            "scheduled_utc": clock, "opaque_provisional_fixture": fixture,
            "opaque_source_locator": locator, "block_sha256": block_sha, "flags": flags,
            "canonical_fixture_verified": False, "predictive_availability_attested": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet", type=Path)
    parser.add_argument("--lookup-ordinal", type=int)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--directory", required=True, type=Path)
    parser.add_argument("--max-new-blocks", type=int)
    args = parser.parse_args()
    if args.max_new_blocks is not None and args.max_new_blocks < 0:
        parser.error("negative block cap")
    try:
        if args.lookup_ordinal is not None:
            if args.parquet is not None or args.max_new_blocks is not None:
                raise ValueError("use lookup or collect, not both")
            result = lookup(args.directory, args.expected_sha256, args.lookup_ordinal)
        else:
            if args.parquet is None:
                raise ValueError("collection requires parquet")
            result = run(args)
    except (OSError, sqlite3.Error, ValueError, OverflowError):
        parser.exit(2, "PL10 intake unavailable, unqualified or inconsistent\n")
    print(stable(result).decode())


if __name__ == "__main__":
    main()
