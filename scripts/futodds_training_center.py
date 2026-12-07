"""Portable, zero-spend FUTODDS PRE-MATCH runner. Never provisions cloud compute."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from contextlib import closing
from decimal import Decimal
from fractions import Fraction
import hashlib
from importlib.metadata import version
import platform
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile

from scripts import futodds_training_checkpoint_bundle as portable

ROOT = Path(__file__).resolve().parents[1]
BACKENDS = ("local-cpu", "colab", "vast", "runpod")
REMOTE = frozenset(("vast", "runpod"))
USD_SCALE = 10**12


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8")


@dataclass(frozen=True)
class Offer:
    provider: str
    offer_id: str
    device: str
    hourly_usd: Decimal
    extras_usd: Decimal  # Total planned storage, network and other non-compute charges.
    estimated_minutes: int  # Benchmark for this workload on this device, not a billing guarantee.


def valid_usd(value):
    # Bound exact-rational work and reject negative/nonfinite inputs.
    return (isinstance(value, Decimal) and value.is_finite() and 0 <= value < 10**15
            and -12 <= value.as_tuple().exponent <= 15)


def _display_cost(cost):
    # Ceiling to a trillionth of a dollar, independent of global Decimal context.
    n, d = cost.numerator * USD_SCALE, cost.denominator
    whole, fractional = divmod((n + d - 1) // d, USD_SCALE)
    return Decimal(f"{whole}.{fractional:012d}".rstrip("0").rstrip("."))


def compare_offers(offers, budget_usd):
    if not valid_usd(budget_usd):
        raise ValueError("Invalid budget")
    budget = Fraction(budget_usd)
    rows = []
    for offer in offers:
        if (offer.provider not in BACKENDS or not offer.offer_id or not offer.device
                or type(offer.estimated_minutes) is not int or not 1 <= offer.estimated_minutes <= 60 * 24 * 7
                or any(not valid_usd(x) for x in (offer.hourly_usd, offer.extras_usd))):
            raise ValueError("Missing or invalid pricing evidence")
        exact = Fraction(offer.hourly_usd) * offer.estimated_minutes / 60 + Fraction(offer.extras_usd)
        rows.append((offer, exact, exact <= budget))
    ranked = sorted(rows, key=lambda x: (not x[2], x[1], x[0].estimated_minutes, x[0].provider, x[0].offer_id))
    return [(offer, _display_cost(exact), ok) for offer, exact, ok in ranked]


def select_backend(requested, *, in_colab, accelerator):
    if requested == "auto":
        requested = "colab" if in_colab else "local-cpu"
    if requested not in BACKENDS:
        raise ValueError("Unknown backend")
    if requested in REMOTE:
        raise PermissionError("Paid provisioning disabled: no provider call was made")
    if requested == "colab" and not in_colab:
        raise ValueError("Colab backend requires a Colab runtime")
    if accelerator != "cpu":
        raise ValueError("The V6 walk-forward runner currently supports CPU only")
    return requested


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def checkpoint(root, key, execute):
    """Use one durable transaction per league; no promotion of interrupted reports."""
    identity = hashlib.sha256(encode(key)).hexdigest()
    root.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(root / (identity + ".sqlite3"), timeout=30)) as db, db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("CREATE TABLE IF NOT EXISTS result (id INTEGER PRIMARY KEY CHECK(id=1), body BLOB, sha TEXT)")
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT body, sha FROM result WHERE id=1").fetchone()
        if row:
            body, sha = row
            if hashlib.sha256(body).hexdigest() != sha:
                raise ValueError("Checkpoint corrupted; refusing to reuse it")
            return json.loads(body), True
        body = encode(execute())
        db.execute("INSERT INTO result VALUES (1, ?, ?)", (body, hashlib.sha256(body).hexdigest()))
        return json.loads(body), False


def runtime_identity():
    return {"python_minor": list(sys.version_info[:2]), "machine": platform.machine(),
            "system": platform.system(),
            "packages": {name:version(name) for name in ("numpy","scipy","pandas","pyarrow","duckdb")}}


def ensure_local_checkpoint_dir(path):
    resolved=path.resolve()
    if resolved.parts[:3] == ("/","content","drive"):
        raise ValueError("Checkpoints must use local storage, not the Colab Drive mount")
    # Linux hosted runners expose filesystem type for native, remote and FUSE mounts.
    mounts=Path("/proc/self/mountinfo")
    if mounts.is_file():
        relevant=[]
        for line in mounts.read_text(encoding="utf-8").splitlines():
            left, right=line.split(" - ",1)
            raw_mount=left.split()[4]
            target=Path(re.sub(r"\\([0-7]{3})",lambda m:chr(int(m[1],8)),raw_mount))
            if resolved.is_relative_to(target):
                relevant.append((len(target.parts),right.split()[0]))
        if relevant:
            fs=max(relevant)[1]
            if fs.startswith(("fuse","nfs","cifs","smb","9p","ceph","glusterfs")):
                raise ValueError("Network and FUSE mounts are not eligible for SQLite checkpoints")
    return path


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()



def preflight(args, sha):
    """Report CPU readiness without fitting, restoring, or creating output files."""
    if not re.fullmatch(r"[a-f0-9]{40}", sha):
        raise ValueError("Invalid checkout SHA")
    if args.expected_commit is not None and args.expected_commit != sha:
        raise ValueError("Exact checkout SHA mismatch")
    if git("status", "--porcelain", "--untracked-files=no", "--ignore-submodules=none"):
        raise ValueError("Use a clean checkout to bind results to its exact commit")
    inputs = ((args.prepared, args.prepared_sha256), (args.anomalies, args.anomalies_sha256))
    occupied = set()
    for path, want in inputs:
        if path.is_symlink() or not path.is_file() or not re.fullmatch(r"[a-f0-9]{64}", want) or digest(path) != want:
            raise ValueError("Source SHA-256 mismatch or unsafe source")
        occupied.add(path.resolve())
    if len(occupied) != len(inputs):
        raise ValueError("Distinct input files required")
    if args.restore_checkpoint:
        path = args.restore_checkpoint
        if path.is_symlink() or not path.is_file() or path.resolve() in occupied:
            raise ValueError("Unsafe or aliased checkpoint bundle")
        occupied.add(path.resolve())
    for path in (args.report, args.export_checkpoint):
        if path:
            resolved = path.resolve()
            if path.is_symlink() or path.exists() or resolved in occupied:
                raise ValueError("Use distinct new output files")
            if not path.parent.is_dir():
                raise ValueError("Output parent must already exist")
            occupied.add(resolved)
    ensure_local_checkpoint_dir(args.checkpoints)
    root = args.checkpoints.resolve()
    if args.checkpoints.is_symlink() or (root.exists() and not root.is_dir()):
        raise ValueError("Unsafe checkpoint directory")
    if root in occupied:
        raise ValueError("Checkpoint directory aliases a file")
    return runtime_identity()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--backend", choices=("auto", *BACKENDS), default="auto")
    p.add_argument("--accelerator", choices=("cpu", "gpu"), default="cpu")
    p.add_argument("--prepared", type=Path, required=True)
    p.add_argument("--prepared-sha256", required=True)
    p.add_argument("--anomalies", type=Path, required=True)
    p.add_argument("--anomalies-sha256", required=True)
    p.add_argument("--league", action="append", required=True)
    p.add_argument("--checkpoints", type=Path, required=True, help="Local persistent filesystem; not a Drive mount")
    p.add_argument("--report", type=Path)
    p.add_argument("--restore-checkpoint",type=Path,help="Local copy of a private checkpoint bundle")
    p.add_argument("--checkpoint-sha256",help="SHA-256 retained independently of the checkpoint bundle")
    p.add_argument("--export-checkpoint",type=Path,help="New private local checkpoint bundle destination")
    p.add_argument("--snapshot-only",action="store_true",help="Export completed local jobs; never launch fitting")
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--expected-commit", help="Exact approved checkout SHA for an independent CPU worker")
    p.add_argument("--check-only", action="store_true", help="Check CPU worker and inputs, without fitting or mutating state")
    args = p.parse_args(argv)
    try:
        import google.colab  # noqa: F401
    except ImportError:
        in_colab = False
    else:
        in_colab = True
    backend = select_backend(args.backend, in_colab=in_colab, accelerator=args.accelerator)
    if args.snapshot_only:
        if not args.export_checkpoint or args.restore_checkpoint or args.report:
            p.error("Snapshot-only requires export and no restore or training report")
    elif not args.report and not args.check_only:
        p.error("Provide a new private report path")
    if bool(args.restore_checkpoint) != bool(args.checkpoint_sha256):
        p.error("Provide the checkpoint and its independently retained SHA-256 together")
    if args.check_only and (not args.expected_commit or args.snapshot_only or args.restore_checkpoint):
        p.error("Check-only requires an exact commit and does not restore or export checkpoints")
    if args.check_only and args.export_checkpoint:
        p.error("Check-only does not export checkpoints")
    if not 1 <= args.workers <= 2:
        p.error("Choose 1 or 2 workers")
    if len(set(args.league)) != len(args.league) or any(
        not re.fullmatch(r"[^|\r\n]+\|[^|\r\n]+", league) for league in args.league
    ):
        p.error("Use distinct country|competition pairs")
    sha = git("rev-parse", "HEAD")
    try:
        runtime = preflight(args, sha)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    if args.check_only:
        print(json.dumps({"status":"CPU_PREFLIGHT_ONLY", "commit":sha, "runtime":runtime,
                          "backend":backend, "jobs":len(args.league), "fit_started":False,
                          "provisioning":"DISABLED"}, sort_keys=True))
        return
    keys = {league: {"sha":sha, "prepared":args.prepared_sha256, "anomalies":args.anomalies_sha256,
                     "league":league, "backend":backend, "schema":2, "runtime":runtime}
            for league in args.league}
    if args.snapshot_only:
        result=portable.snapshot(args.checkpoints,keys.values(),args.export_checkpoint)
        print(json.dumps(result,sort_keys=True))
        return
    if args.restore_checkpoint:
        portable.restore(args.restore_checkpoint,args.checkpoint_sha256,args.checkpoints,keys.values())

    def league_job(league):
        key = keys[league]

        def run():
            with tempfile.TemporaryDirectory() as work:
                tmp = Path(work) / "report.json"
                subprocess.run([sys.executable, "-m", "scripts.run_prematch_csv_expansion",
                                "--prepared", str(args.prepared.resolve()), "--prepared-sha256", args.prepared_sha256,
                                "--anomalies", str(args.anomalies.resolve()), "--anomalies-sha256", args.anomalies_sha256,
                                "--league", league, "--report", str(tmp)], check=True, cwd=ROOT)
                return json.loads(tmp.read_bytes())

        result, reused = checkpoint(args.checkpoints, key, run)
        return {"league": league, "resumed": reused, "result": result}

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(league_job, args.league))
    report = {"commit": sha, "backend": backend, "accelerator": "cpu", "provisioning": "DISABLED",
              "stage": "PREDICTIVE_PILOT_NOT_CERTIFIED", "jobs": results}
    # Output is an explicit new file. Release/publication is a separate step.
    with args.report.open("xb") as f:
        f.write(encode(report) + b"\n")
    if args.export_checkpoint:
        result = portable.snapshot(args.checkpoints,keys.values(),args.export_checkpoint)
        print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    main()
