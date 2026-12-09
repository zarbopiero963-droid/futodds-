"""Owner-only bounded PL10 proxy-rate audit; emit aggregate evidence only."""
import argparse
from decimal import Decimal, localcontext
import hashlib
import inspect
import json
import math
from pathlib import Path
import resource
import time

import numpy as np
import pyarrow.parquet as pq
from futodds.science import batch2_common, shrinkage, survival

HEAD = "b81ab7b01868b7a590f4f752850d26dd50563f89"
PINS = {
    survival: "a686d82e63a3afc0263aa0d6274f27d370452cd1",
    batch2_common: "66293ba133a8a1343440b284234739344a05e5d1",
    shrinkage: "522cd172f0b2ccd3fe5b76619c5ab87295a0ae53",
}
DATA = "220cacece6a590d0b39e01d222a892aad09b71dba462dcbf7fb9127d1b88ebea"
MANIFEST = "4929d3de0ed80b830002e686c00390994aeacd516033580b7efd5f22174a2910"
FIELDS = ["match_projected_home_goals_ft", "match_projected_away_goals_ft"]
HORIZONS = [0.0, 0.25, 0.5, 1.0, 1.25]
CHANNELS = ["home_cif", "away_cif", "event_cdf", "survival"]


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def independent_oracle(a, b):
    with localcontext() as ctx:
        ctx.prec = 80
        h, v = Decimal.from_float(a), Decimal.from_float(b)
        total = h + v
        expected = []
        for horizon in HORIZONS:
            surv = (-total * Decimal.from_float(horizon)).exp()
            event = Decimal(1) - surv
            expected.append([float(h / total * event) if total else 0.,
                             float(v / total * event) if total else 0.,
                             float(event), float(surv)])
        return np.asarray(expected).T


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("manifest", type=Path)
    opts = parser.parse_args()
    start = time.monotonic()
    for module, expected in PINS.items():
        b = Path(inspect.getfile(module)).read_bytes()
        computed = hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest()
        require(computed == expected, f"runtime module pin mismatch: {module.__name__}")
    require(sha256(opts.manifest) == MANIFEST, "manifest hash mismatch")
    manifest = json.loads(opts.manifest.read_bytes())
    require(manifest["verdict"] == "PASS", "non-passing manifest")
    pin = [x["sha256"] for x in manifest["artifacts"] if x.get("name") == opts.data.name]
    require(pin == [DATA] and sha256(opts.data) == DATA, "data hash mismatch")
    table = pq.read_table(opts.data, columns=FIELDS, use_threads=False)
    require(table.num_rows == 272119 == manifest["source_rows"], "row count mismatch")
    rates = np.asarray([table[f].to_numpy() for f in FIELDS], dtype=float)
    finite = np.isfinite(rates).all(axis=0)
    nonnegative = (rates >= 0).all(axis=0)
    positive = (rates > 0).sum(axis=0)
    valid = finite & nonnegative
    ordinary = np.flatnonzero(valid & (positive == 2))
    zero_special = np.flatnonzero(valid & (positive < 2))
    # Approximately uniform over physical admitted order, not a population,
    # random, representative, or out-of-sample evaluation; include all zeros.
    ordinals = ordinary[np.linspace(0, ordinary.size - 1, num=1024, dtype=int)]
    sample = np.sort(np.concatenate([ordinals, zero_special]))
    require(len(np.unique(sample)) == 1024 + len(zero_special), "sample not unique")
    max_abs = np.zeros(4)
    failures = np.zeros(4, dtype=np.int64)
    expected_zeros = np.zeros(4, dtype=np.int64)
    event_species_gap = 0.
    for idx in sample:
        a, b = map(float, rates[:, idx])
        expected = independent_oracle(a, b)
        actual = survival.competing_risks_cif(HORIZONS, [a, b])
        observed = np.vstack((actual["cif"], actual["event_cdf"], actual["survival"]))
        error = abs(expected - observed)
        zeros = expected == 0
        # Treat exact zeros as categorical, not tolerance-based; never
        # accept false zero or probabilities outside their domain.
        bad = ((zeros & (observed != 0)) | (~zeros & (observed <= 0))
               | ~np.isfinite(observed) | (observed > 1)
               | (error > 2e-15 * expected + 5e-16))
        failures += bad.sum(axis=1)
        expected_zeros += zeros.sum(axis=1)
        max_abs = np.maximum(max_abs, error.max(axis=1))
        event_species_gap = max(event_species_gap,
                                float(np.abs(observed[0] + observed[1] - observed[2]).max()))
    report = {
        "candidate_ref": HEAD,
        "runtime_blobs": {m.__name__: h for m, h in PINS.items()},
        "data_sha256": DATA, "manifest_sha256": MANIFEST, "script_sha256": sha256(Path(__file__)),
        "input_fields": FIELDS, "horizons_match_units": HORIZONS,
        "source_rows": table.num_rows, "valid_rate_vectors": int(valid.sum()),
        "excluded_nonfinite": int((~finite).sum()),
        "excluded_finite_negative": int((finite & ~nonnegative).sum()),
        "tested_both_positive": len(ordinals), "tested_with_exact_zero_rate": len(zero_special),
        "tested_rows": len(sample), "comparisons": len(sample) * len(HORIZONS) * len(CHANNELS),
        "expected_exact_zeros": dict(zip(CHANNELS, map(int, expected_zeros))),
        "discrepancies": dict(zip(CHANNELS, map(int, failures))),
        "max_absolute_errors": dict(zip(CHANNELS, max_abs)),
        "max_abs_sum_cif_minus_event_cdf": event_species_gap,
        "elapsed_seconds": time.monotonic() - start,
        "peak_rss_kib_linux_including_imports": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "oracle": "Closed form with Decimal.from_float and 80-digit exp, 2e-15 relative + 5e-16 absolute; exact-zero rule",
        "scope": "Scoped descriptive arithmetic on archived projected-rate proxies only; not field truth, PIT, realised cause/exposure or censoring, training, calibration, OOS, predictive or release certification.",
        "status": "RA_REAL_INPUTS_SCOPED_PASS" if not failures.any() else "FAIL",
    }
    print(json.dumps(report, sort_keys=True, indent=2, allow_nan=False))
    return bool(failures.any())


if __name__ == "__main__":
    raise SystemExit(main())
