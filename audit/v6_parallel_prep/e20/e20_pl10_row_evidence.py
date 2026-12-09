"""Owner-only archived-score evidence keyed by exact PL10 bytes and physical row."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
from time import perf_counter

_SCOPE = "DESCRIPTIVE_PL10_ROW_ONLY_UNAUTHENTICATED_OUTCOME"
_KIND = "PL10_ARCHIVED_FT_V1"
_HEX = re.compile(r"[a-f0-9]{64}")
_COLUMNS = ("status", "home_goals", "away_goals")


def stable(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(stable(value)).hexdigest()


def private_path(p, *, directory=False):
    st = p.lstat()
    allowed_type = stat.S_ISDIR if directory else stat.S_ISREG
    if not allowed_type(st.st_mode) or st.st_mode & 0o077:
        raise ValueError("private storage required")


def cohort(intake, pin, block):
    private_path(intake.parent, directory=True)
    private_path(intake)
    with sqlite3.connect(intake.resolve().as_uri() + "?mode=ro", uri=True) as db:
        match = db.execute("SELECT id,total FROM sources WHERE sha=?", (pin,)).fetchone()
        if match is None:
            raise ValueError("source not in intake")
        source, total = match
        core = db.execute("SELECT rows,sha FROM blocks WHERE source=? AND n=?",
                          (source, block)).fetchone()
        if core is None or core[0] > 50000:
            raise ValueError("unavailable or oversized intake block")
        members = db.execute("SELECT ordinal,clock,fixture,locator,flags FROM cards"
                             " WHERE source=? AND block=? ORDER BY clock IS NULL,clock,ordinal",
                             (source, block)).fetchall()
        if len(members) != core[0] or digest(members) != core[1]:
            raise ValueError("intake membership mismatch")
    return total, core[1], {item[0]: item[-1] for item in members}


def observed(h, a):
    return (h+a, h-a, "HOME" if h>a else "AWAY" if h<a else "DRAW",
            h>0 and a>0, h+a>=3)


def independent(h, a):
    # Independent counting view: mark each goal, compare the remaining unmatched goals.
    marks = [1]*h + [-1]*a
    unpaired = sum(marks)
    return (len(marks), unpaired, {-1:"AWAY", 0:"DRAW", 1:"HOME"}[(unpaired>0)-(unpaired<0)],
            1 in marks and -1 in marks, len(marks[2:]) > 0)


def load(path, source_sha, count, members, block_sha):
    import pyarrow.parquet as pq

    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        def identity():
            st = os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode) or not 0 < st.st_size <= 256 * 1024 * 1024:
                raise ValueError("unqualified parquet")
            return st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns
        before = identity()
        if hashlib.file_digest(f, "sha256").hexdigest() != source_sha:
            raise ValueError("source file SHA mismatch")
        f.seek(0)
        pf = pq.ParquetFile(f)
        if pf.metadata.num_rows != count or count > 600000 or not set(_COLUMNS) <= set(pf.schema_arrow.names):
            raise ValueError("source row count or projection mismatch")
        all_rows = 0
        cards = []
        scope = {"scope": _SCOPE, "source_sha256": source_sha, "intake_block_sha256": block_sha,
                 "evidence_kind": _KIND, "provider_authenticated": False, "predictive": False}
        for batch in pf.iter_batches(batch_size=8192, columns=list(_COLUMNS), use_threads=False):
            cols = [batch.column(i).to_pylist() for i in range(len(_COLUMNS))]
            for i, (state,h,a) in enumerate(zip(*cols,strict=True),start=all_rows):
                if i not in members:
                    continue
                good = state == "FT" and type(h) is int and type(a) is int and 0 <= h <= 30 and 0 <= a <= 30
                envelope = dict(scope, row_ordinal=i, intake_flags=members[i],
                                state="ARCHIVED_FT_UNAUTHENTICATED" if good else
                                "UNAVAILABLE_ARCHIVED_STATUS_NOT_FT" if state != "FT" else
                                "UNAVAILABLE_INVALID_ARCHIVED_SCORE")
                checks = failures = 0
                if good:
                    metrics, expected = observed(h,a), independent(h,a)
                    checks = len(metrics)
                    failures = sum(x!=y for x,y in zip(metrics,expected,strict=True))
                    envelope["archived_score"] = [h,a]
                    envelope["descriptive"] = dict(zip(("total_goals","home_goal_difference","observed_1x2",
                                                       "observed_btts","observed_over_2_5"),metrics,strict=True))
                envelope["independent_checks"] = checks
                envelope["discrepancies"] = failures
                cards.append((i,envelope))
            all_rows += batch.num_rows
        if before != identity() or all_rows != count or len(cards) != len(members):
            raise ValueError("incomplete or changed source")
    return cards


def collect(args):
    t = perf_counter()
    if not _HEX.fullmatch(args.source_sha256) or args.block < 0:
        raise ValueError("invalid bounded block request")
    total, parent, members = cohort(args.intake,args.source_sha256,args.block)
    cards = load(args.parquet,args.source_sha256,total,members,parent)
    private_path(args.directory,directory=True)
    path = args.directory / "row-evidence.sqlite"
    # Separate outcome database: do not modify intake or attach it for writing.
    try:
        fd = os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    private_path(path)
    version = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    new = 0
    with sqlite3.connect(path) as db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS rows (source TEXT NOT NULL, ordinal INTEGER NOT NULL,"
                   " version TEXT NOT NULL, sha TEXT NOT NULL, payload TEXT NOT NULL,"
                   " PRIMARY KEY(source,ordinal,version))")
        for verb in ("UPDATE","DELETE"):
            db.execute(f"CREATE TRIGGER IF NOT EXISTS rows_{verb} BEFORE {verb} ON rows "
                       "BEGIN SELECT RAISE(ABORT,'immutable row evidence'); END")
        for ordinal, payload in cards:
            payload["version_sha256"] = version
            frozen = (digest(payload),stable(payload).decode())
            ident = (args.source_sha256,ordinal,version)
            old = db.execute("SELECT sha,payload FROM rows WHERE source=? AND ordinal=? AND version=?",
                             ident).fetchone()
            if old is not None:
                if old != frozen:
                    raise ValueError("evidence changed under an existing version")
                continue
            db.execute("INSERT INTO rows VALUES (?,?,?,?,?)",(*ident,*frozen))
            new += 1
    clocks = Counter(card["state"] for _,card in cards)
    return {"scope":_SCOPE,"intake_block_sha256":parent,"source_sha256":args.source_sha256,
            "version_sha256":version,"cards":len(cards),"states":dict(clocks),"inserted":new,
            "reused":len(cards)-new,"ambiguous_intake_rows":sum(bool(c["intake_flags"] & 2) for _,c in cards),
            "checks":sum(c["independent_checks"] for _,c in cards),
            "discrepancies":sum(c["discrepancies"] for _,c in cards),
            "forecasts":0,"authenticated_results":0,"pit_qualified":0,"seconds":perf_counter()-t}


def lookup(directory, source_sha256, ordinal, version_sha256):
    """Server-owned path, private immutable payload; caller must enforce authorization."""
    if (not _HEX.fullmatch(source_sha256) or not _HEX.fullmatch(version_sha256)
            or type(ordinal) is not int or ordinal < 0):
        raise ValueError("invalid lookup")
    private_path(directory,directory=True)
    p = directory / "row-evidence.sqlite"
    private_path(p)
    with sqlite3.connect(p.resolve().as_uri() + "?mode=ro",uri=True) as db:
        row = db.execute("SELECT sha,payload FROM rows WHERE source=? AND ordinal=? AND version=?",
                         (source_sha256,ordinal,version_sha256)).fetchone()
    if row is None:
        return None
    d = json.loads(row[1])
    if (digest(d) != row[0] or d["scope"] != _SCOPE
            or (d["source_sha256"],d["row_ordinal"],d["version_sha256"]) !=
               (source_sha256,ordinal,version_sha256)):
        raise ValueError("invalid row evidence")
    return d


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--parquet",type=Path,required=True)
    parser.add_argument("--source-sha256",required=True)
    parser.add_argument("--intake",type=Path,required=True)
    parser.add_argument("--directory",type=Path,required=True)
    parser.add_argument("--block",type=int,required=True)
    try:
        result = collect(parser.parse_args())
    except (OSError,ValueError,sqlite3.Error):
        parser.exit(2,"row evidence unavailable or inconsistent\n")
    print(stable(result).decode())
    return int(bool(result["discrepancies"]))


if __name__ == "__main__":
    raise SystemExit(main())
