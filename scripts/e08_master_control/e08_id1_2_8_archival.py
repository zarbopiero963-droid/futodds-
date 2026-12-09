"""One exact-data scan for ID1/2/8 with separate Decimal distribution oracles."""
import argparse
from collections import Counter
from decimal import Decimal, localcontext
from functools import lru_cache
import hashlib
from pathlib import Path
from time import perf_counter
import json

import numpy as np
from pyarrow.parquet import ParquetFile
from futodds.science import distributions
from run_math_batch import anchored, execution_slot, private_state
import e08_id20_all_cohorts as route
import e08_id20_empirical_totals as source
import e08_goal_marginals as files

SPEC = "ARCHIVAL_ARITHMETIC_OF_DERIVED_RATES_NOT_PREDICTION"
KMAX = 128
GRID = 10
DIFFERENCES = tuple(range(-10, 11))


@lru_cache(maxsize=16384)
def reference(rate):
    with localcontext() as c:
        c.prec = 82
        x = Decimal.from_float(rate)
        if not x.is_finite() or not 0 <= x <= 20:
            raise ValueError("outside documented archival oracle domain")
        vals = [(-x).exp()]
        for n in range(1, KMAX + 1):
            vals.append(vals[-1] * x / n)
        omitted = Decimal(1) - sum(vals)
        if not Decimal("-1e-79") <= omitted < Decimal("1e-45"):
            raise ValueError("oracle omitted mass outside bound")
        return tuple(vals)


def independent_pair(h, a):
    with localcontext() as c:
        c.prec = 82
        ph, pa = reference(h), reference(a)
        mat = [[float(x * y) for y in pa[:GRID+1]] for x in ph[:GRID+1]]
        tail = 1 - sum(ph[:GRID+1]) * sum(pa[:GRID+1])
        diff = [sum(ph[j+k] * pa[j] for j in range(max(0, -k), min(KMAX, KMAX-k)+1))
                for k in DIFFERENCES]
        return mat, float(tail), diff


def compare(got, expected, tolerance):
    g, e = np.asarray(got, dtype=float), np.asarray(expected, dtype=float)
    if g.shape != e.shape or g.size == 0:
        raise ValueError("distribution shape mismatch")
    delta = np.abs(g - e)
    valid = np.isfinite(g) & ((np.abs(e) * tolerance + 1e-43) >= delta)
    if not valid.all():
        raise ValueError("scoped independent arithmetic mismatch")
    return g.size, float(delta.max())


def compare_tail(actual, expected):
    # A NaN never exceeds a numeric threshold. Check both domains before
    # applying the absolute comparison used for very small omitted mass.
    if not (np.isfinite(actual) and np.isfinite(expected)
            and 0 <= actual <= 1 and 0 <= expected <= 1):
        raise ValueError("unqualified joint outside mass")
    delta = abs(actual - expected)
    if (delta > 4e-15 or (expected >= 1e-8 and
                          delta > 5e-11 * expected + 1e-43)):
        raise ValueError("joint outside mass mismatch")
    return 1, delta


def run(parquet, dataset, state):
    t0 = perf_counter()
    if source._git_blob(distributions.__file__) != "37ce451b21b5f593bb35c0bcd134ecb5f27717d8":
        raise ValueError("regenerate reviewed pin for changed runtime module")
    pins = {"dataset_sha256": dataset,
            "blobs": {Path(p).name: source._git_blob(p) for p in (distributions.__file__, route.__file__,
                      source.__file__, files.__file__, __file__)}, "scope": SPEC,
            "parameters": {"joint_grid_cap": GRID, "difference_limit": max(DIFFERENCES),
                           "reference_cap": KMAX, "lambda_max": 20}}
    state = private_state(state)
    with execution_slot(state):
        target = state / ("recheck-1-2-8-" + route._hash(pins) + ".json")
        if target.exists():
            if target.is_symlink() or target.stat().st_mode & 0o077:
                raise ValueError("unsafe receipt")
            proof = json.loads(target.read_bytes())
            stats = proof["result"]
            if stats["pins"] != pins or proof["digest"] != route._hash(stats):
                raise ValueError("invalid receipt")
            print(json.dumps({**stats, "mode": "REUSED"}, sort_keys=True))
            return
        parquet = anchored(parquet, dataset)
        with parquet.open("rb") as f:
            p = ParquetFile(f)
            rows = (r for b in p.iter_batches(columns=route.COLUMNS, batch_size=8192, use_threads=False)
                    for r in b.to_pylist())
            groups, excluded, scanned = route.group_eligible(rows)
            if scanned != p.metadata.num_rows:
                raise ValueError("incomplete scan")
            f.seek(0)
            if hashlib.file_digest(f, "sha256").hexdigest() != dataset:
                raise ValueError("archive changed")
        sums = Counter()
        maxima = {"1": 0.0, "2": 0.0, "8": 0.0}
        members = []
        admitted = 0

        @lru_cache(maxsize=16384)
        def check_one(rate):
            return compare(distributions.poisson_pmf(np.arange(GRID+1), rate),
                           reference(rate)[:GRID+1], 4e-13)

        @lru_cache(maxsize=16384)
        def check_pair(h, a):
            mat, tail, diff = independent_pair(h, a)
            actual, actual_tail = distributions.independent_poisson_score_matrix(h, a, GRID, renormalize=False)
            joint = compare(actual, mat, 5e-13)
            jt = compare_tail(actual_tail, tail)
            sk = compare(distributions.skellam_pmf(DIFFERENCES,h,a), diff, 2e-10)
            return joint,jt,sk

        for cohort,i,records in route.chunks(groups):
            n = len(records)
            admitted += n
            members.append(route._hash([dataset,cohort,i,records]))
            h = sum(t[2] for t in records)/n
            a = sum(t[3] for t in records)/n
            for rate in (h, a):
                count, error = check_one(rate)
                sums["1"] += int(count)
                maxima["1"] = max(maxima["1"], error)
            joint,tail,sk = check_pair(h,a)
            for slot,items in (("2",(joint,tail)),("8",(sk,))):
                sums[slot] += sum(int(x[0]) for x in items)
                maxima[slot] = max(maxima[slot], *(x[1] for x in items))
        if not members or len(members) != len(set(members)) or admitted+sum(excluded.values()) != scanned:
            raise ValueError("cohort accounting mismatch")
        stats = {"pins": pins, "scanned": scanned, "admitted": admitted, "excluded": dict(excluded),
                 "cohorts": len(groups), "chunks": len(members), "cohort_members_sha256": route._hash(members),
                 "decode_passes": 1, "unique_rate_checks": check_one.cache_info().misses,
                 "unique_pair_checks": check_pair.cache_info().misses,
                 "checks": dict(sums), "max_abs_errors": {k:float(v) for k,v in maxima.items()}, "discrepancies": 0,
                 "certification": False, "seconds": round(perf_counter()-t0, 3)}
        files.commit_receipt(target,route._bytes({"digest": route._hash(stats), "result": stats})+b"\n")
        print(json.dumps({**stats, "mode": "EXECUTED"}, sort_keys=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parquet",type=Path,required=True)
    p.add_argument("--sha256",required=True)
    p.add_argument("--state",type=Path,required=True)
    a = p.parse_args()
    try:
        run(a.parquet,a.sha256,a.state)
    except BlockingIOError:
        print('{"state":"BUSY_NO_DUPLICATE"}')
        raise SystemExit(75)
