"""Run the real CPU preflight from a fresh process with synthetic inputs only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def attest(expected_commit, root):
    with tempfile.TemporaryDirectory(prefix="futodds-training-ci-") as work:
        work = Path(work)
        a, b = [work / name for name in ("prepared.input", "anomalies.input")]
        a.write_bytes(b"synthetic-check-only-input-a")
        b.write_bytes(b"synthetic-check-only-input-b")
        digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
        before = {p.name: digest(p) for p in (a, b)}
        argv = [sys.executable, "-m", "scripts.futodds_training_center", "--check-only",
                "--expected-commit", expected_commit, "--backend", "local-cpu",
                "--prepared", str(a), "--prepared-sha256", before[a.name],
                "--anomalies", str(b), "--anomalies-sha256", before[b.name],
                "--checkpoints", str(work/"checkpoints"), "--league", "Synthetic|Preflight",
                "--report", str(work/"report.json")]
        env = {k: os.environ[k] for k in ("PATH","SYSTEMROOT","WINDIR","TEMP","TMP") if k in os.environ}
        env["PYTHONUTF8"] = "1"
        result = subprocess.run(argv, cwd=root, env=env, text=True, capture_output=True, timeout=30)
        if result.returncode:
            raise RuntimeError("CPU preflight subprocess did not succeed")
        report = json.loads(result.stdout)
        if (report.get("status") != "CPU_PREFLIGHT_ONLY" or report.get("commit") != expected_commit
                or report.get("backend") != "local-cpu" or report.get("fit_started") is not False
                or report.get("provisioning") != "DISABLED"
                or type(report.get("jobs")) is not int or report["jobs"] != 1
                or type(report.get("runtime")) is not dict):
            raise RuntimeError("Unexpected CPU preflight evidence")
        damaged = argv.copy()
        damaged[damaged.index("--prepared-sha256") + 1] = "0"*64
        denied = subprocess.run(damaged, cwd=root, env=env, text=True, capture_output=True, timeout=30)
        if denied.returncode != 2 or "Source SHA-256 mismatch" not in denied.stderr or denied.stdout:
            raise RuntimeError("Corruption was not refused by the real CLI")
        if sorted(p.name for p in work.iterdir()) != sorted(before) or before != {p.name: digest(p) for p in (a,b)}:
            raise RuntimeError("Unexpected mutation during CPU preflight")
        return {"commit":expected_commit, "status":"CPU_PREFLIGHT_SUBPROCESS_PASS",
                "runtime":report["runtime"], "input":"synthetic-check-only",
                "fit_started":False, "bad_digest_refused":True,
                "outputs_created":False, "provisioning":"DISABLED"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-commit", required=True)
    opt = parser.parse_args()
    print(json.dumps(attest(opt.expected_commit, Path(__file__).resolve().parents[1]), sort_keys=True))
