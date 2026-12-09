"""Resumable bulk driver for the private archived-score evidence ledger."""
from argparse import ArgumentParser, Namespace
from collections import Counter
import hashlib
import json
from pathlib import Path
import sqlite3
from time import perf_counter

import e20_pl10_row_evidence as row


def validate_ledger(directory, sha, version, memberships):
    """Check receipt bytes and exact membership; never re-run arithmetic."""
    target = directory / "row-evidence.sqlite"
    if not target.exists():
        return {}
    row.private_path(target)
    by_ordinal = {i: (b, flags, seal) for b, (seal, seq) in memberships.items() for i, flags in seq.items()}
    counters = {}
    with sqlite3.connect(target.resolve().as_uri() + "?mode=ro", uri=True) as db:
        records = db.execute("SELECT ordinal,sha,payload FROM rows WHERE source=? AND version=? ORDER BY ordinal",
                             (sha,version))
        for i, digest, body in records:
            if i not in by_ordinal:
                raise ValueError("unapproved physical row in ledger")
            if hashlib.sha256(body.encode()).hexdigest() != digest:
                raise ValueError("evidence payload SHA mismatch")
            b, flags, seal = by_ordinal[i]
            p = json.loads(body)
            if (p["row_ordinal"], p["source_sha256"], p["intake_flags"], p["intake_block_sha256"],
                p["version_sha256"], p["scope"], p["evidence_kind"], p["predictive"],
                p["provider_authenticated"]) != (i,sha,flags,seal,version,row._SCOPE,row._KIND,False,False):
                raise ValueError("receipt provenance mismatch")
            stats = counters.setdefault(b, Counter())
            stats[p["state"]] += 1
            stats["checks"] += p["independent_checks"]
            stats["failures"] += p["discrepancies"]
            stats["cards"] += 1
    return counters


def bulk(args):
    started = perf_counter()
    if not row._HEX.fullmatch(args.source_sha256):
        raise ValueError("source SHA required")
    row.private_path(args.directory,directory=True)
    row.private_path(args.intake.parent,directory=True)
    row.private_path(args.intake)
    with sqlite3.connect(args.intake.resolve().as_uri() + "?mode=ro",uri=True) as db:
        source = db.execute("SELECT id,total,blocks FROM sources WHERE sha=?",
                            (args.source_sha256,)).fetchone()
        if source is None or not 1 <= source[2] <= 240 or db.execute(
            "SELECT count(*) FROM done WHERE source=?", (source[0],)).fetchone() != (1,):
            raise ValueError("complete intake required")
    memberships = {}
    for b in range(source[2]):
        total, seal, seq = row.cohort(args.intake,args.source_sha256,b)
        if total != source[1]:
            raise ValueError("unexpected physical row count")
        memberships[b] = seal,seq
    if sum(len(seq) for _,seq in memberships.values()) != source[1]:
        raise ValueError("intake not fully covered")
    # Verify the source bytes even if no archive projection will be needed.
    fd = row.os.open(args.parquet,row.os.O_RDONLY|row.os.O_NONBLOCK|row.os.O_NOFOLLOW)
    with row.os.fdopen(fd,"rb") as f:
        st = row.os.fstat(f.fileno())
        if not row.stat.S_ISREG(st.st_mode) or not 0 < st.st_size <= 256 * 1024 * 1024:
            raise ValueError("unqualified parquet")
        if hashlib.file_digest(f,"sha256").hexdigest() != args.source_sha256:
            raise ValueError("source pin mismatch")
    version = hashlib.sha256(Path(row.__file__).read_bytes()).hexdigest()
    stats = validate_ledger(args.directory,args.source_sha256,version,memberships)
    inserted = reused = advanced = recomputed = 0
    for b, (_,members) in memberships.items():
        current = stats.get(b,Counter())
        if current["cards"] == len(members):
            reused += len(members)
            continue
        if args.max_new_blocks is not None and advanced == args.max_new_blocks:
            break
        result = row.collect(Namespace(**vars(args),block=b))
        if result["discrepancies"]:
            raise ValueError("descriptive mismatch: review private ledger")
        advanced += 1
        inserted += result["inserted"]
        reused += result["reused"]
        recomputed += result["checks"]
        stats[b] = Counter(result["states"])
        stats[b].update(cards=result["cards"], checks=result["checks"], failures=result["discrepancies"])
    aggregate = sum(stats.values(),Counter())
    return {"scope":row._SCOPE, "source_sha256":args.source_sha256,
            "row_module_sha256":version, "blocks":len(memberships),
            "complete_blocks":sum(stats.get(b,Counter())["cards"] == len(seq)
                                  for b,(_,seq) in memberships.items()),
            "new_blocks":advanced, "inserted":inserted, "reused":reused,
            "physical_rows":source[1], "completed_physical_rows":aggregate["cards"],
            "archived_FT_unauthenticated":aggregate["ARCHIVED_FT_UNAUTHENTICATED"],
            "unavailable_non_FT":aggregate["UNAVAILABLE_ARCHIVED_STATUS_NOT_FT"],
            "unavailable_invalid_score":aggregate["UNAVAILABLE_INVALID_ARCHIVED_SCORE"],
            "checks_total":aggregate["checks"], "discrepancies":aggregate["failures"],
            "checks_executed_this_run":recomputed, "forecast":0, "authenticated":0, "pit":0,
            "seconds":perf_counter()-started}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--parquet",type=Path,required=True)
    parser.add_argument("--source-sha256",required=True)
    parser.add_argument("--intake",type=Path,required=True)
    parser.add_argument("--directory",type=Path,required=True)
    parser.add_argument("--max-new-blocks",type=int)
    args = parser.parse_args()
    if args.max_new_blocks is not None and not 0 <= args.max_new_blocks <= 240:
        parser.error("invalid block cap")
    try:
        result = bulk(args)
    except (OSError,ValueError,TypeError,KeyError,sqlite3.Error):
        parser.exit(2,"bulk row evidence unavailable or inconsistent\n")
    print(row.stable(result).decode())
    return int(bool(result["discrepancies"]))


if __name__ == "__main__":
    raise SystemExit(main())
