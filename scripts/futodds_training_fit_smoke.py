"""Bounded Linux CPU fit through the real calibrator, on generated data only."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile

import numpy as np

from futodds.engines.league_walkforward import MarketData, run_league_engines
from scripts.futodds_training_center import checkpoint, encode, git, runtime_identity


def make_fixture():
    idx = np.arange(60, dtype=np.int64)
    cutoff = (np.datetime64("2025-01-20", "ns") + idx.astype("timedelta64[D]")).astype("int64")
    available = cutoff + 3 * 60 * 60 * 10**9
    p = (67 + (idx % 13)) / 100
    y = (idx % 3 == 0).astype("int64")
    return cutoff, available, np.column_stack((p, 1 - p)), y


def fit_fixture(cutoff, available, base, y):
    data = MarketData("synthetic_binary", np.repeat("fixture-league", y.size),
                      cutoff, available, y, {"fixture-model": base})
    result = run_league_engines(data, calibrators=("raw", "temperature"),
                                n_min_league=10, n_min_pooled=10, n_min_select=10)
    fitted = result["preds"][("fixture-model", "temperature")]
    final_period = data.months == data.months[-1]
    if (not result["fit_log"] or result["fit_log"][-1]["n_league_fits"] != 1
            or not np.isfinite(fitted[final_period]).all()
            or np.allclose(fitted[final_period], base[final_period], rtol=0, atol=1e-8)
            or not np.allclose(fitted[final_period].sum(axis=1), 1, rtol=0, atol=1e-12)):
        raise RuntimeError("The synthetic CPU calibration did not actually fit and adjust probabilities")
    changed = y.copy()
    changed[final_period] = 1 - changed[final_period]
    perturbed = MarketData(data.market, data.league, cutoff, available, changed, data.base)
    again = run_league_engines(perturbed, calibrators=("raw", "temperature"),
                                n_min_league=10, n_min_pooled=10, n_min_select=10)
    if not np.array_equal(fitted[final_period], again["preds"][("fixture-model", "temperature")][final_period]):
        raise RuntimeError("Changing final-period results changed final-period probabilities")
    return {"fit_started": True, "fixture_only": True, "qualification": "SOFTWARE_ONLY",
            "final_rows": int(final_period.sum()), "prediction_sha256":
                hashlib.sha256(encode(fitted[final_period].tolist())).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-commit", required=True)
    opt = parser.parse_args()
    sha = opt.expected_commit
    if not re.fullmatch(r"[a-f0-9]{40}", sha) or git("rev-parse", "HEAD") != sha:
        parser.error("Exact checkout required")
    if git("status", "--porcelain", "--untracked-files=no", "--ignore-submodules=none"):
        parser.error("Clean tracked checkout required")
    args = make_fixture()
    fixture_payload = [a.tolist() for a in args]
    key = {"sha": sha, "fixture_sha256": hashlib.sha256(encode(fixture_payload)).hexdigest(),
           "fixture_only": True, "runtime": runtime_identity(), "test": "cpu-fit-v1"}

    def must_not_refit():
        raise RuntimeError("Completed synthetic job must not be fitted again")

    with tempfile.TemporaryDirectory(prefix="futodds-cpu-fit-") as directory:
        root = Path(directory)
        first, reused = checkpoint(root, key, lambda: fit_fixture(*args))
        second, cached = checkpoint(root, key, must_not_refit)
    if reused or not cached or first != second:
        raise RuntimeError("Synthetic fit checkpoint did not survive reopen")
    print(json.dumps({**first, "status": "CPU_SYNTHETIC_FIT_REUSED_PASS", "checkpoint_reused": cached,
                      "commit": sha, "fixture_sha256": key["fixture_sha256"],
                      "predictive_certification": False, "provisioning": "DISABLED"}, sort_keys=True))


if __name__ == "__main__":
    main()
