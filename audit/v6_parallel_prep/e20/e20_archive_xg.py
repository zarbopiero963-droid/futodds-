"""ID9 scoped arithmetic on digest-pinned normalized xG; not PIT or xGA."""
import argparse
from contextlib import contextmanager
from decimal import Decimal, localcontext
import hashlib
import json
import math
import os
from pathlib import Path
import re
import resource
import stat
from time import perf_counter

FORMULA_ID = "9"
SCOPE = "DESCRIPTIVE_ARCHIVE_POSITIONAL_PAIR_NOT_PREMATCH_OR_VALIDATED_HOME_AWAY"
ATOL = 1e-14
RTOL = 4e-12
MAX_BYTES = 128 * 1024 * 1024
MAX_ROWS = 2_000_000
MAX_MATCHES = 20_000
MAX_RATE = 100.0  # Explicit domain of this bounded arithmetic witness.
_FIELDS = ("source_row_index", "event_id", "stat_key", "value_raw")
_SHA = re.compile(r"[a-f0-9]{64}")


def _file_identity(fp):
    s = os.fstat(fp.fileno())
    return s.st_size, s.st_mtime_ns, s.st_ctime_ns


@contextmanager
def _trusted_member(path, expected_sha256):
    if not isinstance(expected_sha256, str) or not _SHA.fullmatch(expected_sha256):
        raise ValueError("trusted normalized member SHA-256 required")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as fp:
        info = os.fstat(fp.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= MAX_BYTES:
            raise ValueError("normalized xG member has invalid file type or size")
        before = _file_identity(fp)
        if hashlib.file_digest(fp, "sha256").hexdigest() != expected_sha256:
            raise ValueError("normalized xG member SHA-256 mismatch")
        fp.seek(0)
        yield fp
        if _file_identity(fp) != before:
            raise ValueError("normalized xG member changed during read")


def pin_member(path, expected_sha256):
    """Call before using cached results too; only a caller-held pin is trusted."""
    with _trusted_member(path, expected_sha256):
        return expected_sha256


def _pair(raw):
    if not isinstance(raw, str) or len(raw) > 1024:
        raise ValueError("unusable xG value")
    v = json.loads(raw)
    if type(v) is not list or len(v) != 2 or any(type(x) not in (str, int, float) for x in v):
        raise ValueError("unusable xG pair")
    a, b = map(float, v)
    if not (math.isfinite(a) and math.isfinite(b) and 0 <= a <= MAX_RATE and 0 <= b <= MAX_RATE):
        raise ValueError("xG pair outside the admitted domain")
    return a, b


def _collect(fp):
    import pyarrow.parquet as pq

    part = pq.ParquetFile(fp)
    if part.metadata.num_rows > MAX_ROWS or not set(_FIELDS) <= set(part.schema_arrow.names):
        raise ValueError("normalized xG member exceeds limit or lacks expected schema")
    last = {}
    seen = invalid = 0
    for batch in part.iter_batches(batch_size=4096, columns=list(_FIELDS), use_threads=False):
        for row in batch.to_pylist():
            if row["stat_key"] != "xg":
                continue
            seen += 1
            index, event = row["source_row_index"], row["event_id"]
            try:
                pair = _pair(row["value_raw"])
                if type(index) is not int or index < 0:
                    raise ValueError("missing source row index")
                if type(event) not in (str, int) or (type(event) is str and not 0 < len(event) <= 256):
                    raise ValueError("missing event key")
            except (TypeError, ValueError, OverflowError, RecursionError):
                invalid += 1
                continue
            old = last.get(event)
            if old is None:
                if len(last) >= MAX_MATCHES:
                    raise ValueError("normalized xG event limit exceeded")
                last[event] = index, pair
            elif index > old[0]:
                last[event] = index, pair
            elif index == old[0] and pair != old[1]:
                last[event] = index, None  # Conflict at the latest usable position.
    return seen, invalid, last


def _marginal(rate):
    p = [(-rate).exp()]
    for k in range(1, 11):
        p.append(p[-1] * rate / k)
    return p


def evaluate_member(path, expected_sha256):
    """Return bounded aggregate evidence; never emit match IDs or xG values."""
    from futodds.science.count_models import xg_goal_model

    t = perf_counter()
    with _trusted_member(path, expected_sha256) as fp:
        xg_rows, invalid, last = _collect(fp)
    matches = checks = failures = conflicts = 0
    error = 0.0

    def compare(observed, expected):
        nonlocal checks, failures, error
        o, e = float(observed), float(expected)
        checks += 1
        if not math.isfinite(o):
            failures += 1
            return
        error = max(error, abs(o - e))
        failures += not math.isclose(o, e, abs_tol=ATOL, rel_tol=RTOL)

    with localcontext() as ctx:
        ctx.prec = 65
        for _, pair in last.values():
            if pair is None:
                conflicts += 1
                continue
            matches += 1
            first, second = pair
            u, v = _marginal(Decimal.from_float(first)), _marginal(Decimal.from_float(second))
            mass = sum(u) * sum(v)
            actual = xg_goal_model(first, second)
            for observed, expected in zip(actual["home_scored_pmf"], u, strict=True):
                compare(observed, expected)
            for observed, expected in zip(actual["away_scored_pmf"], v, strict=True):
                compare(observed, expected)
            for i, a in enumerate(u):
                for j, b in enumerate(v):
                    compare(actual["score_matrix"][i, j], a * b / mass)
            compare(actual["tail_mass"], 1 - mass)
    state = "DISCREPANCY" if failures else "VERIFIED_REAL_ARITHMETIC" if checks else "INPUT_MISSING"
    return {
        "formula_id": FORMULA_ID, "state": state, "scope": SCOPE,
        "normalized_member_sha256": expected_sha256,
        "xg_rows": xg_rows, "invalid_pairs": invalid, "latest_conflicts": conflicts,
        "matches": matches, "comparisons": checks, "failed": failures, "max_abs_error": error,
        "tolerance": {"atol": ATOL, "rtol": RTOL},
        "seconds_kernel": perf_counter() - t,
        "peak_mib_kernel": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
        "xga_substitution_performed": False,
        "certified": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--member", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args()
    try:
        result = evaluate_member(args.member, args.expected_sha256)
    except (OSError, ValueError):
        parser.exit(2, "normalized xG member unavailable or unqualified\n")
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    return int(result["state"] == "DISCREPANCY")


if __name__ == "__main__":
    raise SystemExit(main())
